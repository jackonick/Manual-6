# Manual 6

Manual 6 is a semi-realistic manual gearbox for GTA VI (Xbox Series build **1.0.2.1**) on **VIctory-family PC layers**
(VIctory forks, Darner, cherrypick and other Rust forks of VIctory), played with a **controller**.

It doesn't replace the game's gearbox, it *drives* it: the game's own clutch, shift timing, torque cut, rev limiter
and engine braking do the work, and the mod only tells the gearbox which gear to hold. So it feels native: shifts take
the time the car's handling says, a too-early upshift bogs, holding a gear through a corner works, and a downshift
brings the revs up to the top.

Only **your** car is touched. Traffic drives as normal.

## Controls (game's default controller layout)

| Button | In a car |
|---|---|
| **B + X together** | Switch manual ⇄ automatic |
| **B (tap)** | Shift up |
| **X (tap)** | Shift down |
| **LB (hold)** | Clutch in (manual only): no drive to the wheels, the engine revs free |
| B / X (hold) | The game's own action (smash window / melee, duck) |
| RT / LT / A | Gas / brake + reverse / handbrake, as always |

- Reverse: stop in 1st and hold LT, exactly like stock.
- A downshift that would wildly over-rev the engine (past ~115% of the redline) is refused.
- Mission/script gear limits are respected.
- Electric cars (no gears) are left alone.
- The clutch: held, the gearbox gives the wheels no torque (the game's own "no drive" state, the one it uses
  in a shift), so the engine revs free; let go and the game takes up the drive again. On foot LB is the game's
  as always (weapons); in a car it is the holster / trunk menu, which the clutch takes while you drive in
  manual. At a standstill the game's own hold still keeps the car from rolling back on a slope.
- **Don't use L3 + R3 as a toggle:** it's the game's special ability, and that effect crashes some layers.

Optional: a small gear display (gear, MANUAL/AUTO, RPM, rev bar; flashes red on a refused downshift):
`tools/Gear-Overlay.ps1` on Windows, fed by `VICTORY_MANUAL_HUD=<file>`.

## Install

**Easiest: hand it to your AI coding agent.** Give it this whole folder and say:

> Read AI-INSTALL.md and install this mod into my layer.

It needs your layer's source code (this is a source mod: it's compiled into the layer). The agent adds one module,
two call sites, builds, and runs the tests.

**By hand** (Rust VIctory-family forks): see AI-INSTALL.md, it's three small edits. `patches/example-integration-victory-fork.diff`
shows them on one fork.

**Other languages / non-VIctory runtimes:** SPEC.md has everything the mod knows about the game (function, struct
offsets, arguments, button layout), so it can be ported.

## Settings (environment variables)

| Variable | Effect |
|---|---|
| `VICTORY_MANUAL=1` | Start in manual (default: automatic until B+X) |
| `VICTORY_MANUAL=0` | Don't install the mod at all |
| `VICTORY_MANUAL_KEYS=up,down` | Other shift buttons, e.g. `RB,LB` (names: A B X Y LB RB LS RS UP DOWN LEFT RIGHT VIEW) |
| `VICTORY_MANUAL_CLUTCH=<button>` | The clutch button (default `LB`; `off` for none) |
| `VICTORY_MANUAL_HUD=<file>` | Keep the gear display's status line in that file |
| `VICTORY_MANUAL_LOG=1` | Log every gearbox twice a second (for debugging) |

## Layer hooks (optional)

Two functions a layer can call once at start; the mod works without them.

- `manual_gearbox::set_in_vehicle(fn() -> Option<bool>)`: whether the player sits in a vehicle, by the game's
  own word. The mod otherwise finds the player's car by its throttle alone, and on foot a parked car beside
  you can look like it (shift taps were taken on foot). larp asks the natives `IS_PED_SITTING_IN_ANY_VEHICLE`
  and `IS_PED_ON_FOOT` (both must agree) from the game's script tick; `GET_VEHICLE_PED_IS_USING` and
  `IS_PED_IN_ANY_VEHICLE` are not enough (they keep naming the car after you get out). See SPEC.md.
- `manual_gearbox::set_reading_sink(fn(Reading))`: each update of your gearbox while you sit in a car (rpm,
  rev limiter, gear, clutch, manual), for a gauge the layer draws. `extras/larp-gauge` is one: a see-through
  racing-style rev counter whose gear circle turns yellow with the clutch held.

## Status

- Tested on Windows 11 with an RX 7600, on one VIctory fork, in several driving sessions, and on Linux (CachyOS,
  Proton, RX 7600) in larp with the clutch, the in-vehicle hook and the gauge.
- The game build must be **1.0.2.1**. On anything else the mod checks the function's bytes, finds they differ, logs a
  warning and does nothing.
- Crashes seen during testing were the layer losing the GPU device, which these layers also do without the mod.

## License

GPL-3.0-or-later (it contains code derived from VIctory). No game files or game code are included; only addresses
and field offsets found by reverse engineering.
