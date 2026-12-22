"""Tests for tools/stack.py, which installs what the tests run on.

It is run by CI before anything else and by whoever sets up a checkout. What
it installs cannot be tried here; how it reads what Home Assistant's own
integrations require, and what it says when the result is not that, can.
"""

import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from types import ModuleType
from typing import Any

from packaging.requirements import Requirement
from packaging.version import Version
import pytest
import yaml

from .conftest import ROOT, load_tool

_PLUGIN = "pytest-homeassistant-custom-component"
# Home Assistant's own test package, released under Home Assistant's number.
_PACKAGE = "pytest-homeassistant"

# The shape of four Home Assistant manifests, with versions that are nobody's.
_MANIFESTS: dict[str, dict[str, Any]] = {
    "bluetooth": {
        "domain": "bluetooth",
        "requirements": ["bleak==0.1.1", "Dbus_Fast==0.2.2", "habluetooth==0.3.3"],
    },
    "usb": {
        "domain": "usb",
        "requirements": ["aiousbwatcher==0.4.4", "serialx==0.5.5"],
    },
    "hassio": {
        "domain": "hassio",
        "requirements": ["aiohasupervisor==0.8.8"],
    },
    "esphome": {
        "domain": "esphome",
        "requirements": ["aioesphomeapi==0.6.6", "bleak-esphome==0.7.7"],
    },
}
_REQUIRED = {
    "bleak": "0.1.1",
    "dbus-fast": "0.2.2",
    "habluetooth": "0.3.3",
    "aiousbwatcher": "0.4.4",
    "serialx": "0.5.5",
    "aiohasupervisor": "0.8.8",
    "aioesphomeapi": "0.6.6",
}


@pytest.fixture(scope="module")
def stack() -> ModuleType:
    """Return tools/stack.py as a module."""
    return load_tool("stack")


def _requirements(name: str) -> list[str]:
    """Return the lines of a requirements file that name something."""
    lines = (ROOT / name).read_text().splitlines()
    return [line.strip() for line in lines if line.strip() and line[0] != "#"]


def _pinned_plugin() -> str:
    """Return the release of the test plugin the oldest stack is held to."""
    (pin,) = _requirements("constraints-oldest.txt")
    held = re.fullmatch(rf"{_PLUGIN}==(\d+\.\d+\.\d+)", pin)
    assert held, "the oldest stack is one exact release of the test plugin"
    return held[1]


def test_what_the_tests_need_is_what_home_assistants_integrations_require(
    stack: ModuleType,
) -> None:
    """All of bluetooth, usb and hassio; of esphome, the one library serialx imports.

    Read from the manifests, so that a library Home Assistant starts to
    require tomorrow is installed tomorrow, with nothing edited here. usb
    imports hassio (2026.10 does, 2026.7 did not), whose library the test
    plugin used to bring along; Home Assistant's own test package does not.
    """
    assert stack.required(_MANIFESTS.__getitem__) == _REQUIRED


def test_a_requirement_that_is_not_one_exact_version_is_named(
    stack: ModuleType,
) -> None:
    """Home Assistant pins what its integrations require; a range is news."""
    loose = _MANIFESTS | {"usb": {"requirements": ["serialx>=0.5"]}}
    with pytest.raises(SystemExit, match=r"usb.*serialx>=0\.5"):
        stack.required(loose.__getitem__)


def test_the_library_serialx_imports_has_to_be_among_what_esphome_requires(
    stack: ModuleType,
) -> None:
    """If it is not, the script is out of date - and says so, guessing nothing."""
    without = _MANIFESTS | {"esphome": {"requirements": ["bleak-esphome==0.7.7"]}}
    with pytest.raises(SystemExit, match=r"esphome.*aioesphomeapi"):
        stack.required(without.__getitem__)


