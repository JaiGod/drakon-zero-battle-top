# DRAKON ZERO — 50 Battle Tops

50 original sci-fi combat spinning tops, modeled in Blender 5.3 by **JaKing Studios** (Jaineil Rana).

**Spin them in your browser:** https://jaigod.github.io/drakon-zero-battle-top/

![Drakon Zero hero render](docs/hero.jpg)

![All 50 tops](renders/contact_sheet.jpg)

## What is in here

| Path | Contents |
| --- | --- |
| `blender/DrakonZero_ChampionEdition.blend` | All 50 tops in one file, one collection each, laid out on a grid, with studio lights and cameras |
| `blender/generate_battle_tops.py` | The generator script that builds every top (also stored inside the .blend as the `dz_gen` text block) |
| `docs/` | The website: gallery plus a three.js 3D viewer (GitHub Pages) |
| `docs/models/*.glb` | One Draco-compressed GLB per top (Unreal Engine 5, Unity and three.js can import these) |
| `renders/` | Cycles renders of every top, plus hero, top-down, detail, bottom and exploded shots of #01 |

## Each top

- Separate modular parts: titanium armor ring, armor plates, chrome attack edges, sapphire reactor dome, planetary gear set, energy crystals, emblem, ratchet with magnetic combat ring, shock absorbers, bit with gear and tip
- "JAKING STUDIOS" and the top's name raised on the armor plates
- Four types (attack, defense, stamina, balance) with different blade profiles, 2 to 8 blades, 10 metals, 9 energy colors, 5 emblems, 4 bit tips
- Animation in the .blend (240 frames at 30 fps): high-speed spin, counter-rotating reactor core, precession wobble, pulsing energy lines, spin trails, ground shockwaves, spark particles, and a combat-mode transformation (plates rise and attack edges extend from frame 96)

## Music

Music: The Nymph's Quest by Shane Ivers - https://www.silvermansound.com, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). In the viewer, the Music button plays it and the top's glow, spin, sparks and shockwaves react to the beat.

## Honest notes

- Materials are procedural Principled BSDF shaders. There are no baked 4K texture maps yet, so the GLB files carry base PBR values only.
- Meshes are quad-based with bevel and weighted-normal modifiers, not subdivision-surface sculpts.
- These are original designs. This project is not affiliated with any toy brand.

## All 50

