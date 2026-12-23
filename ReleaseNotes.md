# Release Notes — domoticz-python-melcloud

***🇬🇧 English** · [🇫🇷 Français](ReleaseNotes.fr.md)*

## v2.2.20 — 2026-12-23 (Bastien1307, Claude)

- **Energy (kWh) factor per unit.** On some units, the counter read by the plugin moves much
  slower than the MELCloud report (`EnergyCorrectionActive` = True on the MELCloud side). You
  can now set a factor for each unit, with `python3 power_correction.py` or directly in
  `power_correction.json`: `{"energy": {"Office": 5.75}}` (unit name or MAC address).
- Only new kWh are multiplied, the history does not change. The outdoor group counter
  follows. Power (W) is not affected. Without this setting nothing changes.

## v2.2.19 — 2026-12-22 (Bastien1307, Claude)

- **Fix: "JSONtoPython Parse Error" on `units_cache`** in the log, with Domoticz 2026.1 and
  earlier. The plugin cache (units, IP addresses, energy counter flags) could not be read
  back there, so it was lost on every restart.
- A damaged cache is rewritten automatically. The error may still show up on the first
  start, before that rewrite. A readable cache is kept when updating.

## v2.2.18 — 2026-12-22 (Bastien1307, Claude)

- **Power correction per mode.** The power reported by the units can be higher than
  what a real energy meter shows. You can now set an offset and a factor for each mode
  (off, heating, cooling, drying, fan, auto). Run `python3 power_correction.py` in the
  plugin folder and answer the questions, no restart needed.
- The settings are stored in `power_correction.json`, which plugin updates do not touch.
  Without this file nothing changes. `OUTDOOR_POWER_OFFSET_W` in `plugin.py` still works,
  but is ignored as soon as the file exists.
- Only the power (W) of the outdoor group is corrected, not its energy counter (kWh).
- **Fix: energy counters no longer crash when the local layer cannot be loaded**
  (introduced in v2.2.17).

## v2.2.17 — 2026-12-21 (Bastien1307, Claude)

- **New "local only" mode, no MELCloud account needed.** In "Refresh interval web
  (cloud)", pick **Local only**. The plugin never connects to the cloud anymore, not
  even at startup. It searches the local network for the units' WiFi adapters by
  itself (under a minute per subnet: 64 addresses are tested at once), then creates
  their devices. Finding an adapter whose address changed is just as fast.
- **Email and password become optional** (they are still needed in the other modes).
  The form is only reloaded on a full Domoticz restart.
- **What you lose without the cloud.** Units found this way have no name (they are
  called "Clim" followed by the last 4 characters of their MAC, rename them in
  Domoticz), no cloud fallback if the adapter stops answering, and no holiday mode.
  The plugin also cannot tell which units share an outdoor unit (multi-split): each
  unit gets its own outdoor group counter.
- **Unit added later**: it is found at the next plugin restart. If no unit is found
  at all, the search starts again every hour.
- An existing install can switch to local only without losing anything: the units
  already known (name, devices, counters) are kept as they are.
- Remember to enable "Accept new Hardware Devices" during the first search.
- **Fix: an empty Language field no longer breaks the cloud login** (English is used
  instead).
- **Out-of-range setpoints are now clamped.** A unit silently ignores a setpoint
  outside its range, and with it every other setting sent at the same time. The
  plugin now bounds the setpoint to the current mode (heat 10–31 °C, cool/dry/auto
  16–31 °C), logs it and aligns the Domoticz device with the value sent.
- **Multi-split energy counters.** When one indoor unit carries the measurement of
  its whole outdoor group (detected since v2.2.8), the outdoor group counter now
  follows that unit only, and the counter of the units that measure nothing is
  frozen (no more fake 100 Wh a day). The group counter never goes backwards.
  Installs where every unit measures are not affected.

## v2.2.16 — 2026-12-21 (Bastien1307, Claude)

- **New "Holiday mode" switch, one per MELCloud building.** On turns on the holiday
  mode set up in MELCloud right away, Off turns it off. MELCloud requires an end date,
  so On sets it one year ahead (in practice the mode lasts until you switch it off).
- **Cloud only.** MELCloud offers no local equivalent. With the cloud disabled
  ("Refresh interval web (cloud)" set to Off) the switch is refused and goes back to its previous state,
  with an explanation in the log. Same thing if MELCloud rejects the request.