def test_a_library_not_at_the_required_version_is_named(stack: ModuleType) -> None:
    """Which one, what it is, and what it should be: the run fails on this."""
    assert stack.astray(_REQUIRED, _REQUIRED.get) == []

    newer = _REQUIRED | {"bleak": "0.1.2"}
    assert stack.astray(_REQUIRED, newer.get) == [
        "bleak is 0.1.2, and this Home Assistant requires 0.1.1"
    ]

    absent = dict.fromkeys(_REQUIRED) | {"bleak": "0.1.1"}
    said = stack.astray(_REQUIRED, absent.get)
    assert len(said) == len(_REQUIRED) - 1
    assert "serialx is not installed, and this Home Assistant requires 0.5.5" in said


def test_the_oldest_stack_is_one_exact_release_of_the_test_plugin() -> None:
    """The one version written by hand: Home Assistant, by the plugin's number."""
    assert _pinned_plugin()


def test_the_oldest_stack_is_the_minimum_this_project_declares(
    stack: ModuleType,
) -> None:
    """What hacs.json promises is what the oldest leg tests - checked on that leg.

    The plugin's number says nothing of the Home Assistant inside it, so the
    pin cannot be held to the promise by reading files. Where the installed
    plugin is the pinned one, the Home Assistant beside it can be. CI says
    which leg it is running, and its oldest leg may not pass this by. On the
    newest stack the plugin is not there at all.
    """
    if stack.installed(_PLUGIN) != _pinned_plugin():
        assert os.environ.get("GLOWRIUM_STACK") != "oldest"
        pytest.skip("this is not the oldest stack")

    declared = json.loads((ROOT / "hacs.json").read_text())["homeassistant"]
    assert importlib.metadata.version("homeassistant") == declared


def test_no_library_home_assistant_requires_is_named_in_the_requirements(
    stack: ModuleType,
) -> None:
    """A version written here goes stale the day Home Assistant moves.

    That is what made collection fail with an ImportError until a file was
    edited by hand - and what had CI test versions of the Bluetooth libraries
    that no installation of that Home Assistant runs. Held against what the
    Home Assistant these tests run on requires.
    """
    required = set(stack.required(stack.manifest_of))
    assert {"bleak", "habluetooth", "dbus-fast", "serialx", "aiohasupervisor"} <= (
        required
    )

    for name in ("requirements-test.txt", "constraints-oldest.txt"):
        named = {
            stack.canonical(re.split(r"[=<>~!\[; ]", line, maxsplit=1)[0])
            for line in _requirements(name)
        }
        assert not named & required, name


def test_this_environment_is_one_the_script_would_have_left(
    stack: ModuleType,
) -> None:
    """The tests run on the libraries this Home Assistant requires, not newer ones.

    An environment built by ``pip install -r requirements-test.txt`` alone, or
    one that something was upgraded in since, is not what a user of this Home
    Assistant has; tests that pass in it say less than they seem to.
    """
    astray = stack.astray(stack.required(stack.manifest_of), stack.installed)
    assert not astray, (
        "\n".join(astray)
        + "\nRun `python tools/stack.py oldest` (or `newest`) in this environment."
    )


def test_this_environment_is_one_stack_and_not_both(stack: ModuleType) -> None:
    """One of the two packages that carry Home Assistant is here, never both.

    They give the same fixtures, and Home Assistant's package says not to be
    installed beside the plugin. Where CI says which leg this is, the package
    is that leg's.
    """
    here = [
        name for name, package in stack.PACKAGES.items() if stack.installed(package)
    ]
    assert len(here) == 1, here

    leg = os.environ.get("GLOWRIUM_STACK")
    if leg is not None:
        assert here == [leg]


def test_a_hang_is_cut_short_and_coverage_is_counted_on_either_stack(
    pytestconfig: pytest.Config,
) -> None:
    """On either stack a hang is cut short, and coverage is counted.

    The plugin brought pytest-timeout and pytest-cov along with it, Home
    Assistant's own package brings neither. Without the first, the timeout in
    pyproject.toml is an option pytest does not know and only warns about,
    and a deadlock hangs CI again instead of failing it; without the second,
    CI's --cov is refused.
    """
    assert pytestconfig.getini("timeout") == "60"
    assert pytestconfig.pluginmanager.hasplugin("pytest_cov")
    # Named in the requirements, so that the oldest stack - where the plugin
    # brings them - says nothing on its own of what the newest would lack.
    assert {"pytest-cov", "pytest-timeout"} <= set(
        _requirements("requirements-test.txt")
    )


