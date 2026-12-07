# Installing the manual gearbox: instructions for an AI coding agent

You are adding a source mod to a GTA VI PC translation layer from the VIctory family (Rust). Work in the user's layer
repository. Don't publish or push anything unless the user asks. Read README.md (what it does) and SPEC.md (game
facts) first if you need context.

## 0. Check it fits

1. The layer is Rust and loads/runs the title's x64 code itself (VIctory, a VIctory fork, Darner, cherrypick...).
   If it is not Rust, port the logic using SPEC.md instead of these steps.
2. Find two places in the layer:
   - **A. Where the title image is mapped and its imports bound, before title code runs.** In VIctory forks this is
     usually `apps/victory/src/run.rs`, near other title hooks (look for `image.base()`, `spawn_main`, or calls like
     `readback::install`). You need the image's mapped **base address** (a `usize`).
   - **B. Where gamepad readings for the title are built** (the GameInput HLE, often
     `crates/victory-hle/src/modules/gameinput.rs`; search for `GameInputGamepadState`, `left_trigger`, `buttons`).
     You need, for each reading: the button bits in **GameInput's layout** (Menu 0x1, View 0x2, A 0x4, B 0x8,
     X 0x10, Y 0x20, DPadUp 0x40, DPadDown 0x80, DPadLeft 0x100, DPadRight 0x200, LeftShoulder 0x400,
     RightShoulder 0x800, LeftThumbstick 0x1000, RightThumbstick 0x2000) and the two triggers as 0..1 floats.
     If the fork stores another layout, convert to and from it around the call.
3. Pick the crate that holds B (usually `victory-hle`). The module goes there.

## 1. Add the module

Copy `src/manual_gearbox/` (both `mod.rs` and `hook.rs`) into that crate's `src/`, and declare it, Windows only:

```rust
#[cfg(windows)]
pub mod manual_gearbox; // Manual gearbox
```

Dependencies it needs (most forks have them already): `anyhow`, `tracing`, and `windows-sys` (0.59 or newer) with
features `Win32_System_Memory`, `Win32_System_Diagnostics_Debug`, `Win32_System_Threading`, `Win32_Foundation`.
Add any missing feature to that crate's `Cargo.toml`. Proton/Wine builds still compile for a Windows target, so
`cfg(windows)` is right there too.

## 2. Install the hook (place A)

Once, with the mapped image base, **before any title code runs**:

```rust
// SAFETY: the mapped title image, none of whose code has run yet.
#[cfg(windows)]
unsafe { your_crate::manual_gearbox::install(image_base) };
```

`install` checks the bytes at the gearbox function and does nothing (logging a warning) on another game build.

## 3. Filter the pad (place B)

For **each real gamepad reading**, before the title sees it:

```rust
#[cfg(windows)]
{
    buttons = crate::manual_gearbox::filter_pad(buttons, left_trigger, right_trigger, std::time::Instant::now());
}
```

It returns the buttons the title should get (it hides the shift taps and the B+X switch while the player drives; on
foot everything passes untouched). Call it once per reading, from the thread that polls the pads. If the fork merges
several pads into one, filter the merged reading. `patches/example-integration-victory-fork.diff` shows both edits on
one fork.

## 3b. Optional: the layer hooks

If the layer can ask the game whether the player sits in a vehicle (natives in SPEC.md), register it once,
with the install: `your_crate::manual_gearbox::set_in_vehicle(f)` where `f: fn() -> Option<bool>` (`None`:
cannot tell). With it the mod never takes shift taps on foot. A layer that draws a gauge can take the
readings with `set_reading_sink(f)` (`extras/larp-gauge` is one, for larp).

## 4. Build and test

- `cargo test -p <crate> manual_gearbox`: 12 tests (pad logic, gear choice, player detection, the hook thunks).
- Build the layer the way the fork normally does.
- Run the game. The log should show, at start:
  `manual gearbox hooked (both shift buttons together switch it; ...) at=0x145199c60`.
  A warning saying the bytes differ means a different game build: stop and tell the user.
- In a car, after a few seconds of driving: `manual gearbox: the player's car found`. Press B+X:
  `manual gearbox switched on`. Tap B / X to shift.

## 5. Tell the user

Controls: B+X switch, B up, X down (hold for the normal actions), LB held the clutch (manual), never L3+R3 as a
toggle (game's special ability).
Optional env vars are in README.md. On Windows the gear display is `tools/Gear-Overlay.ps1 -File <hud file>` with
`VICTORY_MANUAL_HUD=<hud file>` set for the game.

## Troubleshooting

- **Never finds the car:** the pad filter isn't being called (no trigger values reach the mod), or it gets triggers
  in another range. `VICTORY_MANUAL_LOG=1` logs `lt`/`rt` and each gearbox's `throttle`; the player's throttle follows
  RT closely.
- **Shifts happen but buttons also trigger game actions:** the filtered buttons aren't what the title receives; make
  sure the returned value replaces the reading.
- **Crash at start:** something else already patched the same function entry (another hook at 0x145199c60). `install`
  refuses if the bytes differ, so this should show as a warning instead.
