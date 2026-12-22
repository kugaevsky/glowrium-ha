"""Config flow for the Glowrium integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ADDRESS
import voluptuous as vol

from . import identity
from .const import DOMAIN, NAME_PREFIX, SERVICE_DATA_UUID


def _advertised_name(info: BluetoothServiceInfoBleak) -> str | None:
    """Return the lamp's name, or ``None`` if it advertises none of the family.

    A lamp that advertises no name is handed over with its address for one.
    """
    return info.name if info.name and info.name.startswith(NAME_PREFIX) else None


class GlowriumConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Glowrium."""

    VERSION = 1

    # Set by async_step_bluetooth, which is the only way into the confirm step.
    _discovery_info: BluetoothServiceInfoBleak

    def __init__(self) -> None:
        """Initialize the flow."""
        self._discovered_devices: dict[str, str] = {}

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Handle a device discovered via the manifest's Bluetooth matcher."""
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self._discovery_info = discovery_info
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm a device discovered by Bluetooth.

        The dialog is rendered as Markdown and the name comes off the air,
        so the question - and the lamp's line among the discovered devices -
        names it as text and nothing more. The entry itself is titled with
        the name as advertised: that is what the lamp is recognised by
        afterwards. A lamp that advertises no name (a G10) is given the
        family's, with its address, as in the list of lamps.
        """
        address = self._discovery_info.address
        if name := _advertised_name(self._discovery_info):
            title, shown = name, identity.as_text(name)
        else:
            # Nothing in this came off the air as text: cleaned, it would
            # only lose its brackets and colons.
            title = shown = f"{NAME_PREFIX} ({address})"
        if user_input is not None:
            return self.async_create_entry(title=title, data={CONF_ADDRESS: address})

        self._set_confirm_only()
        self.context["title_placeholders"] = {"name": shown}
        return self.async_show_form(
            step_id="bluetooth_confirm", description_placeholders={"name": shown}
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=self._discovered_devices[address], data={CONF_ADDRESS: address}
            )

        current_addresses = self._async_current_ids(include_ignore=False)
        for discovery_info in async_discovered_service_info(
            self.hass, connectable=True
        ):
            address = discovery_info.address
            name = _advertised_name(discovery_info)
            if address in current_addresses or not (
                name or SERVICE_DATA_UUID in discovery_info.service_data
            ):
                continue
            self._discovered_devices[address] = f"{name or NAME_PREFIX} ({address})"

        if not self._discovered_devices:
            return self.async_abort(reason="no_devices_found")

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(  # type: ignore[arg-type, unused-ignore]
                {vol.Required(CONF_ADDRESS): vol.In(self._discovered_devices)}
            ),
        )
