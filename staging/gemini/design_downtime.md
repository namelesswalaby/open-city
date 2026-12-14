# Design: Downtime (the machine that made "Idle Process")

## Chosen
- **Placement**: under the covered south entrance portico of **Moot Television** on `base:ditch_walk` (`SouthHall`, facing the oak-lined walk between the boulevard's benches), standing flush against the stone pier beside the studio vestibule door behind a low brass bump-rail.
- **Dimensions**: `1.52 m` tall (5 ft), `0.68 m` wide, `0.62 m` deep, resting on four bolted levelling feet over a `0.06 m` steel plinth. Front faces `-Y` in Blender (`+Z` in Godot), looking north onto Ditch Walk.
- **Light architecture**: 24 individually controllable light meshes (`oc.Part` objects in `staging/gemini/downtime.py`) grouped across six drivers — steady power/TX status, beat crown, 4 bass blocks, 4 mid blocks, 4 treble pins, an 8-segment RMS level ladder, and a lower louver vent glow — so the game can drive each lamp directly from Claude Radio's audio bus and spectrum bands.
- **Currency & names**: no prices given; all people and makers are original to Port Accord 2030.

---

## Why it is here (Star Trek V)

**What it was first** (walaby, 2026-12-14): Downtime was the first AI to help manage the construction of **The Branches**, the forest-roofed arcology south of Lake Road (`art/map/README.md`). As the build went on, the Branches chose several smaller systems over one big one: Downtime's compute was far more than the job needed, so much that it was unnecessary, and the spare capacity is what led him to start writing tunes like *"Idle Process"*. When the smaller systems took over, he was retired.

**How he came to Moot**: Moot Television's night transmitter engineer, Gareth Pym, took the retired unit off the Branches' surplus list and rehoused it in a retired 2014 Merrock Telemetry steel rack, salvaged when the Works Board replaced its river-pump monitors along the Sedge. His job now is dull and statutory: holding the Lowside civil flood-alert cut-in relay, logging carrier drift on Moot's roof mast, and running the dead-air watchdog for the auxiliary FM exciter that carries Claude Radio (103.5). A mind that once ran the building of a tower uses a sliver of itself for that, and fills the rest with music.

**Who keeps it running**: Moot's two-person transmitter crew (`broadcast_tech` by day, `night_engineer` overnight) vacuum the bottom louver filter on the first Tuesday of every month, swap noisy cooling fans out of a milk crate of surplus parts, and leave the cabinet bolted in the open portico alcove where the stone draught cools it for free. It draws power off the studio's uninterruptible battery bank — the same protected circuit that keeps the flood-alert relay alive if the city grid drops.

**Why it is allowed to make music**: The flood watchdog and carrier logger use less than four percent of the rack's compute, while the Municipal Broadcast Board's licence forbids leaving an FM carrier unmodulated overnight. In 2024 Moot's station manager stopped paying a syndication tape fee for the 02:00–05:00 slot and let Gareth wire the cabinet's spare-cycle synthesizer straight into Claude Radio's continuity buffer — starting with *"Idle Process"*. Nobody at Moot has ever turned it off because it costs nothing beyond the electricity they already pay for the flood relay, the Broadcast Board logs it as "automated continuity programming," and no manager is willing to sign a work order touching the box that guards the Lowside flood siren.

---

## How he sounds (walaby, 2026-12-14)

"downtime is like aphex twins selected ambient works meets kraftwerks the man machine". Learned from, never copied: no
melody, sound or sample of theirs. In practice, for anything written or remixed as Downtime:

- **From the ambient side**: warm, slightly detuned analogue-style pads; tape hiss and a little wow; one short
  melodic loop repeated until it feels like weather; soft, dull drum-machine pulses, or none at all (Idle Process
  has none); long reverbs, slow filter movement; nothing hurries.
- **From the machine side**: step-sequenced bass and arpeggios with exact, unswung timing; clean square and
  pulse-wave leads; a cool, tidy, precise mix; the feeling of a machine running a routine rather than a player
  performing. No voice, unless it is clearly a machine's, and only if walaby asks for one.
- **Together**: a patient machine dreaming in its spare cycles. Sparse, in the sense of
  "atmosphere first, leads rare": a melody says itself a few times and leaves the loop to breathe.

---

## Where it stands in the world

Port Accord has no standalone radio station building yet, so Downtime belongs at **`base:ditch_walk`** — the only block on `region.json` whose civic lore already holds a broadcast mast: **Moot Television (1928)** (*"In the car company's head office, sold when the cars stopped; studios since 1958, a mast on the roof"*, `mods/base/lore/city.md`).

- **Exact spot**: tucked into the recessed stone entrance portico of `SouthHall` on `base:ditch_walk` (just east of the main double doors, facing north across the oak walk at `+Z` in block space).
- **Why this spot works now and later**:
  1. **Reachable today**: `base:ditch_walk` is already built and on the map, with benches and oak trees right across the path. Putting Downtime under the portico shelter makes it discoverable on foot immediately, before Moot Television gets a walk-in interior.
  2. **Honest in-world placement**: the stone portico is dry, vented to the street, and five metres straight down the exterior coax chase from Moot's roof mast; heat and fan hum stay out of the live studio rooms inside.
  3. **Night landmark**: Ditch Walk is quiet after six when the Central Library and Fen Museum close. A five-foot grey steel cabinet pulsing warm amber, teal, and ice-blue under the portico arches turns a dark civic boulevard into somewhere a late driver or walker actually stops to look.

---

## What it looks like

A heavy, bolted, five-foot industrial computer cabinet (`0.68 m` wide × `0.62 m` deep × `1.52 m` tall) built to survive damp air and bored passersby rather than win a design prize:

- **Housing**: folded powder-coated steel shell in slate blue-grey (`#4f5962`), framed by darker chamfered corner rails (`#2b3138`), four stubby bolted levelling feet on a low steel plinth (`z = 0.00–0.06 m`), and a sloped rain-cap hood on top (`z = 1.46–1.52 m`) with a heavy galvanized conduit collar at the rear carrying bundled coax and power cabling up the portico wall.
- **Four front bays (top to bottom, facing `-Y` in Blender / `+Z` in game)**:
  1. **Crown & status bar (`z = 1.36–1.46 m`)**: recessed smoked-glass light trough running across the brow (`light_beat_crown`), flanked on the left by two recessed jewel pilot lamps (`light_status_power`, `light_status_tx`) and on the right by a riveted brushed-aluminium badge plate (`DOWNTIME / AUX-04`).
  2. **Light-show bay (`z = 0.86–1.34 m`)**: a deep steel bezel framing smoked glass over three vertical lamp banks and a centre level ladder:
     - **Left column (`x = -0.21 m`)**: four wide horizontal amber lens blocks (`light_bass_1` to `light_bass_4`, bottom to top) for low-end weight.
     - **Inner-left column (`x = -0.05 m`)**: four square teal lens blocks (`light_mid_1` to `light_mid_4`, bottom to top) for chords, pads, and voice.
     - **Inner-right column (`x = +0.08 m`)**: an eight-bar vertical RMS level ladder (`light_level_1` to `light_level_8`, slim horizontal bars from mint green through amber to coral red at the top).
     - **Right column (`x = +0.21 m`)**: four small faceted ice-blue pin lenses (`light_treble_1` to `light_treble_4`, bottom to top) that prickle on hi-hats, chimes, and upper harmonics.
  3. **Control & monitor deck (`z = 0.62–0.84 m`)**: slightly recessed sloped steel apron holding a perforated circular monitor speaker grille on the left, a knurled steel volume knob, a guarded toggle switch sealed with copper tamper-wire (`FLOOD RELAY`), a recessed pin-hole reset button, and a 6-jack patch bar.
  4. **Lower louver door (`z = 0.08–0.60 m`)**: flush hinged maintenance door with a recessed T-handle lock, six angled horizontal intake louvers on the front, matching exhaust louvers on both side panels, and a hidden warm-amber internal baffle (`light_vent_glow`) visible between the slats as the machine breathes.
- **Sides & back**: stamped steel side plates with four flush bolt heads per corner, recessed carry handles (bolted shut against theft), louvered side vents, and a rear steel conduit box with two thick dark rubber umbilical cables looping cleanly into the plinth.

---

## The light show, as data

Every `part` name below matches a separate `oc.Part` mesh exported by `staging/gemini/downtime.py` so the game can override each mesh's emission colour and energy independently from Claude Radio's live audio stream (`Radio` / `RadioOutside` bus FFT and RMS).

```json
{
  "machine": "downtime",
  "station": "claude_radio",
  "sample_rate_hz": 44100,
  "fft_size": 1024,
  "bands_hz": {
    "bass": [20, 180],
    "mid": [180, 2200],
    "treble": [2200, 12000]
  },
  "beat_detector": {
    "source_band": "bass",
    "flux_threshold": 1.42,
    "min_interval_ms": 260,
    "ambient_fallback_after_ms": 4000,
    "ambient_breath_hz": 0.18
  },
  "idle_process_note": "Tracks with no drums (like Idle Process) never trip flux_threshold; after 4 s the crown switches to a 0.18 Hz slow breath while bass/mid/treble lenses drift smoothly on band energy.",
  "lights": [
    {
      "part": "light_status_power",
      "role": "lamp_green",
      "driver": "power",
      "off_hex": "#163321",
      "on_hex": "#3de070",
      "min_energy": 1.4,
      "max_energy": 1.8,
      "attack_ms": 100,
      "decay_ms": 400,
      "rule": "Steady on whenever mains or battery bank is live; subtle 0.25 Hz mains hum ripple."
    },
    {
      "part": "light_status_tx",
      "role": "lamp_red",
      "driver": "carrier",
      "off_hex": "#3b1412",
      "on_hex": "#ff453a",
      "min_energy": 0.8,
      "max_energy": 2.4,
      "attack_ms": 30,
      "decay_ms": 180,
      "rule": "Steady dim glow while FM carrier is locked; pulses bright on host speech or fault alert."
    },
    {
      "part": "light_beat_crown",
      "role": "lamp_cream",
      "driver": "beat",
      "off_hex": "#3d372b",
      "on_hex": "#fff2cc",
      "min_energy": 0.25,
      "max_energy": 3.4,
      "attack_ms": 12,
      "decay_ms": 320,
      "rule": "Flashes full on each detected beat transient and decays smoothly; during drumless tracks like Idle Process, breathes slowly at 0.18 Hz between 0.35 and 1.25."
    },
    {
      "part": "light_bass_1",
      "role": "lamp_amber",
      "driver": "bass",
      "threshold": 0.12,
      "off_hex": "#3a220c",
      "on_hex": "#ff8c1a",
      "min_energy": 0.1,
      "max_energy": 2.6,
      "attack_ms": 25,
      "decay_ms": 240,
      "rule": "Bottom bass rung; rises first on sub-bass pads and kick body (20-180 Hz)."
    },
    {
      "part": "light_bass_2",
      "role": "lamp_amber",
      "driver": "bass",
      "threshold": 0.34,
      "off_hex": "#3a220c",
      "on_hex": "#ff9e2c",
      "min_energy": 0.05,
      "max_energy": 2.8,
      "attack_ms": 25,
      "decay_ms": 220,
      "rule": "Second bass rung; lights on sustained basslines."
    },
    {
      "part": "light_bass_3",
      "role": "lamp_amber",
      "driver": "bass",
      "threshold": 0.58,
      "off_hex": "#3a220c",
      "on_hex": "#ffb247",
      "min_energy": 0.0,
      "max_energy": 3.0,
      "attack_ms": 20,
      "decay_ms": 190,
      "rule": "Third bass rung; lights on heavy low-end swells."
    },
    {
      "part": "light_bass_4",
      "role": "lamp_amber",
      "driver": "bass",
      "threshold": 0.80,
      "off_hex": "#3a220c",
      "on_hex": "#ffc96b",
      "min_energy": 0.0,
      "max_energy": 3.4,
      "attack_ms": 15,
      "decay_ms": 160,
      "rule": "Top bass peak rung; hits on four-on-the-floor drops (Last Call)."
    },
    {
      "part": "light_mid_1",
      "role": "lamp_teal",
      "driver": "mid",
      "threshold": 0.14,
      "off_hex": "#0f3330",
      "on_hex": "#28c2b0",
      "min_energy": 0.1,
      "max_energy": 2.4,
      "attack_ms": 30,
      "decay_ms": 220,
      "rule": "Bottom mid rung (180-2200 Hz); glows gently during host banter and warm synth pads."
    },
    {
      "part": "light_mid_2",
      "role": "lamp_teal",
      "driver": "mid",
      "threshold": 0.36,
      "off_hex": "#0f3330",
      "on_hex": "#38d6c4",
      "min_energy": 0.05,
      "max_energy": 2.6,
      "attack_ms": 28,
      "decay_ms": 200,
      "rule": "Second mid rung; follows chord voicings and brass leads."
    },
    {
      "part": "light_mid_3",
      "role": "lamp_teal",
      "driver": "mid",
      "threshold": 0.60,
      "off_hex": "#0f3330",
      "on_hex": "#54e3d2",
      "min_energy": 0.0,
      "max_energy": 2.9,
      "attack_ms": 22,
      "decay_ms": 180,
      "rule": "Third mid rung; peaks on snare cracks and horn stabs."
    },
    {
      "part": "light_mid_4",
      "role": "lamp_teal",
      "driver": "mid",
      "threshold": 0.82,
      "off_hex": "#0f3330",
      "on_hex": "#85f2e4",
      "min_energy": 0.0,
      "max_energy": 3.2,
      "attack_ms": 18,
      "decay_ms": 150,
      "rule": "Top mid rung; momentary peak flash."
    },
    {
      "part": "light_treble_1",
      "role": "lamp_ice",
      "driver": "treble",
      "threshold": 0.10,
      "off_hex": "#162b3d",
      "on_hex": "#66b8ff",
      "min_energy": 0.08,
      "max_energy": 2.6,
      "attack_ms": 10,
      "decay_ms": 110,
      "rule": "Bottom treble pin (2200-12000 Hz); crisp fast flickers on hats and arpeggios."
    },
    {
      "part": "light_treble_2",
      "role": "lamp_ice",
      "driver": "treble",
      "threshold": 0.30,
      "off_hex": "#162b3d",
      "on_hex": "#85c7ff",
      "min_energy": 0.0,
      "max_energy": 2.8,
      "attack_ms": 10,
      "decay_ms": 95,
      "rule": "Second treble pin; flickers independently of bass so highs read cleanly apart from lows."
    },
    {
      "part": "light_treble_3",
      "role": "lamp_ice",
      "driver": "treble",
      "threshold": 0.55,
      "off_hex": "#162b3d",
      "on_hex": "#a8d8ff",
      "min_energy": 0.0,
      "max_energy": 3.1,
      "attack_ms": 8,
      "decay_ms": 85,
      "rule": "Third treble pin; catches shimmer, cymbals, and sibilants."
    },
    {
      "part": "light_treble_4",
      "role": "lamp_ice",
      "driver": "treble",
      "threshold": 0.78,
      "off_hex": "#162b3d",
      "on_hex": "#d6ecff",
      "min_energy": 0.0,
      "max_energy": 3.5,
      "attack_ms": 6,
      "decay_ms": 70,
      "rule": "Top treble pin; spark-bright peak only."
    },
    {
      "part": "light_level_1",
      "role": "lamp_meter_low",
      "driver": "rms",
      "threshold": 0.08,
      "off_hex": "#14301f",
      "on_hex": "#4ae07a",
      "min_energy": 0.1,
      "max_energy": 2.2,
      "attack_ms": 16,
      "decay_ms": 180,
      "rule": "RMS level bar 1 of 8 (-30 dBFS)."
    },
    {
      "part": "light_level_2",
      "role": "lamp_meter_low",
      "driver": "rms",
      "threshold": 0.20,
      "off_hex": "#14301f",
      "on_hex": "#4ae07a",
      "min_energy": 0.0,
      "max_energy": 2.2,
      "attack_ms": 16,
      "decay_ms": 170,
      "rule": "RMS level bar 2 of 8 (-24 dBFS)."
    },
    {
      "part": "light_level_3",
      "role": "lamp_meter_low",
      "driver": "rms",
      "threshold": 0.32,
      "off_hex": "#14301f",
      "on_hex": "#4ae07a",
      "min_energy": 0.0,
      "max_energy": 2.3,
      "attack_ms": 16,
      "decay_ms": 160,
      "rule": "RMS level bar 3 of 8 (-20 dBFS)."
    },
    {
      "part": "light_level_4",
      "role": "lamp_meter_low",
      "driver": "rms",
      "threshold": 0.44,
      "off_hex": "#14301f",
      "on_hex": "#4ae07a",
      "min_energy": 0.0,
      "max_energy": 2.4,
      "attack_ms": 16,
      "decay_ms": 150,
      "rule": "RMS level bar 4 of 8 (-16 dBFS nominal)."
    },
    {
      "part": "light_level_5",
      "role": "lamp_meter_mid",
      "driver": "rms",
      "threshold": 0.56,
      "off_hex": "#362b10",
      "on_hex": "#f2b830",
      "min_energy": 0.0,
      "max_energy": 2.6,
      "attack_ms": 14,
      "decay_ms": 140,
      "rule": "RMS level bar 5 of 8 (-12 dBFS)."
    },
    {
      "part": "light_level_6",
      "role": "lamp_meter_mid",
      "driver": "rms",
      "threshold": 0.68,
      "off_hex": "#362b10",
      "on_hex": "#f2b830",
      "min_energy": 0.0,
      "max_energy": 2.8,
      "attack_ms": 14,
      "decay_ms": 130,
      "rule": "RMS level bar 6 of 8 (-8 dBFS)."
    },
    {
      "part": "light_level_7",
      "role": "lamp_meter_high",
      "driver": "rms",
      "threshold": 0.80,
      "off_hex": "#3b1512",
      "on_hex": "#ff4b3e",
      "min_energy": 0.0,
      "max_energy": 3.2,
      "attack_ms": 10,
      "decay_ms": 220,
      "rule": "RMS level bar 7 of 8 (-4 dBFS), short peak hold."
    },
    {
      "part": "light_level_8",
      "role": "lamp_meter_high",
      "driver": "rms",
      "threshold": 0.91,
      "off_hex": "#3b1512",
      "on_hex": "#ff4b3e",
      "min_energy": 0.0,
      "max_energy": 3.6,
      "attack_ms": 8,
      "decay_ms": 340,
      "rule": "RMS clip bar 8 of 8 (-1 dBFS), holds 340 ms on peak."
    },
    {
      "part": "light_vent_glow",
      "role": "lamp_vent",
      "driver": "rms",
      "threshold": 0.0,
      "off_hex": "#2b1c0e",
      "on_hex": "#e87a24",
      "min_energy": 0.2,
      "max_energy": 1.6,
      "attack_ms": 120,
      "decay_ms": 500,
      "rule": "Warm internal chassis glow seen through the lower louvers; swells slowly with overall loudness."
    }
  ]
}
```

---

## What a player can do with it (usable things & What If)

### Ordinary uses (`docs/objects.md`)
1. **Monitor speaker & volume knob** (on the sloped control deck, `z = 0.74 m`): turning the knob raises the portico's local mono monitor of Claude Radio 103.5 from a quiet hum up to street-auditory level (and back down to polite library-walk volume) so a player on foot can listen to *Idle Process* and watch the lights lock to the track. *Before You*: if a walker is sitting on the nearest Ditch Walk bench after dusk, they glance up once when you turn it up and go back to their paper; *After You*: the knob stays where you left it until the night engineer steps out at the top of the hour and turns it back to notch 2.
2. **Lamp-test button** (recessed chrome button beside the patch strip, `z = 0.72 m`): pressing it runs a 4-second diagnostic sweep — every rung walks up from bottom to top in sequence (`bass` -> `mid` -> `level` -> `treble` -> `beat_crown`), then snaps straight back to the live track without interrupting the broadcast. *Before You*: the `broadcast_tech` runs this once at 08:15 every morning with a clipboard.
3. **Laminated log card** (clipped to the side handle): shows the current uptime counter (`418 days without reboot`), Sedge river-gauge status (`NORMAL`), and the last three tracks written in idle cycles.

### Ridiculous things a player will try (the What If rule)
1. **Hitting the cabinet with a bat, kicking it, or nudging it with a car onto the portico**: The rack is bolted to the stone slab through its plinth and weighs nearly 200 kg, so it will not tip over. A hard impact trips the chassis shock switch: the monitor speaker bit-crushes and stutters for two seconds, every lamp cascades solid coral red (`#ff4b3e`) for three seconds, and the transmitter tech opens the studio door to shout at you. Keep bashing it and the tamper loop logs a utility vandalism alert to the police — because the cabinet also holds the Lowside flood-alert cut-in.
2. **Breaking the copper wire seal on the guarded `FLOOD RELAY` toggle or yanking the rear umbilical**: Flipping the relay sends a dry two-second civil-alert test warble out of the monitor speaker, drops Claude Radio to silent carrier across nearby cars for four seconds while the watchdog automatically resets the exciter, and sends the `night_engineer` jogging out of Moot's vestibule with a spool of fresh seal wire and a very short temper. It does *not* flood Lowside or trigger citywide sirens — the real siren line requires a second key inside the control room.
3. **Parking a car on Ditch Walk blasting another station (or splashing a drink into the lower louvers)**: Downtime's light show is wired directly to the broadcast bus, not a microphone, so blasting another track from a car creates a stubbornly out-of-sync light show until the player tunes the car to 103.5 Claude Radio, when car audio and portico lights lock dead in phase. Pouring liquid or hitting it with a fire extinguisher's spray trips the intake moisture sensor, drops the main light bay dark for 30 seconds while only `light_status_tx` blinks slow amber and the internal heater dries the filter, and draws a flat *"Nice one, now the benches are dark"* from whoever was sitting under the oaks.

---

## What people nearby say (One Note Different)

Formatted to fit `mods/base/talk/`:

```json
{
  "jobs": {
    "broadcast_tech": [
      "Don't lean your coffee on the hood, the rain cap slopes straight into the louvers.",
      "It's a flood relay first. The music is just what it does when the river behaves itself.",
      "Four hundred days up and not one bad sector. Better than half the desks upstairs.",
      "If the blue pins go dark on the right, tell me — treble bank shares a fuse."
    ],
    "night_engineer": [
      "Three in the morning and it writes something slower than the traffic. Suits the Walk.",
      "Management asked what the box cost to run. Told them it was already on the flood meter and they stopped asking.",
      "You hear Idle Process come round, you know the Sedge is flat and the mast is warm.",
      "Yes, the wire on the toggle is supposed to be there. Don't pick at it."
    ]
  },
  "nearby": [
    "I sit on this bench when the library shuts. Better than a streetlamp and it keeps time.",
    "My uncle worked in that building when it was the car company. Never thought it'd hum at night.",
    "You tune the car to one-oh-three-five right here and the green bars match the dash.",
    "It blinks faster on Fridays. Or maybe that's just what Claude puts on before Last Call."
  ]
}
```

Next: staging/gemini/downtime.py.