- **Follows changes made in the MELCloud app** (holiday mode set on the whole
  building, not unit by unit). The state is read back at startup and
  on every cloud energy refresh (every 30 min, but only when at least one unit is
  not reachable locally).
- Thanks to manjh for the request.

## v2.2.15 — 2026-08-30 (Bastien1307, Claude)

- **Outdoor temperature: no more bogus value while the air conditioner is off.** The
  previous version discarded nonsense values, relying on units returning −63.5 °C when
  they have nothing to report. Except that this "no value" reading depends on the
  model: on MSZ-LN25VG2 it is **0**. And 0 °C in winter is a perfectly credible
  temperature, so no filter based on the number itself can unmask it.
- **The plugin therefore no longer judges the value, it judges the situation.** The
  sensor sits in the outdoor unit, so the reading only means something while the
  compressor runs. It is kept only if the unit is on and in a mode that starts the
  compressor, that is, not fan-only. The plausibility check remains as a second line of
  defence.
- **Outside those conditions, the last known value is kept.** Domoticz has no "unknown"
  state for a temperature, such a device always holds a number. Its last-update time is
  what tells you: a value three hours old is easy to spot, a fake zero rewritten on
  every poll is not. A brand-new device will show 0 °C until the compressor first runs.
- Thanks to andrehj, whose units revealed the case.

## v2.2.14 — 2026-08-29 (Bastien1307, Claude)

- **Outdoor temperature: no more nonsense values.** The device could show −63.5 °C.
  Decoding only neutralised the sentinel value −64 exactly, while some units return the
  neighbouring value when the outdoor temperature is unavailable. Verified on
  MFZ-KT25VG and MSZ-AY35VGK. The plugin now only accepts a value between −40 and
  60 °C, from the local side as well as the cloud; outside that range nothing is
  written and the device keeps its last known value.
- **Consequence:** on units that do not report this measurement, the device simply
  stays empty instead of showing polar cold.
- **Worth knowing, verified on real hardware:** the outdoor temperature is only
  available while the **outdoor unit is actually running**. With the air conditioner
  off, or in fan-only mode, the compressor does not start and the unit provides no
  reading. The device then keeps its last known value, which may therefore be old. This
  is not a weather sensor, it is the temperature the machine sees while it works.

## v2.2.13 — 2026-08-29 (Bastien1307, Claude)

- **Fix for 2.2.12: the outdoor temperature targeted unit numbers already in use.** The
  device was meant to start at Unit 200, which is the range of the "Remote lock"
  selectors. As a result the temperature device was never created, the number being
  taken already, and the temperature was written over the first air conditioner's lock
  selector. The range now starts at 170, between the outdoor group counters and the
  locks.
- **Guard added.** The plugin now refuses to write a temperature anywhere other than a
  Temperature device, and logs it. A badly chosen range can no longer silently damage a
  device used for something else.
- **If you installed 2.2.12:** check your remote lock selectors. The plugin refreshes
  them on the next read; should one stay inconsistent, delete it and it will be
  recreated when the hardware restarts.

## v2.2.12 — 2026-08-29 (Bastien1307, Claude)

- **Outdoor temperature.** A device per outdoor group now shows the temperature
  measured outside. It comes from the **local** side first: the sensor belongs to the
  outdoor unit and is relayed by the indoor units, and `pymitsubishi` already decoded
  it without the plugin exposing it. Failing that, the cloud `OutdoorTemperature`
  field takes over where the model provides it. As long as no unit in the group
  reports a value, nothing is written, rather than showing a misleading 0.
- **No existing installation is shifted.** The device sits in a dedicated Unit range
  (200 and up), like the kWh counters. Adding it to the per-AC device list would have
  shifted the unit numbers of every installation already in place.
- **Side fix:** the power corrected by `OUTDOOR_POWER_OFFSET_W` is rounded to two
  decimals. The offset accepts decimal values (13.25 for instance), and without this
  rounding long trailing values could show up.

## v2.2.11 — 2026-08-16 (Bastien1307, Claude)