| # | Name | Type | Blades | Metal | Energy | Emblem | Bit | Tris |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Drakon Zero | attack | 4 | Titanium | Blue | dragon | point | 32,352 |
| 02 | Nova Bastion | defense | 6 | Copper | Orange | bolt | gear | 37,080 |
| 03 | Quasar Lancer | stamina | 3 | Crimson | White | crown | ball | 30,156 |
| 04 | Pulsar Prime | balance | 4 | Violet | Purple | star | flat | 32,636 |
| 05 | Helix Reaver | attack | 3 | Gold | Yellow | vortex | flat | 28,294 |
| 06 | Zenith Surge | defense | 8 | Pearl | Green | dragon | point | 40,920 |
| 07 | Tempest Cyclone | stamina | 2 | Emerald | Pink | bolt | gear | 26,680 |
| 08 | Obsidian Fang | balance | 6 | Gunmetal | Red | crown | ball | 36,608 |
| 09 | Solar Halo | attack | 5 | BlackChrome | Cyan | star | ball | 35,834 |
| 10 | Lunar Warden | defense | 7 | Cobalt | Red | vortex | flat | 37,530 |
| 11 | Photon Zero | stamina | 4 | Titanium | Cyan | dragon | point | 33,056 |
| 12 | Ion Bastion | balance | 4 | Copper | Blue | bolt | gear | 34,256 |
| 13 | Plasma Lancer | attack | 3 | Crimson | Orange | crown | gear | 28,322 |
| 14 | Cryo Prime | defense | 5 | Violet | White | star | ball | 34,970 |
| 15 | Magma Reaver | stamina | 5 | Gold | Purple | vortex | flat | 34,810 |
| 16 | Volt Surge | balance | 8 | Pearl | Yellow | dragon | point | 40,168 |
| 17 | Titan Cyclone | attack | 6 | Emerald | Green | bolt | point | 36,200 |
| 18 | Specter Fang | defense | 6 | Gunmetal | Pink | crown | gear | 37,344 |
| 19 | Raptor Halo | stamina | 3 | BlackChrome | Green | star | ball | 28,662 |
| 20 | Vortex Warden | balance | 6 | Cobalt | Pink | vortex | flat | 36,564 |
| 21 | Aether Zero | attack | 4 | Titanium | Red | dragon | flat | 33,236 |
| 22 | Onyx Bastion | defense | 8 | Copper | Cyan | bolt | point | 39,280 |
| 23 | Comet Lancer | stamina | 6 | Crimson | Blue | crown | gear | 36,984 |
| 24 | Nebula Prime | balance | 4 | Violet | Orange | star | ball | 33,556 |
| 25 | Eclipse Reaver | attack | 5 | Gold | White | vortex | ball | 34,502 |
| 26 | Drakon Lancer | defense | 7 | Pearl | Purple | dragon | flat | 39,018 |
| 27 | Nova Prime | stamina | 2 | Emerald | Yellow | bolt | point | 26,920 |
| 28 | Quasar Reaver | balance | 6 | Gunmetal | Purple | crown | gear | 36,882 |
| 29 | Pulsar Surge | attack | 4 | BlackChrome | Yellow | star | gear | 34,144 |
| 30 | Helix Cyclone | defense | 6 | Cobalt | Green | vortex | ball | 37,152 |
| 31 | Zenith Fang | stamina | 3 | Titanium | Pink | dragon | flat | 27,054 |
| 32 | Tempest Halo | balance | 4 | Copper | Red | bolt | point | 32,436 |
| 33 | Obsidian Warden | attack | 3 | Crimson | Cyan | crown | point | 30,162 |
| 34 | Solar Zero | defense | 8 | Violet | Blue | star | gear | 40,216 |
| 35 | Lunar Bastion | stamina | 2 | Gold | Orange | vortex | ball | 27,200 |
| 36 | Photon Lancer | balance | 6 | Pearl | White | dragon | flat | 37,044 |
| 37 | Ion Prime | attack | 5 | Emerald | Orange | bolt | flat | 33,926 |
| 38 | Plasma Reaver | defense | 7 | Gunmetal | White | crown | point | 38,322 |
| 39 | Cryo Surge | stamina | 4 | BlackChrome | Purple | star | gear | 34,568 |
| 40 | Magma Cyclone | balance | 4 | Cobalt | Yellow | vortex | ball | 33,108 |
| 41 | Volt Fang | attack | 3 | Titanium | Green | dragon | ball | 28,114 |
| 42 | Titan Halo | defense | 5 | Copper | Pink | bolt | flat | 34,182 |
| 43 | Specter Warden | stamina | 5 | Crimson | Red | crown | point | 34,494 |
| 44 | Raptor Zero | balance | 8 | Violet | Cyan | star | gear | 41,040 |
| 45 | Vortex Bastion | attack | 6 | Gold | Blue | vortex | gear | 37,820 |
| 46 | Aether Lancer | defense | 6 | Pearl | Cyan | dragon | ball | 35,604 |
| 47 | Onyx Prime | stamina | 3 | Emerald | Blue | bolt | flat | 28,418 |
| 48 | Comet Reaver | balance | 6 | Gunmetal | Orange | crown | point | 37,268 |
| 49 | Nebula Surge | attack | 4 | BlackChrome | White | star | point | 33,092 |
| 50 | Eclipse Cyclone | defense | 8 | Cobalt | Purple | vortex | gear | 40,620 |
