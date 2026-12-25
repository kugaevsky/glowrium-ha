"""Constants for the Glowrium integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "glowrium"

# BLE devices advertise a local name like "Glowrium-G7_DDEEFF".
NAME_PREFIX: Final = "Glowrium"

# Service data the lamps advertise, under a 32-bit UUID (seen on a G7 and a
# G10). A G10 was seen to advertise no name (2026-12-17, issue #70), and this
# is what it is recognised by.
SERVICE_DATA_UUID: Final = "facebd00-0000-1000-8000-00805f9b34fb"

# GATT characteristics of the "rabbit iot ble" (facebd0x-...) control service.
WRITE_UUID: Final = "facebd01-7261-6262-6974-696f74626c65"  # commands (write)
NOTIFY_UUID: Final = "facebd02-7261-6262-6974-696f74626c65"  # state (notify/read/write)
# Readable device-info string: "brand:...;pkey:...;devid:...;mac:...;version:...".
# A G8 also carries a "subid" field there (reported in issue #3); nothing is
# known about what it selects, so nothing reads it.
INFO_UUID: Final = "facebd80-7261-6262-6974-696f74626c65"

# CBOR property keys (verified against btsnoop captures + the live device).
KEY_TIME: Final = 0x05  # bytes: year_be, month, day, hour, min, sec
KEY_POWER: Final = 0x06  # bool
KEY_BRIGHTNESS: Final = 0x08  # int 0..100
KEY_CIRCADIAN: Final = 0x09  # bool - sunrise/sunset synced mode
KEY_LATITUDE: Final = (
    0x0A  # float64 degrees - device computes the circadian curve from this
)
KEY_LONGITUDE: Final = 0x0B  # float64 degrees
KEY_SCHEDULE: Final = 0x0D  # bool - schedule/timer mode (exclusive w/ circadian)
KEY_TIMER: Final = 0x11  # Pro schedule slot; its layout is read in protocol.py
KEY_ACTIVATED: Final = 0x14  # bool - device enabled/paired; False on a factory reset
KEY_INDICATOR: Final = 0x17  # bool - status indicator LED
KEY_LIGHTING_MODE: Final = 0x2B  # int - circadian lighting-mode index
KEY_RAMP: Final = 0x2F  # bytes(2) big-endian seconds; 0 = Sun Sync auto ramp
KEY_DST: Final = 0x35  # bytes: [enabled, offset_be_4] (offset 0x0e10 = 3600s = 1h)
# The times of the circadian curve, which the lamp works out from the
# coordinates: seconds from midnight, four bytes each. Nothing reads them; the
# id has a name because the times give the place away as the coordinates do.
KEY_CURVE: Final = 0x34
# Two more things the lamp works out from where it is (a G6 and a G7,
# 13.11.2026): 0x0c, six bytes of its program - the brightness, the ramp in
# minutes and four bytes of the times of its sun; and 0x28 and 0x29, the
# windows of its program, slots laid out as the schedule's, whose start and
# end are times of day - in Sun SYNC the first runs from sunrise to sunset. A
# G7 sends 0x28 and on by itself once its clock is set, and 0x0c comes with
# the curve. Nothing reads them; the ids have names because they give the
# place away as the curve does.
KEY_SUN_TIMES: Final = 0x0C
KEY_PROGRAM_WINDOW: Final = 0x28
KEY_PROGRAM_SECOND_WINDOW: Final = 0x29
# What gives away where the lamp is: the coordinates of the home, and the
# times the lamp works out from them - the curve, and the sun times and the
# windows of its program. The one list for everything that keeps such a thing
# from being shown: the frames the state mirror logs, the diagnostics, the
# bench. An id put on it is hidden by the bench as it is; the diagnostics have
# to be told what to call it, and the mirror, which finds a value in a frame by
# its bytes, what shape to look for - it takes the coordinates for floats and
# anything else here for a byte string.
PLACE_KEYS: Final = frozenset(
    {
        KEY_LATITUDE,
        KEY_LONGITUDE,
        KEY_SUN_TIMES,
        KEY_PROGRAM_WINDOW,
        KEY_PROGRAM_SECOND_WINDOW,
        KEY_CURVE,
    }
)
# Two settings of the circadian program, in minutes, by the names the vendor
# app shows them under: the Daily Light Goal Time - how long the light is on
# in a day, for every preset but Sun SYNC - and the Enhanced Lighting Duration
# of Enhanced Two-Phase. Both ride in every lighting-mode command. The lamp
# keeps them through Circadian off and on, and reports them when asked
# (PROGRAM_KEYS) and after its clock is set (a G6 and a G7, 13.11.2026).
KEY_DAILY_LIGHT_GOAL: Final = 0x2C  # bytes(2) big-endian minutes
KEY_ENHANCED_DURATION: Final = 0x32  # bytes(2) big-endian minutes

# Bring-up ("pairing") the vendor app performs on a factory-reset device so that
# its light output is enabled - decoded from a fresh-pairing btsnoop, and purely
# local (no cloud, no BLE bond). The coordinator replays it when 0x14 reads False:
#   {0x53: 300} -> {0x05: <local time>, 0x31: 1} -> {0x14: True}
KEY_ACTIVATE_MISC: Final = 0x53  # unconfirmed param; the app sends 300
ACTIVATE_MISC_VALUE: Final = 300
KEY_TIME_SYNCED: Final = 0x31  # set to 1 together with the clock (0x05)

# Properties requested from the device on connect (raw id bytes to NOTIFY_UUID).
# The lamp answers with one notification carrying a map of exactly these.
# Everything but the clock is what the vendor app asks for. The clock (0x05) was
# added once it had been measured on a G7 (firmware 4, 2026-10-05): asked for
# alone, with the power, and with all the rest, it was reported each time and
# the link stayed up. An early note here said that ids the app does not request
# make the device disconnect - written before it was known that a GATT read
# does (see coordinator._request_state). On 13.11.2026 a G7 under BlueZ took a
# hundred and twenty-five requests of one id each, most of them ids the app
# never asks, on a link that had settled; whether a fresh link holds as well
# was not told apart. An answer bigger than one notification hung a G6 - the
# whole lamp, until it was unplugged for a minute. Add an id only after
# measuring it, and keep every answer small.
STATE_KEYS: Final = (
    KEY_TIME,
    KEY_POWER,
    KEY_BRIGHTNESS,
    KEY_CIRCADIAN,
    KEY_LATITUDE,
    KEY_LONGITUDE,
    KEY_SCHEDULE,
    KEY_TIMER,
    KEY_ACTIVATED,
    KEY_INDICATOR,
    KEY_LIGHTING_MODE,
    KEY_RAMP,
    KEY_DST,
)
# Asked for once the state has been reported, exactly as the vendor app asks it
# (a G6 and a G7, 13.11.2026, three to four seconds into a link): the circadian
# program's settings - the goal, 0x2e (the program's brightness, which the app
# writes with the mode command), the ramp, the Enhanced duration - beside ids
# nothing here reads and the curve. Asked apart rather than added to
# STATE_KEYS: thirteen ids in one request is what both lamps have taken. The
# ramp is among them, so a lamp that reports STATE_KEYS has something to
# report here; one that has none of the rest leaves them out of its answer.
PROGRAM_KEYS: Final = (
    KEY_DAILY_LIGHT_GOAL,
    0x2D,
    0x2E,
    KEY_RAMP,
    KEY_TIME_SYNCED,
    KEY_ENHANCED_DURATION,
    0x33,
    KEY_CURVE,
)
# Every property id the integration has a name for or asks for: what it asks
# the lamp for, what only its commands write, and what gives its place away.
# The state mirror keeps these whatever else a lamp sends, and of the ids
# nobody named only a bounded number (mirror.py).
KNOWN_KEYS: Final = frozenset(
    {
        *STATE_KEYS,
        *PROGRAM_KEYS,
        *PLACE_KEYS,
        KEY_ACTIVATE_MISC,
    }
)

# A lighting-mode command is {mode, goal (0x2c), ramp (0x2f), Enhanced (0x32)}
# in this key order, as the vendor app sends it. It carries the lamp's goal and
# Enhanced duration back as the lamp last reported them, and the ramp as
# remembered; these are for a lamp that has said nothing of them - the values a
# G7 was first captured sending.
DAILY_LIGHT_GOAL_DEFAULT: Final = bytes.fromhex("02d0")  # 720 min = 12 h
ENHANCED_DURATION_DEFAULT: Final = bytes.fromhex("001e")  # 30 min
RAMP_DEFAULT: Final = bytes.fromhex("0e10")  # 3600s = 60 min

# Circadian lighting-mode presets are model-specific - see models.py.

# Operating mode is the mutually-exclusive Circadian/Schedule pair.
MODE_MANUAL: Final = "manual"
MODE_CIRCADIAN: Final = "circadian"
MODE_SCHEDULE: Final = "schedule"
OPERATING_MODES: Final = (MODE_MANUAL, MODE_CIRCADIAN, MODE_SCHEDULE)