- **The selector no longer jumps back after a local command.** You changed the mode
  from Domoticz, the display reverted to the old value a few seconds later, then
  settled on the right one a cycle or two after. The command itself had gone through
  fine: the local polling countdown runs on its own, regardless of commands. Sent just
  before it elapsed, a command was therefore read back before the adapter had time to
  apply it, and the plugin wrote the old state over the device. The symptom was random
  by nature, the delay depending on where the command fell in the cycle, and all the
  more visible with an adapter that is slow to confirm. Now, any accepted local command
  pushes the next read back by a full cycle, instead of letting a possibly empty
  remainder run out. The chosen interval is still honoured, no minimum delay is
  imposed. Thanks to andrehj for the report and for the log trace that made the cause
  identifiable.

## v2.2.10 — 2026-08-16 (Bastien1307, Claude)

- **Outdoor group power correction (manual setting, disabled by default).** On
  several multi-splits, the sum of the power values reported by the indoor units
  exceeds what a real energy meter measures on the group's supply, by what looks
  like a constant gap: roughly 13 to 14 W, both at standstill and while running,
  measured on an MXZ-2F42VF3 with an ABB MID meter. The `OUTDOOR_POWER_OFFSET_W`
  constant, at the top of the kWh counters section in `plugin.py`, is subtracted
  from the total published for the outdoor group. It is set to **0**, so nothing
  changes for anyone unless it is edited. It is deliberately **not** exposed in
  the hardware page: the lead is not confirmed yet, and a value entered there
  would look like a settled setting. Anyone wanting to try it edits the value in
  the code and restarts Domoticz, knowing a git update will overwrite it. Note
  also that only the **instantaneous power** is corrected, not the kWh energy
  counter, which is built from energy readings rather than from this power.

## v2.2.9 — 2026-08-16 (Bastien1307, Claude)

- **No more hardcoded French in user-facing text.** The "Unit Infos" device showed
  "Commande locale à …" in French whatever language was selected, while its
  neighbour "Next sync at …" did follow the *Language* setting. Two labels in the
  configuration window (the Internet-connection witness device and the remote
  temperature) had also been left in French. Fixed, and every label has been
  reviewed.
- **Logs stay in French, on purpose.** They exist for diagnosis when a problem is
  reported: keeping them in a single language avoids having to guess what the
  user actually saw on screen. If a message ever blocks you, just ask and it will
  be translated.
- **Modes renamed to MELCloud's vocabulary.** The *Mode* selector goes from
  `Off|Warm|Cold|Vent|Dry|Auto`, inherited from the original plugin, to
  **`Off|Heating|Cooling|Fan|Drying|Auto`**. "Warm" and "Cold" were not the terms
  an air conditioner uses.
- **Existing installs get it too.** An already-created device never goes through
  creation again, so the plugin updates the labels of the *Mode* selector in
  place. It only touches selectors still carrying the original labels — one you
  customised yourself is left alone.
- **Your scripts are unaffected, with one caveat.** Only the **labels** change:
  the levels (0, 10, 20…) and their order are identical. However, a script
  comparing the level's **text** rather than its **value** would stop working —
  now is the time to fix it.
- **In French, nothing changes on screen**: "Warm" was already translated as
  "Chauffage" and "Cold" as "Refroidissement". Only the English was wrong.

## v2.2.8 — 2026-08-14 (Bastien1307, Claude)

- **Nothing changes on screen.** This version observes and logs, it modifies no
  device and no displayed value.
- **The finding.** On a multi-split, the outdoor group's consumption can be
  carried **entirely by a single indoor unit**. Measured on real hardware: the
  living room unit, although **switched off**, reported 887 W while the bedroom
  unit was running, and the bedroom unit reported 0 W. The bedroom counter then
  only moves by the 100 Wh rounding step, a consumption that does not exist and
  that also feeds the group total, which is a sum. On other installations every
  unit measures correctly, so no hard-coded rule would fit.
- **What this version does.** Two markers per unit, written to the log the
  first time they are observed: `measures`, the unit has already reported a
  non-zero power, and `carries_group`, it reports one while switched off, the
  signature of the carrying unit.
- **Why observe before acting.** A unit that never ran has proven nothing, and
  getting it wrong would freeze or remove a legitimate counter. Markers are
  collected first, acted upon in a later version.
- **Persistence.** They are stored per MAC address, separately from the unit
  cache, which cloud discovery rebuilds from scratch every time.

## v2.2.7 — 2026-08-14 (Bastien1307, Claude)

