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
| +0x50 | i32 | drive state (how the engine's torque reaches the wheels, below) |
| +0x58 / +0x60 | f32 | clutch now / target (1.0 in: the update writes 1.0 to both when a shift completes) |
| +0x6c | u8 | with drive states 1 and 2: set, no torque |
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

## The drive state

After the gearbox update the drivetrain update (`0x145198890`) passes the engine's torque through
`0x145199b70(gearbox, torque)`, which gives the wheels, by the drive state at `+0x50`: **0** all of it; **1, 2**
all of it unless the byte at `+0x6c` is set, then none; **3** none; **4** the torque times the clutch at `+0x58`;
anything else none. The game's own shift goes through 3 and 4.

The clutch: while it is held, the mod writes 3 to `+0x50` when the update returns (so the drivetrain after it
drives no wheels and the engine revs free), and puts the game's own state back at the next update's entry, so
the gearbox's own logic never sees it. Writing the clutch fields (`+0x58`/`+0x60`) does nothing outside a shift.

## In a vehicle (1.0.2.1 natives)

| Native | Id | Handler RVA | Arguments (cells) | Use |
|---|---|---|---|---|
| `IS_PED_SITTING_IN_ANY_VEHICLE` | `0x124601077D955A79` | `0x4BF6260` | ped (2) | true only while seated |
| `IS_PED_ON_FOOT` | `0x4C80A64DFE011982` | `0x4BD1280` | ped (2) | |
| `GET_VEHICLE_PED_IS_USING` | `0xE5D157829F6B52FE` | `0x4BF5050` | ped (2), 0 | keeps naming the last car on foot |
| `IS_PED_IN_ANY_VEHICLE` | `0xE2DA35F466854298` | `0x4BF5E90` | ped (2), 3 flags | with the flags 0 it said yes on foot |
| `GET_ENTITY_SPEED` | `0x5ACC207E04945AEF` | `0x3C0A900` | entity (2) | m/s |

Sitting and not on foot, both: the player is in a vehicle. Natives run from a game script thread (larp calls
them from its hook on `PLAYER_PED_ID`'s handler).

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
