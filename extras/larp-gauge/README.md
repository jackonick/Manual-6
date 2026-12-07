# Driving gauge (larp)

A see-through rev counter in the style of a racing game's, drawn by the layer over the presented frame at
the bottom right while the player sits in a car: ticks every 200 rpm, a red zone from 88% of the rev limiter,
a needle that eases toward the revs, the gear in a circle at the centre (green; **yellow while the clutch is
held**), and the speed in large italic digits with MPH or KM/H.

It is written for **larp** (a D3D12 layer of the VIctory family: `crates/larp-gpu`). The gearbox mod feeds it
through `manual_gearbox::set_reading_sink`; nothing in the mod depends on it. Other layers can take the shader
and the atlas as they are and draw them their own way.

| File | What it is |
|---|---|
| `gauge.rs` | larp-gpu module `gauge`: the pass (root signature, a pipeline per back buffer format, the atlas in a raw buffer), `set(Reading)` and `record(...)` |
| `gauge.hlsl` | vertex `vs` and pixel `ps` shaders: every shape from distance functions, the text from the atlas, premultiplied alpha, ST 2084 when the back buffer is HDR10 |
| `atlas.r8` | the glyph atlas, 1024 x 160, one byte a texel (made by `make_atlas.py`) |
| `make_atlas.py` | remakes the atlas from Fira Sans Condensed SemiBold Italic |
| `FONT-OFL.txt` | the font's licence (SIL Open Font License 1.1): the atlas is rendered from it |
| `preview.py` | renders `gauge_drive.png` and `gauge_clutch.png` on the CPU with the shader's math, to see it without the game |

## Into larp

1. Copy `gauge.rs` to `crates/larp-gpu/src/gauge.rs`, and `gauge.hlsl` and `atlas.r8` to
   `crates/larp-gpu/src/gauge/`. Declare `pub mod gauge;` in `crates/larp-gpu/src/lib.rs` (and re-export it from
   larp-hle with `pub use larp_gpu::gauge;` if the app reaches larp-gpu through it).
2. `crates/larp-gpu/build.rs` compiles the HDR pass with dxc; compile `src/gauge/gauge.hlsl` there too, entries
   `vs` (`vs_6_0`) and `ps` (`ps_6_0`), into `OUT_DIR/gauge_vs.dxil` and `gauge_ps.dxil` (empty files when there
   is no dxc: the gauge then says so once and is not drawn).
3. In the present paths, after the title's picture and planes are drawn and before the layer's panels:
   ```rust
   if crate::gauge::shown() {
       // the back buffer to D3D12_RESOURCE_STATE_RENDER_TARGET if it is not there
       crate::gauge::record(host, list, &back, [width, height], format);
   }
   ```
   (`Host::present` in `host.rs`, and frame generation's present in `dlssfg.rs`.)
4. `crate::hdr::hdr10_ui_white()`: the interface's white in nits while the swap chain presents HDR10, else
   `None`.
5. Feed it from the gearbox, where the mod is installed:
   ```rust
   larp_hle::manual_gearbox::set_reading_sink(|r| {
       larp_hle::gauge::set(larp_hle::gauge::Reading {
           rpm: r.rpm, top_rpm: r.top_rpm, gear: r.gear, clutch: r.clutch,
           speed: /* the player's vehicle's speed in m/s, if known (GET_ENTITY_SPEED) */ None,
       })
   });
   ```
   The speed comes from the layer: larp reads `GET_ENTITY_SPEED` of the player's vehicle twenty times a second
   in the game's script tick. With `None` the speed reads 0.

Settings: `LARP_GAUGE=0` never draws it, `LARP_GAUGE_UNITS=kmh` for km/h, `LARP_GAUGE_SCALE` (0.5 to 2) its size.