- **Power stuck after a LAN loss, fixed.** When a unit stopped answering over
  the LAN, the plugin simply moved on to the next one and the device kept the
  last watt value it had read, forever. An unplugged unit could therefore show
  900 W permanently.
- **Why the cloud did not catch it.** It does take over for the state, but
  MELCloud provides no instantaneous power at all, so nothing was left to
  correct the value.
- **What changes.** Power is reset to **0** as soon as the unit is reported
  unhealthy, that is after the local layer's failure threshold rather than on
  the first miss, so a single lost poll does not make the value flicker. A log
  line reports it.
- **Cumulative energy is untouched.** It is a total, and it stays valid while
  the unit is unreachable.

## v2.2.6 — 2026-08-14 (Bastien1307, Claude)

- **The plugin version is visible.** It is now part of the plugin name
  ("MELCloud plugin v2.2.6"), i.e. the hardware type Domoticz shows under
  *Setup → Hardware*, and a log line announces it at startup:
  `Plugin : MELCloud v2.2.6 — démarrage`.
- **Why not a field in the parameters.** Domoticz offers no read-only text
  field in the configuration form, and the six available fields (Mode1 to
  Mode6) are already in use.
- **Nothing to do on existing installs.** Hardware is identified by the
  `MELCloud` key, not by the displayed name, so the rename breaks no existing
  configuration.
- **"Wiki URL" link fixed.** It pointed at the Domoticz wiki page, which
  documents the original plugin rather than this fork. It now points to
  <https://github.com/Bastien1307/domoticz-python-melcloud>. The "External URL"
  link still points to melcloud.com, the service being controlled.

## v2.2.5 — 2026-08-13 (Bastien1307, Claude)

- **Swing icons: typo fixed.** The three "Swing" position icons had a misspelled
  base name — `ClimGaucheDroiteOcillation`, `ClimHautBasOcillation`,
  `ClimVerticaleOcillation` — instead of **Oscillation**. Name, archive and
  inner images are now correct.
- **Upgrading an existing install.** The old icons are not recognised under the
  new name, so the plugin loads the new ones at startup and the devices switch
  over on their own (the icon is reassigned on every sync, no ID is hard-coded).
  The three old ones stay in the database, **orphaned**; remove them by hand in
  *Setup → More Options → Custom Icons*. Nothing else to do.
- **Floor consoles (MFZ\*): vertical vane limited to 4 positions.** MELCloud
  does not tell consoles apart from other models and offers everyone the same
  `1..5` selector, while a console only has **4** physical positions. Position
  **5 is now folded back onto 4**, both when sending and when reading (cloud,
  unit over LAN, Mitsubishi app). Other models are untouched and keep their 5
  positions.
- **New installs: the "5" is gone.** A console's vertical vane device is now
  created with **six** entries — `1|2|3|4|Swing|Auto` — instead of seven. No
  more phantom position in the UI.
- **Existing installs: nothing moves.** Domoticz cannot remove a level from an
  already-created device, and the plugin does not touch what exists. Both
  geometries therefore coexist: the plugin reads the **actual** device's levels
  and derives its mapping from them instead of assuming one. In practice, on a
  seven-entry selector `Swing` stays at level 50 and `Auto` at 60; on a
  six-entry one they sit at levels 40 and 50. Your existing scripts are
  unaffected.
- **Removing the "5" on an already-installed console (optional).** Since the
  plugin follows the device's levels, you can do it yourself: *Setup → Hardware
  → Devices*, edit the *&lt;name&gt; - Vane Vertical* selector and delete the "5"
  row. Domoticz renumbers the remaining levels and the plugin follows along,
  with nothing else to do — no need to delete the device or lose its history.
  The selector may show an inconsistent position until the next sync, which
  realigns it.
- **And if you do pick "5".** On a legacy seven-entry selector it is still
  possible: the command is sent as position 4 and the selector snaps back to "4"
  right away, with a log line explaining it. A selector left on "5" moves to "4"
  at the first sync. Note if you drive a console from a script: the command is
  accepted, but the value you **read back** will be that of position 4.

## v2.2.4 — 2026-08-12 (Bastien1307, Claude)

- **kWh counters: daily total fixed.** In the **Counters** tab, today's
  consumption was wrong (often 0) while the **Devices** tab showed the correct
  total. Root cause: the **local** and the **cloud** expose two **different**
  totalisers — the cloud lags behind (the unit only pushes its data to MELCloud
  at intervals) and the local one is rounded to the hectowatt-hour. Both were
  written to the same device, so every cloud reading made the counter go
  **backwards**; Domoticz derives the daily total from the counter's increase,
  which a backwards step wipes out.
