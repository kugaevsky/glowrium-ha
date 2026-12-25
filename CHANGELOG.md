# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- **A lamp that advertises no name is discovered.** A G10 advertises none,
  and lamps were looked for by name alone, so it was neither discovered nor
  offered under *Add integration*. Lamps are now recognised by the service
  data they advertise as well, and one without a name is called
  `Glowrium (<address>)`
  ([#70](https://github.com/kugaevsky/glowrium-ha/issues/70)).
- **A logged frame, the bench and the diagnostics no longer show the sun
  times and the windows of the lamp's program.** Beside the curve, a G6 and
  a G7 report three more properties worked out from where the lamp is:
  `0x0c`, the program's brightness, its ramp and the times of its sun, and
  `0x28` and `0x29`, the windows of its program, whose start and end are
  times of day - in Sun SYNC the first runs from sunrise to sunset. A G7
  sends the windows by itself once its clock is set. Nothing hid them: the
  bench printed them as they were, though the contributor guide says what it
  prints can be shown to others as it is, and a frame the decoder could not
  read to its end - the only kind the debug log prints - would have carried
  them too. A lamp's ordinary reports are decoded and not printed, so an
  ordinary debug log did not hold them. They are on the
  list of what places the lamp now, as the coordinates and the curve are:
  put down as `xx` in a logged frame, left out by the bench unless it is
  asked to show everything, and named in the diagnostics as
  `0x0c sun times of the program` and `0x28 0x29 windows of the program`,
  each redacted. A lamp that reports them has as many fewer among
  `other_properties`
  ([#67](https://github.com/kugaevsky/glowrium-ha/issues/67)).
- **A background connect that had to wait keeps to the backoff as well.**
  After three disconnects in a row that BlueZ leaves unanswered, background
  connects are made less and less often, from every thirty seconds to every
  five minutes. One that was waiting meanwhile - for such a disconnect to
  end, or for a command to be done - went ahead at once afterwards, however
  long a pause had just been set. It is held back now, as the others are. A
  command is still never held back
  ([#74](https://github.com/kugaevsky/glowrium-ha/issues/74)).

### Changed

- **The README says where Glowrium is installed on Home Assistant 2026.11
  and later.** Home Assistant 2026.11 built HACS in as the *Marketplace*,
  under *Settings*, and HACS can no longer be installed there; the README
  sent everyone to HACS all the same. It names the Marketplace from 2026.11
  on and HACS before it, for installing the integration and for removing
  it, and says what the Marketplace does with a release - read from its
  code, not seen. Glowrium is in the list both read, so an installation has
  nothing to do.

### Added

- **The manifest names the integration's categories**: Bulbs & lamps under
  Lighting (`lighting.bulbs_lamps`), and Garden & plants (`garden_plants`).
  The catalog that HACS and the Marketplace read carries the categories a
  manifest names, and the check HACS runs on the repository warned that
  Glowrium named none.

## [0.5.0] - 2026-11-14

The G6 is driven as the G7 is: a profile of its own, with the presets the
vendor app showed for it - the G7's, index for index - and the two settings
of the circadian program the app has, the daily light goal and the Enhanced
lighting duration, which the lighting-mode command no longer resets. A
release is one file now, `glowrium.zip`, and that is what HACS installs.
Inside, what a lamp reports under a property is judged in one place, where
it is read; the part that knows the lamp is handed what keeps it, not Home
Assistant; and the first exchange on a link no longer waits for the
activation flag. How it fits together is in [ARCHITECTURE.md](ARCHITECTURE.md).

### Fixed

- **Changing the lighting mode, the ramp, or going back to Circadian no
  longer resets the lamp's daily light goal and its Enhanced lighting
  duration.** The lighting-mode command carried two values a G7 had first
  been captured sending - 12 hours of light and 30 minutes - and wrote them
  every time: an owner who had set 13 hours in the vendor app got 12 back
  from any of the three. They are the vendor app's *Daily Light Goal Time*
  and *Set Enhanced Lighting Duration*, and the command now carries them back
  as the lamp holds them, as the app does: the lamp is asked for them on
  every connect, and once more right before each such command, so a goal
  changed in the app while Home Assistant was away is kept too. A mode
  command sent after Home Assistant starts and before it has first spoken to
  the lamp still sends the two old values; so does every one to a lamp that
  refuses to be asked, as a G8 does.
- **The bring-up of a factory-reset lamp is not settled by a value that
  only reads as yes.** Whether a lamp has to be brought up is asked once a
  session, and a number or a text under the activation flag settled it as
  `true` would: a lamp that then reported `false` was not brought up. Only
  the flag itself settles it now
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A clock the lamp keeps in another shape is not written over.** A clock
  of more than seven bytes was read by its first seven, found to be out, and
  written over with seven bytes. A clock of seven bytes that shows no date
  is still corrected; anything else under the id is left alone, as a clock
  never reported is
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A report that holds a null does not end a command in an error of
  Python's.** A value with a null inside it could not be written back, and
  the command that carried it failed with a `TypeError` in place of the
  integration's own message
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **Unloading an entry after Home Assistant has begun to stop logs no
  error.** The integration listens for the stop, to hang the lamp's link
  up, and had Home Assistant forget that listener with the entry even when
  the stop had already used it up: the log got "Unable to remove unknown
  job listener" and a traceback. That takes an entry reloaded while Home
  Assistant stops, or one whose setup fails after the stop has come.
  Nothing went wrong behind it. The listener is now one that can be
  dropped whenever the entry goes.
- **A number remembered over a restart does not change when the lamp
  reports the same.** A number that had shown `45` came back as `45.0` and
  went to `45` again with the lamp's first report: a change of state after
  a restart, in a setting nobody had touched, for a state trigger to take
  for one. Every number now comes back as the figure it showed. What
  an older version stored is read as it was, so the change is seen once
  more, when the lamp first reports after the update
  ([#35](https://github.com/kugaevsky/glowrium-ha/issues/35)).

### Changed

- **The lamp is asked for its circadian program on every connect,** after
  its state, and right before each lighting-mode command: the daily light
  goal, the Enhanced duration and what the vendor app asks for with them, in
  the app's own request. Only a lamp that reported its state when asked is
  asked; the diagnostics download names the goal and the Enhanced duration,
  in minutes.
- **HACS installs releases only, and a release is one file.** From this
  release on, a release carries `glowrium.zip` - the integration's directory
  as it is at the tag - and HACS is told to take it, so that GitHub counts
  how often each release is fetched. That count is fetches of the file, per
  release, and not a number of installations. The price is that HACS no
  longer offers the default branch: a commit that is not a release cannot
  be installed through it. Copying the directory by hand works as it did.
  On HACS 2.0.5 a first install that picks 0.4.0 or older is expected to
  fail - install the latest and choose the older version afterwards; this
  is read from HACS' code and has not been seen to happen
  ([#28](https://github.com/kugaevsky/glowrium-ha/issues/28)).
- **Ramp time and Schedule gradual are durations.** Both carry Home
  Assistant's `duration` device class. Left in minutes they are what they
  were: 0 to 90, under the same names and icons. What the class adds is
  that another unit of time can be chosen for either in the entity's
  settings, and each number remembers its value over a restart in its own
  minutes whatever unit it is shown in: 45 minutes shown in seconds would
  otherwise have come back as 2700 minutes until the lamp reported. Minutes
  remain the unit the two are meant to be read in: in hours Home Assistant
  shows them rounded to whole hours, 30 minutes as 0
  ([#35](https://github.com/kugaevsky/glowrium-ha/issues/35)).
- **A part of a minute is rounded, where it was cut off.** An action that
  set *Ramp time* or *Schedule gradual* to 45.7 wrote 45 minutes to the
  lamp. It writes 46: the nearest whole minute, half a minute going up. In
  a unit other than minutes most values have such a part, and cutting it
  off would have lost whole minutes too - 65 minutes set as hours would
  have been written as 64
  ([#35](https://github.com/kugaevsky/glowrium-ha/issues/35)).
- **What a lamp reports under a property is shown only when it is what the
  property means.** Each entity decided that for itself, and loosely: text
  under the power id read as on, one zero byte under the Circadian flag as
  Circadian mode, a flag as the first lighting mode, five bytes of `ff` as a
  ramp of 1092 minutes, forty of them as a schedule at 255 %, a schedule of
  twelve bytes as the one in its first eleven, `inf` as a latitude. A setting
  whose report could not be read showed what it had shown before the last
  restart, as one never reported does. Each property is read in one place
  now - a flag is a boolean, a ramp two bytes of no more than two hours, a
  schedule eleven bytes whose hours are hours - and a report of something
  else reads `unknown`: not a guess, and not the remembered value. The log
  says so once for the property, without the value. No lamp has been seen
  to report any of this; a model that keeps a property another way loses a
  reading it had, and that warning is how it will be found
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A command is not built on a report that cannot be used.** After a ramp
  of five bytes was reported, choosing a lighting mode wrote those five
  bytes back to the lamp; after a lighting mode that was text, setting the
  ramp wrote the text; changing the start of a schedule of forty bytes wrote
  forty bytes. Choosing a lighting mode now sends the ramp remembered, else
  the one reported if it is a ramp, else the default. Setting the ramp, or a
  field of the schedule, is refused when what it has to be written together
  with cannot be used - with a message of its own, in all six languages,
  which does not say that it will come once the lamp is connected. The
  daylight-saving switch writes the hour over a slot that is none
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **The diagnostics download and the device page read a value alike.** The
  file had strict readings of its own, so the same report could be a ramp on
  the device page and `not as expected` in the file. Both go through the
  same reader. One reading changes with that: a brightness that is not a
  whole number was `not as expected`, and is written out as the whole level
  it is nearest to. For what a G7 reports the file is unchanged
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).

- **A lamp that refuses to report its state is asked three times, and then
  only read.** After three refusals in a row the integration paused the
  request for ten minutes, asked a second run of three, and only then gave
  it up for the session - with a warning each time. The pause was from when
  a link that dropped was counted as a refusal; for a while now only the
  lamp's own no has been. So the third refusal in a row ends the asking
  until Home Assistant restarts or the entry is reloaded, and the log says
  so once. And such a lamp was read *before* it was asked, from its first
  refusal on: it is asked and then read, like any other. Nothing changes for
  a G7, which answers. A G8 refuses, and none was at hand to try this on
  ([#55](https://github.com/kugaevsky/glowrium-ha/issues/55)).
- **The first exchange on a link no longer waits for the activation flag.**
  After asking the lamp for its state it waited up to three seconds more for
  the flag that says whether the lamp has to be brought up - with the link
  held, and any command queued behind it waiting too. The flag is asked for
  with the rest of the state and read where the lamp does not report, so
  that second wait ran only where the flag was not going to come. A lamp
  whose flag comes later than its answer is brought up on the next connect,
  not this one; no lamp has been seen to do that. And a lamp that is only
  read is brought up when its flag says it has to be: it was passed over
  ([#55](https://github.com/kugaevsky/glowrium-ha/issues/55)).
- **`tools/bench.py` drives the integration the way Home Assistant does.**
  It built the integration's coordinator and then made the connect itself,
  through a private door, with a private flag set to keep it from activating
  a lamp. It starts the coordinator now, as the setup of a config entry
  does, and says where it builds it that no lamp is to be brought up. Two
  things change with that for whoever runs it, and nothing for the owner of
  a lamp. A first connect that fails is reported from what the link says of
  itself - no link is held, or one is held that the lamp was never asked on
  - and the lost link it ended in is the integration's to log (`--debug`
  shows it); an error of another kind is printed as before. And the link is
  looked over every thirty seconds while the bench runs, so a link that
  drops during `--watch` is dialled again. A third change no run of the
  bench reaches: without Home Assistant, Sync location is refused as a home
  that was never set is, where it did nothing and said nothing. Inside, the
  part that knows the lamp is no longer handed Home Assistant: what it needs
  of whatever runs it, it asks of one object it is built with
  ([#54](https://github.com/kugaevsky/glowrium-ha/issues/54)).
- **The link's and the state mirror's lines of the log carry their own
  names.** Both were printed under `custom_components.glowrium.coordinator`,
  from before either was a module of its own, and led whoever read a log to
  the wrong file. They are `custom_components.glowrium.link` and
  `custom_components.glowrium.mirror` now; no line's text has changed. Debug
  logging turned on for `custom_components.glowrium`, as the README says,
  shows them as before. A level or a filter set for the coordinator's name
  alone no longer covers them
  ([#58](https://github.com/kugaevsky/glowrium-ha/issues/58)).
- **The diagnostics say that the sunrise and sunset times are there and
  hidden.** The times a lamp works out from its coordinates give the place
  away as the coordinates do. The file never showed them, and did not say
  that it kept them back either: they were counted among the properties it
  has no name for. They are named now, as the coordinates are, and marked
  as redacted; that count is one lower for a lamp that reports them
  ([#58](https://github.com/kugaevsky/glowrium-ha/issues/58)).

### Added

- **Daily light goal and Enhanced lighting duration**, two settings under
  *Configuration* - the vendor app's *Daily Light Goal Time* and *Set
  Enhanced Lighting Duration*. The goal is how many minutes of light a day
  has, and every preset but Sun SYNC keeps to it; the Enhanced duration is
  Enhanced Two-Phase's. Each is available in Circadian with a preset that
  takes it, as in the app, and is written with the lighting-mode command, as
  the app writes the goal. Both are minutes, within what the app takes: the
  goal from 2 minutes to 22 h 59 min, the Enhanced duration from 2 minutes
  to 11 h 59 min, and the goal never shorter than the Enhanced duration.
  Shown in hours, they are rounded to whole ones. A model with no profile of
  its own - a G8 - has neither hidden by its preset: its presets are the
  G7's, taken on trust, and a setting is not hidden on a guess.
- **A profile for the G6** (`Glowrium-C011`). Its presets are the G7's, index
  for index - a capture of the vendor app with every one of them - so a G6 is
  shown as a Glowrium G6, is offered the presets it has, and gets no notice
  about presets that are not confirmed. An owner has run a G6 on 0.4.0 for a
  week through an ESPHome Bluetooth proxy
  ([#66](https://github.com/kugaevsky/glowrium-ha/pull/66)).
- **A notice for a lamp whose model has no profile**, under *Settings →
  System → Repairs*. Such a lamp - a G8, today - is offered the G7's presets
  under *Lighting mode* and is sent the G7's index for the one chosen, which
  may select another preset on it or none, and the select shows the choice
  either way. Until now only the README said so. The notice names the lamp
  and its model, says whose presets these are, and links to what to send to
  have them confirmed. It asks for nothing and can be ignored; one that was
  ignored stays so through a reload and a restart. It appears once the lamp
  has said what it is - a lamp being set up, a G7 included, sees nothing
  before that - and goes when its model gets a profile or the lamp is
  removed. The presets on offer and what is written for a choice are as they
  were ([#31](https://github.com/kugaevsky/glowrium-ha/issues/31)).
- **A lamp whose frames cannot be read is said so in the log.** A frame that
  could not be decoded at all - a map behind a tag, a map of indefinite
  length, noise - or that decoded to something other than a map of
  properties, or to a map with nothing in it, was dropped with a line in the
  debug log and nowhere else. A lamp that answers the state request with
  nothing else is read instead on every connect, which on a Linux host costs
  it the link: its owner saw entities left at `unknown` and a lamp that kept
  dropping, and nothing above debug said why. The first such frame of a
  session is now a warning, one for each of the two kinds: the lamp, its
  model and firmware, what was wrong, and where the frame is - not the frame.
  What is done with such a frame is as before
  ([#41](https://github.com/kugaevsky/glowrium-ha/issues/41)).

### Removed

- **A lighting mode remembered by its English name is no longer converted.**
  0.3.0 made the options of *Lighting mode* keys, and 0.3.0 and 0.4.0 turned
  a name the select had remembered from 0.2.1 or before into its key. From
  the first start on 0.3.0 what is remembered is a key, so an update from
  0.3.0 or later sees nothing of this. One from 0.2.1 or before: the select
  reads `unknown` after the restart until the lamp reports its mode, as on a
  first start.

## [0.4.0] - 2026-10-10

The integration was taken apart inside. What holds the connection to the lamp
is a module of its own, and so is what the lamp has said; the part that knows
the lamp speaks to it only on a turn the first hands it. Nothing a user sees
was meant to change with that, and what did change on the way is listed here.
The rest is about a lamp - or anything answering at its address - that
reports what no lamp has: how much of it is kept, and how much of it reaches
the log. How the modules meet is in [ARCHITECTURE.md](ARCHITECTURE.md).

### Fixed

- **A client that is kept because it could be neither hung up nor closed is
  not dialled over after a reload.** When the Bluetooth stack will not hang
  up and the connection behind a client cannot be closed either, the client
  is kept and nothing more is dialled, so that the system bus is short of
  one connection and not of one more at every try. It was kept by the part
  of the integration that a reload replaces, and what replaced it knew
  nothing of the client and dialled. It is kept for the lamp now, for as
  long as Home Assistant runs, together with what is needed to close it
  later. Reloading the integration therefore no longer gets such a lamp
  dialled again: the stack letting go does - the repair says how - or a
  restart of Home Assistant
  ([#21](https://github.com/kugaevsky/glowrium-ha/issues/21)).
- **A command that never reached the lamp is not reported as delivered.**
  A command whose write failed is believed after all if the lamp then
  reports what it set. That was meant for a command that had been written.
  One that never got a connection was checked the same way whenever
  something else had been written to the lamp while it waited - the clock,
  on connecting - and if the lamp had just reported the state the command
  asked for, the command was called delivered; otherwise it waited two
  seconds more before failing. It fails at once now
  ([#21](https://github.com/kugaevsky/glowrium-ha/issues/21)).

### Changed

- **The integration keeps a bounded number of properties it has no name
  for.** Whatever a lamp reported was kept for as long as Home Assistant
  ran, under whichever ids the lamp chose. A lamp reports the same few
  properties again and again, so that cost nothing - but the protocol has no
  pairing, and a faulty device, or one answering at the lamp's address,
  could report new ids in every frame and take the memory of the whole of
  Home Assistant in hours. The properties the integration knows are kept as
  before; of the others, the first sixty-four. Each time another is reported
  it is counted and not kept: the log says so once, and the diagnostics give
  the count
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A frame the integration could not read in full is in the debug log, and
  no longer in the warning.** Two warnings - for a frame with trailing bytes
  and for one with an item no reading has been written for - carried the
  frame as hex, with what places the lamp shown as `xx`. A frame's bytes are
  the lamp's to choose, the search for the place knows the shapes seen so
  far, and the log these warnings stand in is posted for reasons that have
  nothing to do with this integration. Each warning now says what was wrong
  and that the frame is in the debug log; with debug logging enabled the
  frame is printed there, blanked as before, from the first one on. To send
  a frame, enable debug logging first
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **What places the lamp is blanked in a printed frame under more of the
  ways it can be written.** A frame the integration prints in its log has
  the coordinates the lamp stores, and the sunrise and sunset times it works
  out from them, shown as `xx`. They were found by the bytes a G7 writes
  them with. They are found now under any width of their id and behind a
  tag, and the times also as a string of indefinite length or with a length
  written in four or eight bytes. No lamp has been seen to write them so.
  Behind more than four tags, or in a string of more than four pieces,
  what is left of the frame is shown as `xx` whole, so that the search
  stays quick whatever the frame. A value in a form nobody has met, or
  without its id, still cannot be found by looking for it
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A connect waits for a hang-up that is still under way.** Whether a
  client will close is not known until its hang-up has ended, and only then
  is a client that will not close kept. A connect made in between - by a
  command, by the lamp being heard again, by the integration reloading while
  a link was still being hung up - went ahead beside it: one more
  connection on a Bluetooth stack that was not letting go of the first. It
  waits for the hang-up now, and is then refused or goes ahead. After a
  link that was reported lost that costs nothing; where the integration
  itself lets go of a link, it is the time the stack takes to disconnect.
  Where the stack will not hang up, a command waits for the hang-up to run
  out - up to ten seconds - and so takes that much longer to fail, and the
  repair for a stuck stack comes some twenty seconds later; once a client is
  kept, a command is told at once that the link was not released, as before
  ([#21](https://github.com/kugaevsky/glowrium-ha/issues/21)).
- **The entities learn of a connection when it is made.** A lamp is
  available while it advertises or while there is a connection to it. Of a
  connection the entities were told once the first exchange on it was over -
  on a weak link, seconds later - or when the command that made it had
  finished. A lamp connected while it was not heard advertising read as
  unavailable for that long - a rare case: the lamp is found for a connect
  by the same advertisements. They are told at the moment the connection is
  made, and the log's `is back in reach` line is written then too
  ([#21](https://github.com/kugaevsky/glowrium-ha/issues/21)).

## [0.3.1] - 2026-10-08

### Fixed

- **A command the integration itself refuses says why.** A command that
  arrives while the integration is being reloaded or Home Assistant is
  stopping, or while a connection that could not be closed is still held, was
  reported like any write that failed: "the device may be out of range … a
  Bluetooth proxy near the device usually fixes this". Neither is anything
  the radio did, and a proxy mends neither. Each now has a message of its
  own, in all six languages, and is no longer tried a second time first
  ([#22](https://github.com/kugaevsky/glowrium-ha/issues/22)).
- **A command that runs out of time inside a write lets go of the link.**
  The link was kept, so the next command was written into the same silence
  and failed the same way, until the five-minute check found the link dead.
  It is hung up now, and the next command connects afresh
  ([#20](https://github.com/kugaevsky/glowrium-ha/issues/20)).
- **A Bluetooth stack that will not hang up is reported when the connection
  behind it cannot be closed either.** In that case the integration kept
  the client and connected no further, and that was all: no warning and no
  repair, only a command failing with words about a connection that would
  not close. The disconnects BlueZ leaves unanswered are counted there too
  ([#20](https://github.com/kugaevsky/glowrium-ha/issues/20)).
- **A connect that got its link is not logged as failed.** When the time for
  a connect ran out after the link had been taken - during the first
  exchange - the debug log said `Reconnect to … failed` of a link the
  integration went on holding. It says now that the link is held
  ([#20](https://github.com/kugaevsky/glowrium-ha/issues/20)).
- **One entity that cannot show a value no longer keeps the update from the
  others.** The entities were told of a change one after another with
  nothing around each, so the first to raise ended the round: the rest went
  on showing what they had shown before, and a command that had in fact
  reached the lamp was reported as failed. Each is told on its own now. One
  that fails is named in the log with its trace, once, until it has managed
  again ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A brightness that is no percentage is not shown as one.** A lamp - or
  whatever answers at its address - that reported `inf` or `nan` made the
  light raise, and 150 came out as a level Home Assistant has no such thing
  as. A level is a number from 0 to 100; anything else leaves the light's
  brightness unknown
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **The dialog for a discovered lamp shows its name as text.** The question
  "Do you want to set up …?" is rendered as Markdown, and the name in it is
  whatever the lamp advertised - so a name could carry a link or an image
  into a question Home Assistant itself is asking. It goes in now as the
  repair for a stuck Bluetooth stack already puts it - letters, digits,
  spaces, dashes and underscores - and so does the lamp's line among the
  discovered devices. The entry is still titled with the name as advertised
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A warning names the model and the firmware only when they are what they
  claim to be.** The three warnings that ask to be reported - a refused
  state request, a frame with trailing bytes, a frame with an item that
  cannot be read - said both as the lamp gave them. A lamp that glues the
  fields of its device-info string together would have put its serial
  number there. Each is now held to the shape the diagnostics file already
  holds it to, and is `not as expected` otherwise. A model whose id has
  another shape is therefore not named in such a warning; its device page
  still shows it
  ([#23](https://github.com/kugaevsky/glowrium-ha/issues/23)).
- **A lighting mode the lamp reports and this integration does not know is
  shown as unknown.** The select fell back on the mode remembered from
  before the last restart - meant for a lamp that has not been read yet -
  whenever the reported preset was none of the model's own. So it showed
  whatever it had shown before the restart, and Home Assistant recorded
  the change to it, for an automation to act on. The remembered mode now
  stands in only until a lighting mode has been reported or set
  ([#30](https://github.com/kugaevsky/glowrium-ha/issues/30)).
- **Sync location writes nothing when Home Assistant holds no home
  position.** Home Assistant holds a latitude and a longitude always, and
  both are zero when it was given neither - so the check for a missing
  coordinate never fired. The press succeeded, and the lamp was told it
  stands where the equator meets the prime meridian: its Circadian program
  then followed the sun of that place. With both at zero the press now
  fails, with a message in all six languages that asks for the home
  location to be set in Home Assistant first. A home with one coordinate
  at zero - on the equator, or on the prime meridian - is a real place, and
  is written as before
  ([#34](https://github.com/kugaevsky/glowrium-ha/issues/34)).
- **A link that drops while a request is waiting its turn leaves no error in
  the log.** BlueZ turns a read or a write away while an earlier one on the
  same characteristic is still waiting, and bleak tries again every ten
  milliseconds. A link reported lost between two tries was hung up, which
  closes the client's connection to the system bus, and the next try ended on
  an assertion inside bleak. The integration did not take that for a lost
  link: Home Assistant logged `Task exception was never retrieved` with a
  traceback - a few times a day on a lamp at the edge of range - and a
  command caught at that moment would have failed as an unknown error
  instead of being sent again on a new link. It ends now as any lost link
  does. Since 0.3.0
  ([#20](https://github.com/kugaevsky/glowrium-ha/issues/20)).
- **A debug line about a lost link says what lost it, also when the error
  has no text.** A deadline that ran out and a connection closed under a
  call carry none, so the log said `Reconnect to … failed:` - or the same of
  priming, of a read, of a command - and nothing after it. Such a line
  names the error now
  ([#20](https://github.com/kugaevsky/glowrium-ha/issues/20)).

### Changed

- **A background connect has twenty seconds where it had ten, and a command
  twenty-five where it had fifteen.** Ten had to cover everything - the
  connect's turn, the connect itself, the subscription and the first
  exchange - and on a lamp at the edge of range a connect alone takes five
  to ten. On a G7, over a night of poor reception, 426 dials out of 517 were
  cut off by that ceiling, in 181 of them with a connection made inside the
  dial lost in the last second before the cut, and each was tried again
  thirty seconds later at the same odds. A connect now also has three tries
  inside its time where it had two. A lamp that cannot be reached takes ten
  seconds longer to say so. Measured on that host afterwards, through an
  afternoon of poor reception: 16 dials out of 80 were cut, and more than
  half of the 64 that got through had needed longer than ten seconds
  ([#20](https://github.com/kugaevsky/glowrium-ha/issues/20)).
- **A lamp's refusal to report its state is told by the error's code** where
  the Bluetooth library gives one, and by its text only where it does not,
  as with a Bluetooth proxy.
- **The README says what the integration is for, shows automations, and
  collects what it cannot do.** Four sections are new: what one does with
  the lamp once it is in Home Assistant; three automations in YAML, one of
  them choosing a lighting mode by its key; how state reaches Home Assistant
  and what an entity shows before the lamp has reported; and the known
  limitations in one place. The vendor's site is linked. A test reads the
  examples out of the README, and fails on one that does not parse or that
  names an option the selects do not offer
  ([#32](https://github.com/kugaevsky/glowrium-ha/issues/32)).
- **The list of lamps to set up says what its lines are.** The form's one
  field was labelled "Device" and nothing more. Under it now stands, in
  all six languages, that each line is a lamp heard nearby that has not
  been set up yet, by the name it advertises and its address
  ([#33](https://github.com/kugaevsky/glowrium-ha/issues/33)).
- **The indicator, daylight saving time and *Sync location* are settings.**
  They carried no category, so Home Assistant took them for the lamp's main
  controls: "turn on every switch in this room" set the daylight-saving
  flag - which, on the G7 it was watched on, put the lamp's own program an
  hour out - with nothing to say why.
  They are `config` entities now. On the device page they move from
  *Controls* to *Configuration*, and an action aimed at an area, a device or
  a floor passes them over; one that names the entity still reaches it
  ([#36](https://github.com/kugaevsky/glowrium-ha/issues/36)).
- **The two coordinate sensors start disabled.** *Latitude* and *Longitude*
  show the position the lamp holds - after *Sync location*, the home's -
  and enabled they kept it in states and in the recorder's history on
  every installation. A lamp Home Assistant has not had before gets them
  disabled, until they are enabled on the device page. An installation that
  already has them keeps them as they are
  ([#36](https://github.com/kugaevsky/glowrium-ha/issues/36)).

## [0.3.0] - 2026-10-06

> [!WARNING]
> **Breaking: a lighting mode is a key now.** The options of the *Lighting
> mode* select were the presets' English names; they are keys, and the names
> are translations, in all six languages. The device page looks the same, and
> the value the select remembered across a restart is converted by itself.
> What has to be updated is anything that names a mode: `select.select_option`
> with `option: Sun SYNC`, a trigger or condition on the select's state, a
> template that compares it.
>
> | Was | Is |
> | --- | --- |
> | `Sun SYNC` | `sun_sync` |
> | `Before Sunrise` | `before_sunrise` |
> | `Sunrise Sync` | `sunrise_sync` |
> | `Sunset Sync` | `sunset_sync` |
> | `After Sunset` | `after_sunset` |
> | `Two-Phase` | `two_phase` |
> | `Balance` | `balance` |
> | `Enhanced Two-Phase` | `enhanced_two_phase` |

Two things this integration did to its own link, and to the host. Since 0.2.0
it ended every link two seconds after making it, and every link it let go of
left a connection to the system bus behind: left running, 0.2.1 used the bus
up. This release fixes both, and how a link is let go of on a reload, when
Home Assistant stops and when the Bluetooth stack itself has failed; a review
of the whole integration added the rest. How each of these works, and what
was measured, is in [ARCHITECTURE.md](ARCHITECTURE.md).

### Fixed

- **The integration no longer ends its own link on every connect.** Through
  BlueZ, a read of this lamp ends the link two seconds later: on a G7, a link
  that was only written to stayed up nine runs of nine, and one that had been
  read was gone six runs of six. From 0.2.0 the state was read on every
  connect — a link made and lost on every poll tick, about a hundred an hour,
  taken for a lamp at the edge of range. The state is now asked for by a
  write, a lamp that answers is not read at all, and the device info is read
  once per session, last. A lamp that will not report — a G8 refuses the
  request — is still read, as before; that could not be re-measured without
  one.
- **Home Assistant no longer runs the system bus out of connections.** bleak
  opens a D-Bus connection for every Bluetooth client and closes it only at
  the end of a disconnect that BlueZ answers. The integration let clients go
  without one, so about two and a half hours after a start nothing running as
  Home Assistant's user could open a new connection — and every Bluetooth
  connection needs one, as do host tools such as `networkctl` where that user
  is root. Every client that is let go of is now disconnected, and its
  connection to the bus closed whether or not the disconnect went through.
- **A Bluetooth stack that holds on to a dead link no longer goes
  unnoticed.** BlueZ before 5.84 can go on reporting the lamp connected after
  the controller has lost the link (`Failed to disconnect device:
  Disconnected (0x0e)` in its journal), and then answers nothing until the
  adapter is power-cycled. The integration cannot end that state. After three
  disconnects in a row that BlueZ leaves unanswered it backs its background
  connects off, from thirty seconds to five minutes, and says once what the
  state is and what clears it, and once more when the lamp answers again. A
  command is never held back.
- **A link that has died without the stack saying so is noticed.** A link on
  which the state request fails is given ten seconds to be reported dropped
  and is then let go, and a held link that has been silent for five minutes
  is asked for its state again: an idle lamp and a dead link look the same
  until asked.
- **A reload leaves nothing behind.** Unload gave the disconnect three seconds
  and walked away from it, which leaked a connection on a slow link and left
  an unhandled exception in the log on a dead one. And the instance that had
  just been replaced could go on connecting — or finish a connect and keep
  the lamp's single connection from its successor until Home Assistant was
  restarted. The hang-up now finishes behind the unload, and an instance that
  has been stopped takes no new link.
- **The lamp's link is hung up when Home Assistant stops.** Home Assistant
  does not unload integrations on shutdown, and a stop that is cut short — a
  container restart allows ten seconds — left BlueZ holding the link: the
  lamp read as connected and answered nothing until the adapter was
  power-cycled. The link is now dropped as soon as Home Assistant says it is
  stopping. Whether that is enough on a stop that is killed has not been
  measured.
- **Errors from the bus itself are handled as the lost link they are.**
  `EOFError` and "Bad file descriptor" used to end a background connect in a
  traceback, and a command in a raw error with no retry.
- **Turning the DST switch no longer overwrites the offset the lamp
  reported.** Only the flag is changed now; sending a fixed hour with it
  turned a half-hour daylight-saving region into a full one
  ([#4](https://github.com/kugaevsky/glowrium-ha/issues/4)).
- **The device clock is kept right instead of being set once and forgotten.**
  It was only written during first-time bring-up, so a lamp set up months ago
  ran its schedule and its circadian curve off whatever date it had then
  ([#4](https://github.com/kugaevsky/glowrium-ha/issues/4)). It is now
  checked whenever state is primed, and corrected only when it has drifted.
- **A setting changed from the vendor app while Home Assistant was
  disconnected is picked up again.** The lamp is asked for its state each
  time a link is primed, where it used to be asked once per session.
- **The device page shows the lamp's model, firmware and serial number again,
  and a model's own presets and the light's icon take effect.** All of it was
  decided before anything had been read from the lamp. What is read now
  reaches the device registry when it arrives, and the model id is kept with
  the config entry for the next start.
- **A malformed frame can no longer end in an exception.** A map keyed by a
  list or by another map, or a few hundred maps each the key of the next,
  left the decoder as something its caller does not catch. A healthy lamp
  sends neither: this was found by fuzzing the decoder, not in the field.
- **A ramp that was refused, or that never reached the lamp, is not applied
  later.** It is remembered once the lamp has it.
- **A command that failed is not reported as delivered because the lamp said
  something else.** The report that vouches for it now has to be about
  something the command set: the lamp reports its brightness of its own
  accord all day.
- **Entities go unavailable when a command finds the lamp gone**, and the log
  says so.

### Changed

- **A frame with an item the integration cannot read is said to be one.** What
  came ahead of the item is still kept, and the report still counts as an
  answer, but the frame is now named in the log — once as a warning, with the
  bytes it takes to write a reading for it.
- **A frame printed in the log has the lamp's coordinates blanked**, and the
  sunrise and sunset times it works out from them. They are found by their
  bytes, so give such a line one look before posting it all the same.
- **The lamp's state is asked for, not read, and its clock with it**, in one
  request that the lamp answers in one notification. A link that has said
  nothing for five minutes is asked again.
- **A command that has to retry now reconnects for real.** It waits for the
  link it gave up on to be closed first, so a second attempt takes longer
  than it did; a command that works first time is unaffected.
- **"Enable debug logging" takes the Bluetooth libraries with it** — bleak
  and bleak-retry-connector, which is where a link problem is read from. They
  are noisy while it is on.

### Added

- **A diagnostics download** (*Settings → Devices & services → Glowrium → ⋮ →
  Download diagnostics*): the model and firmware, what the lamp last reported
  and where the link stands, in one file. It repeats nothing after the lamp —
  the coordinates are marked as redacted, the serial number and address are
  not put in, and what the integration has no name for is only counted. Home
  Assistant adds a header of its own (its version, the host's time zone, the
  names of your custom integrations), so look the file over before attaching
  it to anything public.
- **A repair for a Bluetooth stack that will not let go**, under *Settings →
  System → Repairs*, with what clears it. It goes away by itself when the
  lamp answers again.
- **The log says when the lamp goes out of reach, and when it is back** —
  once each way, at info level.

## [0.2.1] - 2026-08-25

Follow-up to 0.2.0, which shipped a defect that showed up on real hardware
within the hour: the light responded to commands while four of its entities
never appeared at all.

### Fixed

- **A lamp at the edge of range is no longer mistaken for one that refuses to
  report.** 0.2.0 decided a device had refused the batched state request if the
  read just before it had worked. On a weak signal that is exactly what happens
  anyway — the read answers, the link drops, and the request fails with "not
  connected" — so the request was silenced on a perfectly good lamp and the
  indicator, lighting mode, ramp and DST never arrived, while commands kept
  working and hid the problem. The request is now silenced only on an error that
  positively reads as the device declining — an authorization or permission
  error. Anything else, including anything unrecognised, is treated as the link:
  asking an unusual device once too often costs a reconnect, while silencing a
  working lamp costs it four entities with nothing in the log above debug.

- **The device page is usable again while the lamp is out of reach.** Since the
  light stopped claiming a confident `off` for a state it had never read, every
  control sat at `unknown` until the lamp answered — and if it could not answer,
  the page stayed that way. The lamp's *settings* now show their last known value
  again after a restart: lighting mode, ramp, DST, the indicator and the schedule
  change when someone changes them, not while Home Assistant is down. The light
  itself is deliberately **not** restored — reporting a lamp as `on` while it is
  physically off is the lie that was removed on purpose, and automations reason
  from it. A report from the lamp always wins over a remembered value.

## [0.2.0] - 2026-08-25

A reliability release. The lamp behaves the same when everything is working;
what changes is what happens when it is not — a device whose state arrives in
pieces, a signal at the edge of range, a command whose acknowledgement is lost.

### Fixed

- **State is now reported on models whose property map spans more than one frame.**
  A device frame may declare more CBOR pairs in its map header than it carries — a
  G8 sends 55 bytes headed `0xac`, promising 12 pairs and containing 11 — and the
  decoder discarded the whole frame, so every state entity read `unknown` while the
  lamp still responded to commands. The pairs that did arrive are now kept. Thanks
  to [@pentafive](https://github.com/pentafive), who diagnosed this on a G8 and sent
  the fix ([#5](https://github.com/kugaevsky/glowrium-ha/pull/5)).
- **A command that the lamp actually carried out is no longer reported as failed.**
  Writes ask for an acknowledgement, and on a weak signal it is the acknowledgement
  that goes missing — so the lamp switched, told Home Assistant its new state, and
  the user got an error toast anyway while watching the light change. A failed write
  now waits up to 2 s for the device to report the state it was asked for, and stays
  quiet if it does — the report has to arrive *after* the write, so a stale reading
  that happens to match cannot vouch for a command that never landed. A command that
  never reached the lamp at all, because it is out of range, still fails at once;
  only one that got as far as the wire waits to see whether it worked.
- **Commands are no longer slowed down by fetching state.** A command now connects
  and writes; the property fetch that used to run first — a device-info read, a
  state read, the batched request and a wait for the activation flag, all inside the
  command's own time budget — happens afterwards in the background. On a lamp with a
  marginal signal that fetch was the difference between a command working and being
  reported as failed.
- **Reloading the integration is quick again.** Unloading waited for whatever connect
  currently held the connection lock, which on an unreachable lamp meant the best
  part of ten seconds.
- **The config entry no longer hangs in "setup in progress" when the lamp is out of
  range.** The initial connect and the background reconnect share a lock, and
  neither had a deadline: with the lamp unreachable, the reconnect could hold the
  lock while setup waited behind it forever, so the integration never finished
  loading and never reached a retry either. Background connects are now capped
  (including the wait for the lock), and setup no longer waits for the connect at
  all — it comes up immediately and connects in the background, so a reload can no
  longer cancel a setup mid-connect and leave the entry in `setup_error`. The cost
  is that entities read `unknown` for a moment after a restart until the first
  state arrives.
- **State is primed by reading `facebd02` before asking the lamp to report.** One
  read fills most of the property map in a single cheap round trip. It does not
  carry everything, though — measured on a G7 and reported for a G8, it returns a
  complete twenty-pair map that stops at `0x15`, so the
  indicator, lighting mode, ramp and DST still come from the request, which is sent
  unless the read already covered every key. A model that refuses the request is
  left alone after three consecutive refusals — and only a lamp that answered the
  read is counted as refusing, since one that fails both is simply out of range.
  Telling those apart matters: counting a weak signal as a refusal cost a healthy
  lamp four of its properties forty seconds after start-up, while a model that
  really does refuse drops its connection every time it is asked.
- **Changing one schedule field no longer overwrites the other four.** The `0x11`
  slot packs the enabled flag, both times, brightness and fade into a single write,
  so substituting a default to change one of them silently rewrote the rest and
  forced the schedule on. Setting the ramp likewise no longer resets the lighting
  mode to preset 1. Both now refuse with an explanation until the device has
  reported the field.
- **The light reports `unknown` rather than a confident `off`** before its state has
  been read.
- A command sent to an out-of-range device no longer appears to hang: `_async_write`
  is capped at 15 s (covering the wait for the connection lock, which a background
  reconnect may hold) and `establish_connection` is limited to 2 attempts instead of
  bleak-retry-connector's default 4. Previously bleak's own retries could stack up for
  over a minute before the button in the UI reported anything.
- Command failures are now raised as a translated `HomeAssistantError` ("out of range
  or the Bluetooth adapter is busy; a Bluetooth proxy near the device usually fixes
  this") instead of surfacing a raw `BleakError` stack trace.
- The refusal shown when a field has not been reported yet is translated too, in all
  six supported languages — it was the last hard-coded English message.

### Added

- The **G8** is no longer listed as untested: two of them run on real hardware,
  with on/off, brightness and state reporting working. Its circadian presets are
  still unconfirmed — `models.py` has no G8 entry, so lighting mode and ramp report
  an error there rather than writing a preset index that may be wrong.
- The rest of the vendor GATT service and the state keys the lamp reports but the
  integration does not decode are now written down — two characteristics
  (`facebd03`, `facebd81`) and eleven property keys, contributed by
  [@pentafive](https://github.com/pentafive) from a G8
  ([#3](https://github.com/kugaevsky/glowrium-ha/issues/3)). Nothing reads them;
  they are recorded so the next person does not have to rediscover them.

### Changed

- A frame dropped for carrying trailing bytes is now logged as itself, with the
  model, firmware, byte count and frame hex, once per session as a warning rather
  than buried at debug level among ordinary undecodable frames. Rejecting such
  frames is new, and on a model that never produced them this is where a regression
  would surface.

## [0.1.1] - 2026-07-20

Internal robustness and maintainability release — no change to entities or behaviour.

### Fixed

- BLE commands are now serialized on the connection lock and retried once across a
  reconnect, so a command sent during the device's periodic (~30–60 min) GATT
  reconnect no longer surfaces an error to the caller.

### Changed

- Extracted the semantic byte-layout codec into `protocol.py` — the `0x11` schedule
  slot and `0x2f` ramp conversions previously lived in three places. The coordinator
  now exposes typed read accessors, and entities read those instead of the raw
  device-state dict.

### Added

- `ARCHITECTURE.md` — a public protocol/architecture reference and a step-by-step
  guide to adding another Glowrium model; linked from the README and CONTRIBUTING.

## [0.1.0] - 2026-07-19

Initial public release.

### Added

- Local **Bluetooth** control of the INLEDCO Glowrium G7 grow light — no cloud, no vendor app.
- `light` — on/off and brightness (0–100 %).
- `select` — operating mode (Manual / Circadian / Schedule) and lighting mode (8 circadian presets).
- `number` — ramp time, schedule gradual and schedule brightness.
- `time` — schedule start / end.
- `switch` — indicator LED and DST.
- `button` — Sync location (pushes Home Assistant's home coordinates; the device recomputes its
  own circadian curve).
- Diagnostic `sensor` (latitude / longitude) and `binary_sensor` (activation status).
- Local activation handshake that brings up a factory-reset lamp without the vendor app.
- Multi-model registry (`models.py`) keyed by the device-info `pkey`, with per-model name, icon
  and circadian presets.
- Automatic Bluetooth discovery of `Glowrium-*` devices.
- Translations: en, ru, zh-Hans, es, de, fr.

[0.5.0]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.5.0
[0.4.0]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.4.0
[0.3.1]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.3.1
[0.3.0]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.3.0
[0.2.1]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.2.1
[0.2.0]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.2.0
[0.1.1]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.1.1
[0.1.0]: https://github.com/kugaevsky/glowrium-ha/releases/tag/v0.1.0
