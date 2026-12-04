# What the mod knows about the game (GTA VI Xbox Series 1.0.2.1)

Addresses are virtual addresses at the preferred image base `0x140000000`; RVA = address − `0x140000000`. Found by
reverse engineering (static analysis of the executable plus logged test drives). No game code is reproduced here.

## The gearbox update

`0x145199c60` (RVA `0x5199c60`): called for every simulated vehicle with gears, every physics step.

- Prologue: `41 57 41 56 41 55 41 54` (`push r15; push r14; push r13; push r12`): 8 bytes, position independent,
  safe to relocate into a thunk.
- Arguments (Windows x64):
  - `rcx` = gearbox.
  - `xmm1` = throttle 0..1 (the driver's RT, slightly smoothed; the game sets it to 0 itself while it shifts and at
    the rev limiter).
  - `xmm2` = engine idle speed, rad/s (e.g. 78.54 = 750 rpm).
  - `xmm3` = engine top speed, rad/s (e.g. 628.3 = 6000 rpm).
  - 5th argument (stack, `[rsp+0x28]` at entry) = engine speed now, rad/s (the function multiplies it by 60/2π).
- Called via `0x1451998f0` (a wrapper; gearboxes with flag `+0xf5` set, the gearless/electric ones, go to
  `0x1424e55a0` instead) from the drivetrain update `0x145198890`.
- At its end it clamps the gear it wants into the allowed range:
  `wanted = clamp(wanted, gearbox+0xdc, gearbox+0xd8)`, then shifts toward `wanted` with its own shift timer, clutch
  and torque cut, and its rev limiter `0x14519e150` cuts the throttle at the top of a gear.

## Gearbox fields

| Offset | Type | Meaning |
|---|---|---|
| +0x08 | ptr | handling data (gear ratio table at +0xb8, count u16 at +0xc0, flags at +0xf0) |
| +0x28 | ptr | gear ratios, f32 per gear index (reverse negative, forwards positive and descending) |
| +0x58 / +0x60 | f32 | clutch now / target |
| +0x70 | f32 | shift timer |
| +0xc4 | i32 | engaged gear index |
| +0xcc | i32 | wanted gear index |
| +0xd4 | i32 | number of gear indices (reverse + forwards) |
| +0xd8 | i32 | highest allowed gear (initialised to the top gear) |
| +0xdc | i32 | lowest allowed gear (initialised to 0) |
| +0xe0 | i32 | highest gear the limiter allows at this speed |
| +0xe4 | i32 | reverse index (−1 if none) |
| +0xe8 | i32 | first forward gear index |

Typical road car: 7 indices, reverse 0, first 1, top 6.

## How the mod uses it

At entry of `0x145199c60`, for the player's gearbox only, in manual mode: save `+0xd8`/`+0xdc`, write both to the
driver's gear (in first gear the lowest stays at reverse, so stopping and backing up work as stock; the held gear is
clamped into the game's own limits so mission caps win), and restore both when the function returns (an after-stub
on the return address). Nothing else ever sees the changed limits.

**Player's car:** the gearbox whose `xmm1` throttle follows the pad's RT. A partly pressed trigger the throttle tracks
within 0.1 is strong evidence. A released or full trigger the throttle agrees with is weak evidence. A disagreement
removes a candidate, except while the game itself holds the throttle shut (a shift under way, `+0xc4 != +0xcc`, or
revs ≥ 95% of top). The player keeps its place until its own evidence fails.

**Over-rev check:** revs after a downshift = engine speed × ratio[new] / ratio[engaged]; refused above 115% of top.

## Controller layout (game's default)

Decoded from the game's controller layout data. In a car: RT gas, LT brake/reverse, A handbrake, RB handbrake-alt /
drive-by, LB holster / trunk menu, L3 horn, R3 look behind, Y exit, X duck / autodrive toggle, B smash window /
vehicle melee. D-pad: up phone, left vehicle menu, down radar mode, right character switch. **L3+R3 = special
ability.** Hence the mod's B/X taps with hold-through, and B+X as the switch.