- **A single source per air conditioner.** The **local takes priority**: as long
  as it answers, it owns the counter and the cloud does not touch it. The cloud
  only feeds units the local does not serve (cloud-only setup, unreachable Wi-Fi
  adapter). No more alternating between two counters.
- **Monotonic counter.** The plugin no longer publishes a raw reading but a
  **running total**, to which only the **active source's increases** are added.
  Switching source merely sets a new reference: no jump, no gap in consumption.
- **Safety net.** No write can be lower than the total already stored — a plugin
  restart or a newly added unit can no longer push a counter backwards. A unit
  **without an energy meter** (0 Wh) no longer overwrites the existing total.

## v2.2.3 — 2026-07-19 (Bastien1307, Claude)

- **Full unification of log prefixes.** Every line now states its
  **source/nature**:
  - « **Cloud :** » — connection, discovery, unit/energy reads, backoff, HTTP
    errors, **Internet gating** (it only affects the cloud);
  - « **Local :** » — local poll, IP discovery, remote temperature, remote lock;
  - « **Cache :** » — cache load/persist;
  - « **Icônes :** » — icon resolution;
  - « **Action :** » — command coming from **Domoticz** (Domoticz → AC direction);
  - « **Plugin :** » — lifecycle (stop), device creation, internal reflections.
- **Commands**: the **send** line carries the **channel actually used**:
  « Local : commande envoyée … » if the local path takes over, otherwise
  « Cloud : commande envoyée … » (the missing cloud-fallback trace was added).
- Cleaned up a cryptic legacy debug log (« … infos 2. » → « mise à jour du
  device N (vanne horizontale) »).
- **Code cleanup**: removed 2 stale commented-out code lines. The `onNotification`
  callback (never used) is **kept** for plugin-interface completeness but moved to
  `Debug` (« Plugin : » prefix), so it stays out of the normal log.

## v2.2.2 — 2026-07-19 (Bastien1307, Claude)

- **Consistent logs.** The **cloud** flow is now prefixed « **Cloud :** »
  (connection, building/area/floor discovery, unit list, energy, backoff, HTTP
  errors), matching the « Local : » / « Cache : » / « Icônes : » prefixes. The
  **source** of each log line is immediately recognisable.

## v2.2.1 — 2026-07-19 (Bastien1307, Claude)

- **Clearer logs.**
- The MELCloud **search scope** is now shown **in quotes** (`"Devices"` /
  `"Areas"` / `"Floors"` — raw API keys, unchanged) instead of being glued to the
  text. Seeing `0 climatisation(s) … "Floors"` is **normal** — the units live
  under `"Areas"`.
- The cache-reload log no longer says « **sans cloud** » (misleading: it happens
  on **every** startup, before the cloud) but « **depuis le cache local
  (démarrage immédiat)** ». The cloud connects right after if internet is up and
  `Mode2 ≠ off`.
- **French typography**: a space before « : » in all logs (plugin.py +
  melcloud_local.py).

## v2.2.0 — 2026-07-19 (Bastien1307, Claude)

- **Local and cloud intervals reworked.**
- **Local (`Refresh interval wifi (local)`)**: added a **5s** step for
  ultra-responsive local polling (allowed values: 5s, 10s, 20s, 30s *(default)*,
  1m, 2m, 5m, or `Off`).
- **Cloud (`Refresh interval web (cloud)`)**: **removed the overly aggressive
  steps** (1s / 5s / 10s / 20s) that triggered MELCloud throttling (temporary
  account lockout). The cloud now starts at **1 minute**, defaulting to **5 min**
  (values: 1m, 2m, 5m *(default)*, 10m, or `Off`).
