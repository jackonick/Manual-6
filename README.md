# RobbinU Manual Gearbox

A semi-realistic manual gearbox for GTA VI (Xbox Series build **1.0.2.1**) on **VIctory-family PC layers**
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
| B / X (hold) | The game's own action (smash window / melee, duck) |
| RT / LT / A | Gas / brake + reverse / handbrake, as always |

- Reverse: stop in 1st and hold LT, exactly like stock.
- A downshift that would wildly over-rev the engine (past ~115% of the redline) is refused.
- Mission/script gear limits are respected.
- Electric cars (no gears) are left alone.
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
| `VICTORY_MANUAL_HUD=<file>` | Keep the gear display's status line in that file |
| `VICTORY_MANUAL_LOG=1` | Log every gearbox twice a second (for debugging) |

## Status

- Tested on Windows 11 with an RX 7600, on one VIctory fork, in several driving sessions. Linux/Proton builds should
  work (the hook is plain x64 code patching) but haven't been tested.
- The game build must be **1.0.2.1**. On anything else the mod checks the function's bytes, finds they differ, logs a
  warning and does nothing.
- Crashes seen during testing were the layer losing the GPU device, which these layers also do without the mod.

## License

GPL-3.0-or-later (it contains code derived from VIctory). No game files or game code are included; only addresses
and field offsets found by reverse engineering.