def test_the_suite_starts_with_respx_listed_first(tmp_path: Path) -> None:
    """The order the installed packages are listed in is not ours to choose.

    pytest loads its plugins in that order. Home Assistant's test package
    brings respx along, whose plugin imports httpx; its own plugin imports
    Home Assistant, which from 2026.11 on puts its httpx alias in place and
    fails where httpx is there already. A runner that listed respx first
    failed before the first test. Here it is first on purpose, on a path ahead
    of everything installed. The Home Assistant of the oldest stack takes
    either order.
    """
    respx = importlib.metadata.distribution("respx")
    listed = tmp_path / "respx-0.dist-info"
    listed.mkdir()
    for name in ("METADATA", "entry_points.txt"):
        (listed / name).write_text(respx.read_text(name) or "")

    started = subprocess.run(  # noqa: S603 - this Python, on this very file
        [sys.executable, "-m", "pytest", "--collect-only", "-q", __file__],
        cwd=ROOT,
        env=os.environ | {"PYTHONPATH": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
    )

    assert started.returncode == 0, started.stderr


def test_each_stack_is_the_same_requirements_and_what_carries_its_home_assistant(
    stack: ModuleType,
) -> None:
    """What the two share is one file; the package with Home Assistant in it differs.

    The oldest is the plugin, held by constraints-oldest.txt to the release
    with the minimum in it. The newest is Home Assistant's own package,
    released under Home Assistant's number from 2026.11 on: its floor names a
    pre-release, so pip takes a beta when one is the newest (PEP 440), and
    never settles on the releases of 2020 under the same name - which a
    Python too old for today's would otherwise get without a word.
    """
    assert stack.STACKS == ("oldest", "newest")
    assert stack.PACKAGES == {"oldest": _PLUGIN, "newest": _PACKAGE}
    oldest, newest = stack.FIRST["oldest"], stack.FIRST["newest"]
    for first in (oldest, newest):
        assert first[first.index("-r") + 1] == str(ROOT / "requirements-test.txt")

    assert _PLUGIN in oldest
    assert oldest[oldest.index("-c") + 1] == str(ROOT / "constraints-oldest.txt")
    assert "--upgrade" not in oldest

    (named,) = [part for part in newest if part.startswith(_PACKAGE)]
    package = Requirement(named)
    assert package.name == _PACKAGE
    # Chosen among what the index has, as pip chooses: a beta newer than the
    # newest release is taken, a release of 2020 never is.
    index = ["0.1.3", "2026.11.0b4", "2026.11.1", "2026.12.0b1"]
    chosen = list(package.specifier.filter(index))
    assert max(chosen, key=Version) == "2026.12.0b1"
    assert "0.1.3" not in chosen
    assert "-c" not in newest
    # An environment that has an older Home Assistant moves on to the newest.
    assert "--upgrade" in newest


@pytest.mark.parametrize(
    ("stack_named", "in_the_way"), [("newest", _PLUGIN), ("oldest", _PACKAGE)]
)
def test_a_stack_is_not_installed_over_the_other(
    stack: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    stack_named: str,
    in_the_way: str,
) -> None:
    """An environment with the other stack's package in it is left as it is.

    Installed beside each other the two would give every fixture twice; the
    one already there is named, and nothing is installed.
    """
    asked: list[tuple[str, ...]] = []
    monkeypatch.setattr(stack, "_pip_install", lambda *what: asked.append(what))
    monkeypatch.setattr(stack, "installed", {in_the_way: "1.0"}.get)

    with pytest.raises(SystemExit, match=rf"{in_the_way}.*new virtualenv"):
        stack.main([stack_named])

    assert not asked


def test_a_stack_it_does_not_know_is_refused_before_anything_is_installed(
    stack: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A slip of the hand must not leave an environment half built."""
    asked: list[tuple[str, ...]] = []
    monkeypatch.setattr(stack, "_pip_install", lambda *what: asked.append(what))

    with pytest.raises(SystemExit):
        stack.main(["latest"])

    assert not asked


def test_the_libraries_are_installed_the_way_home_assistant_installs_them(
    stack: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Each at its version, and what comes with it within Home Assistant's limits.

    Left to itself pip takes the newest of whatever a library depends on,
    and a library under a Home Assistant then runs on dependencies no
    installation of that release has. Which Home Assistant came of it is
    written where the run shows it; a library that came out at another
    version fails the run. Run again in an environment it built, a stack
    moves on: its own package is no reason to refuse.
    """
    asked: list[tuple[str, ...]] = []
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(stack, "_pip_install", lambda *what: asked.append(what))
    monkeypatch.setattr(stack, "manifest_of", _MANIFESTS.__getitem__)
    monkeypatch.setattr(stack, "_home_assistant", lambda: tmp_path)
    there = _REQUIRED | {"homeassistant": "0.9.9", _PLUGIN: "0.13.344"}
    monkeypatch.setattr(stack, "installed", there.get)

    assert stack.main(["oldest"]) == 0

    first, second = asked
    assert first == stack.FIRST["oldest"]
    assert second == (
        *(f"{name}=={version}" for name, version in _REQUIRED.items()),
        "-c",
        str(tmp_path / "package_constraints.txt"),
    )
    assert "### oldest: Home Assistant 0.9.9" in summary.read_text()
    assert "- `bleak` 0.1.1" in summary.read_text()

    newer = _REQUIRED | {"homeassistant": "0.9.9", _PACKAGE: "2026.11.1"}
    monkeypatch.setattr(stack, "installed", (newer | {"bleak": "0.1.2"}).get)
    assert stack.main(["newest"]) == 1
    assert asked[2] == stack.FIRST["newest"]


def _yaml(path: str) -> Any:
    return yaml.safe_load((ROOT / path).read_text())


_ONCE = (
    "github.event_name != 'pull_request' || "
    "github.event.pull_request.head.repo.full_name != github.repository"
)


def test_ci_runs_every_stack_the_script_installs(stack: ModuleType) -> None:
    """Both legs, each with the script, and neither let off if it fails."""
    job = _yaml(".github/workflows/test.yml")["jobs"]["test"]

    assert job["strategy"]["matrix"]["stack"] == list(stack.STACKS)
    assert job["strategy"]["fail-fast"] is False  # both answers are wanted
    runs = [step.get("run") for step in job["steps"]]
    assert runs.count("python tools/stack.py ${{ matrix.stack }}") == 1
    assert "pip install -r requirements-test.txt" not in runs
    assert "continue-on-error" not in job
    assert not [step for step in job["steps"] if "continue-on-error" in step]
    # The tests are told which leg they run on (see the declared minimum above).
    assert job["env"] == {"GLOWRIUM_STACK": "${{ matrix.stack }}"}


def test_dependabot_leaves_the_test_plugin_alone() -> None:
    """Its one pin is the oldest Home Assistant supported, not a version to raise.

    Dependabot takes constraints-oldest.txt for a requirements file. Nothing
    else that Home Assistant decides is written where it reads, so the plugin
    is all there is to tell it about.
    """
    updates = _yaml(".github/dependabot.yml")["updates"]
    (pip,) = [entry for entry in updates if entry["package-ecosystem"] == "pip"]

    assert [entry["dependency-name"] for entry in pip["ignore"]] == [_PLUGIN]


@pytest.mark.parametrize(
    ("workflow", "jobs"),
    [("test.yml", ["test"]), ("validate.yml", ["hassfest", "hacs"])],
)
def test_a_commit_is_checked_once_whichever_way_it_arrived(
    workflow: str, jobs: list[str]
) -> None:
    """A push and a pull request for the same commit are one run, not two.

    The pull_request run is the one skipped, and only when its branch is in
    this repository: a branch nobody opened a pull request for has only the
    push, and a fork has only the pull request.
    """
    loaded = _yaml(f".github/workflows/{workflow}")

    assert list(loaded["jobs"]) == jobs
    for name in jobs:
        assert " ".join(loaded["jobs"][name]["if"].split()) == _ONCE