- **New "Off" option for the cloud** (the local one already had one), with an
  important behaviour to understand:
  - At **startup**, the cloud is used **exactly once** to **discover the air
    conditioners** (unit list + MAC addresses). This step is mandatory: without
    it, a **fresh install** could never find the units (the local layer needs the
    MACs to target the adapters).
  - **Once discovery is done**, the cloud goes **completely silent**: **no** more
    cloud requests at all, **including energy** (the 30-min `ListDevices` refresh
    is disabled too) and no more reconnection attempts. Everything then runs
    through the **local** layer and the persisted **cache**.
  - **Optimisation**: at startup, if the **cache already holds every unit with
    its MAC**, cloud discovery is **skipped entirely** — the plugin is muted from
    the very start, without a single `login`/`ListDevices`. The cloud is thus
    only really used on the **first** install (empty cache) or after adding a new
    unit. (The kWh meters are left untouched on this path: the local layer fills
    them in afterwards.)
- **Both local and cloud off** (`Mode1=off` + `Mode2=off`): this is allowed, but
  a **clear warning** (`Domoticz.Error`) is logged at startup — after the initial
  discovery, **no** data is refreshed anymore.

## v2.1.4 — 2026-07-19 (Bastien1307, Claude)

- **Logs are now entirely in French**, **fixed** (independent of the `Language`
  setting). Every remaining English or mixed log line in `plugin.py` and
  `melcloud_local.py` has been translated: MELCloud connection, building / area /
  floor discovery, unit polling, commands sent (heat, cool, fan, dry, auto, off),
  setpoint, energy refresh, HTTP errors, local scan cycle, etc.
- Rationale: when troubleshooting with a user in another language, if I ask them
  to look for a given log line, they must see **exactly the same text** as I do.
- **Device names** (the `tr()` function) are unchanged: they still follow the
  language selected in the plugin. Only the logs are affected.
- Additional cleanup: **all code comments** (German, English and missing French
  accents) have been rewritten in correct French, and the last remaining English
  log (the `Found N devices in building...` summary in `searchUnits`) has been
  translated.

## v2.1.3 — 2026-07-19 (Bastien1307, Claude)

- Robustness: if the user deletes a unit's devices in Domoticz (keeping the
  others), they are now **recreated automatically**. Previously device creation
  was guarded by `len(Devices)==0`, so deleted devices were never recreated and
  `onHeartbeat` crashed with a `KeyError`. Device creation is now idempotent
  (per unit) and ensured before every sync. (Reported by harrykausl on the forum.)

## v2.1.2 — 2026-07-19 (Bastien1307, Claude)

- pycryptodome compatibility: the Debian/Raspberry Pi apt package
  (`python3-pycryptodome`) exposes the module as `Cryptodome`, not `Crypto`, so
  `import Crypto` failed even though pycryptodome was installed — the local layer
  was wrongly disabled and everything fell back to the cloud. A `Cryptodome` →
  `Crypto` bridge is now set up before importing the vendored lib, so both the
  pip and apt install methods work. (Reported by harrykausl on the forum.)

## v2.1.1 — 2026-07-18 (Bastien1307, Claude)

- Cloud refresh interval (Mode2) is now robust to an empty/invalid value: an
  empty field no longer crashes `onStart` (`int('')` raised an exception),
  falling back to 120 s like the local interval (Mode1) already did.

## v2.1.0 — 2026-07-15 (Bastien1307, Claude)

**French UI**
- Devices and selectors created at startup are **translated to French** when the
  `Language` parameter is set to French; every other language stays in English.
  Covers device names (Mode, Fan, Setpoint, horizontal/vertical Vane, Room Temp,
  Unit Infos, Remote lock, Consumption, Outdoor group) and selector labels
  (modes, fan speeds, vane swing, lock levels).
- The **configuration form** stays in English: its labels are frozen by Domoticz
  before the plugin runs and cannot be translated.
- No effect on an existing install (Domoticz never renames an existing device)
  nor on the internal logic (dispatch by unit number).

## v2.0.0 — 2026-07-11 (Bastien1307, Claude)

**LOCAL control first, MELCloud as fallback** — architecture change: the plugin
is no longer a MELCloud client, it is a LAN driver that keeps the cloud as a
safety net. Based on a campaign of real-world tests against MAC-577IF-2E
adapters (HTTP, port 80).

- **Local layer** (`melcloud_local.py` + the [pymitsubishi](https://github.com/pymitsubishi/pymitsubishi)
  0.5.2 library, vendored in `pymitsubishi/`): real-time state reads and commands
  (power, mode, setpoint, fan, vanes) straight over the LAN.
- **Two independent poll rates**: `Refresh interval wifi (local)` (10 s to
  5 min, or Off) and `Refresh interval web (cloud)` (fallback).
- **Zero-config network discovery**: IPs resolved by MAC (ARP table, then a
  progressive LAN scan; subnets inferred from the IPs of the other Domoticz
  hardware via the local API → works inside a **bridged Docker container** too).
  **Identity is always verified against the MAC** returned by the unit before
  anything is sent; an IP is revoked and rediscovered if DHCP reassigns it.
- **Persisted cache** (`Domoticz.Configuration`): units + IPs → **startup and
  operation are 100 % local, with no internet**.
- **Automatic failover**: 3 consecutive local failures → polling and commands go
  through the cloud, with periodic local retries (self-healing). The
  anti-flapping guards now apply to the cloud path only (local data is reliable
  → direct writes, no debounce).
- `requirements.txt` (`pycryptodome`, `requests`) + `customstart.sh` wiring for
  Docker installs. Without pycryptodome: clean cloud-only mode with an explicit
  message.
- The internet-witness device (Mode4) now only suspends the cloud path.

**Remote temperature**
- `Remote temp` parameter (`mac=idx,mac=idx`): each unit regulates on a
  **Domoticz room thermometer**, re-injected on every local poll. Empty = the
  built-in sensor (historical behaviour).
- The injected value is rounded to a **0.5° step** depending on the mode: UP in
  cool/dry, DOWN in heat, nearest otherwise (the unit ignores tenths; the
  conservative rounding avoids stopping too early). Exact multiples of 0.5 are
  left untouched.

**Power**
- **Real instantaneous power (W)** in the kWh counters (the cloud always
  reported 0 W) + per-outdoor-group sum.

**Remote-control lock** — new per-unit selector (Unlocked / Power / Mode /
Temperature / All), a local-only feature the cloud does not expose.
- **On plugin shutdown**: active locks are **physically released** (without
  touching the Domoticz selectors) — nobody is left stuck with a dead remote in
  hand if Domoticz is switched off.
- **On startup**: if a selector says "locked", the lock is **re-applied** as soon
  as the unit answers locally.

**Icons & interface**
- Icons resolved **by name** — no hard-coded icon IDs left. Missing base → the
  bundled `icons/<Base>.zip` is loaded automatically; base already in the
  database (historical manual upload) → linked as-is, **with no duplicate**.
  Falls back to a standard icon if the zip is absent.
- 26 icon zips bundled in `icons/` (finding: Domoticz only reads ONE icon per
  plugin zip — a multi-icon zip keeps just the last line of icons.txt).
- **Floor-console vs wall-split detection by model** (`MFZ*` = console) for the
  vertical vane icons — replaces a hard-coded room name.
- The `if Level == …: image = …` chains in `onCommand` replaced by map lookups
  (single source of truth).
- `_update_if_changed` now compares the icon too: a device whose value is stable
  still receives its new icon after an ID change.

**Misc**
- Repetitive logs cleaned up (local poll is silent outside Debug). README
  rewritten, plus these release notes.

## v1.1.0 — 2026 (Bastien1307, ChatGPT) — on top of schurgan v1.0.0

Fixes and major additions relative to the upstream repository
(https://github.com/schurgan/domoticz-python-melcloud):

- **Setpoint = a real Thermostat** (Type 242/SetPoint, 0.5° precision) instead of
  the original Selector Switch with 1° steps (`16|17|…|31`) — finer control and a
  fitting UI.
- **End of the On/Off flapping**: frame validation (rejecting physically
  impossible "zeroed-out" cloud snapshots) + debounce on the Mode selector
  (confirmation over 2 reads) + dirty-check on device writes.
- **End of the SIGABRT crashes**: a single connection point with a
  no-parallel guard, idempotent `onConnect`, type guards on every response,
  duplicate units purged.
- **Energy counters (kWh)** per unit (Unit 100+) and per **outdoor group**
  (Unit 150+, multi-split sum), refreshed periodically via ListDevices.
- **GMT Offset field removed**: automatic UTC→local conversion (`astimezone`,
  DST handled).
- Optional **internet-witness device** (Mode4) through the local JSON API.
- **API backoff** on repeated HTTP errors (500/429).

## v0.1 → v1.0.0 (gysmo38, schurgan, Dalonsic, ChatGPT)

History of the original cloud plugin: see the header of `plugin.py` and
https://github.com/schurgan/domoticz-python-melcloud.
