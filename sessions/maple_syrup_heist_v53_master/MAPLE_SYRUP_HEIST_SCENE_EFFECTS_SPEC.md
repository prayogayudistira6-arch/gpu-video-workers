# Maple Syrup Heist — Spesifikasi Lengkap 15 Scene × 16 Efek Lookdev + OmniVoice + Whisper + HyperFrames + Remotion

> Proyek: **`maple_syrup_heist`** (*"Why This Vault Was Full of Water"*, Quebec Great Canadian Maple Syrup Heist 2011–2012)  
> Target Master: **`1080×1920` (9:16 Rotated Sensor)** · **`30 fps`** · **`59.26 s` (`1778` frame)** · **BT.709 / `yuv420p` / AAC 48 kHz 320 kbps / `-14 LUFS`**  
> Stack Terpadu: **Three.js `0.187.0` + Master Kit v2 (Lookdev `01–16`)** + **OmniVoice `k2-fsa/OmniVoice`** + **`faster-whisper` (word timestamps) + ARKit 52** + **HyperFrames (HTML/GSAP HUD)** + **Remotion v4 (`@remotion/three`)** + **Kaggle GPU `T4x2`** + **Google Colab CLI `T4`**

---

## A. Cast DNA (5 Karakter Anti-Clone — Zero Duplicate Silhouette)

| Character ID | Archetype | Primary / Secondary Shape | Height (m) | Gait / Tempo | Stepping | Palette PBR-Safe (60/30/10) | Props Khas |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| `char_broker` | `energetic_comedy` (black-market mastermind) | `circle` / `triangle` | `1.66` | `sneak` (`1.18×`) | `on_2s` | `#2C3D55` / `#28282E` / `#CC882E` | Pipe wrench, syrup jug, siphon nozzle |
| `char_insider` | `energetic_comedy` (nervous accomplice) | `circle` / `square` | `1.62` | `slouch` (`0.90×`) | `on_2s` | `#C87028` / `#384658` / `#D4B430` | Brass keys, clipboard |
| `char_auditor` | `stoic_cool` (sharp inspector) | `triangle` / `square` | `1.82` | `strut` (`1.12×`) | `on_1s` | `#2E3A4D` / `#28282E` / `#B83B35` | Square glasses, clipboard, flashlight |
| `char_boss` | `stoic_cool` (complacent manager) | `square` / `circle` | `1.72` | `shuffle` (`0.84×`) | `on_1s` | `#7E3B2F` / `#3A3835` / `#C8B89C` | Rubber stamp, clipboard, mustache |
| `char_officer` | `stoic_cool` (raiding constable) | `square` / `triangle` | `1.90` | `march` (`1.04×`) | `on_1s` | `#283448` / `#28282E` / `#B88632` | Peaked cap, flashlight, crowbar, mustache |

---

## B. Katalog 16 Efek Lookdev (`world-color-director` + `lookdev_helpers.mjs` + Three.js r187)

| ID | Nama Efek | Implementasi Three.js (`three@0.187.0`) | Parameter Kunci |
| :---: | :--- | :--- | :--- |
| `01` | **Procedural Noise** | `createProceduralNoiseTexture({ size: 256, octaves: 4, repeat })` | `seed` per material, fBM 4-oktaf di batu, bata, kayu, aspal |
| `02` | **Bump Mapping** | `MeshStandardMaterial.bumpMap` + `bumpScale` | Bata `0.065`, batu/beton `0.048`, kayu `0.040`, aspal `0.032` |
| `03` | **Roughness Map** | `MeshStandardMaterial.roughnessMap` (`NoColorSpace`) | Basah genangan `0.05–0.12`, beton kering `0.78–0.92`, baja `0.24–0.42` |
| `04` | **Ambient Occlusion** | `aoMap` + celah nat + `createContactShadowDecal` di dasar prop | `aoMapIntensity: 0.75..1.0`, opacity decal `0.50..0.68` |
| `05` | **Directional Shadow** | `DirectionalLight.castShadow = true`, `THREE.PCFShadowMap` `2048×2048` | `shadow.bias: -0.0005`, `normalBias: 0.02`, frustum ketat per zona |
| `06` | **Subsurface Scattering** | `applySubsurfaceTint` (`MeshPhysicalMaterial.sheen` + emissive backlight) | Daun maple `#D46A22` (`sheen: 0.72`), telinga/pipi `#C95B48` (`0.38`) |
| `07` | **Planar Reflection** | `Reflector` (`three/addons/objects/Reflector.js`) pada genangan air | Half-res `540×960`, tint `#7F8DA6`, overlay roughness basah/kering |
| `08` | **Fresnel Rim** | `createFresnelRimMaterial` (`AdditiveBlending`, power `2.6..3.4`) | Kulit, jaket, Vespa merah, barel baja, truk, mobil polisi |
| `09` | **Distance Fog** | `THREE.FogExp2(fog_color, density)` color-matched per `color_script_id` | Exterior `0.022–0.028`, interior `0.014–0.018` |
| `10` | **Emissive Bloom** | `EffectComposer` (WebGL path) / `UnrealBloomPass` threshold `0.94..1.05` | Lampu gantung, lampu jalan, headlamp Vespa, lightbar polisi, layar `S05`/`S12` |
| `11` | **ACES / AgX Tone Mapping** | `AgXToneMapping` (day/sunset) / `ACESFilmicToneMapping` (night/neon) | `exposure: 1.02..1.14`, `SRGBColorSpace` output |
| `12` | **Edge Wear / Curvature Mask** | `createEdgeWearMaskTexture` pada `roughnessMap`/`bumpMap` sudut prop | Rak baja, barel, forklift, pintu gudang, truk |
| `13` | **Vertical World Gradient** | `applyVerticalWorldGradient` (injeksi `onBeforeCompile`) | Debu gelap bawah `0.0–2.2 m` (`strength: 0.22..0.32`) |
| `14` | **Contact Shadow / Blob Decal** | `createContactShadowDecal` di bawah setiap ban, kaki karakter, barel, skala | Radius ban `0.42–0.58 m`, barel `0.46 m`, Vespa `0.92 m`, forklift `1.25 m` |
| `15` | **Anisotropic Sheen** | `applyHairOrFabricSheen` (`MeshPhysicalMaterial.sheen`) | Jaket, topi, rambut, jok kulit Vespa (`sheen: 0.60..0.78`) |
| `16` | **Volumetric Light / God Rays** | `createGodRayCone` (`AdditiveBlending`, fade vertikal + fresnel tepi) | Skylight gudang malam (`S01`/`S06`), jendela siang (`S02`/`S08`), pintu raid (`S13`) |

---

## C. Rincian Frame-Accurate 15 Scene (`S01`–`S15`, `0.00s–59.26s`)

### `S01` — `s01_night_vault_open` (`0.00s – 4.13s`, Frames `0–124`)
- **Narasi (OmniVoice):** *"He broke into a locked vault every night and left every barrel right where he found it."*
- **OmniVoice Config:** `instruct="male, mid pitch, crisp engaging american documentary narrator, slightly mysterious pace"`, `speed=1.08`, `num_step=32`, `guidance_scale=2.0`.
- **Whisper / Lip-Sync:** Narator off-screen (`speechAmp` ke `char_broker` = `0.0`, alis konsentrasi via morph `browDownLeft/Right=0.65`).
- **Zona & Cast:** `warehouse_night` (`X=0`), `char_broker` memegang wrench + senter di dekat barel pahlawan & forklift.
- **Kamera (Rotated Sensor 9:16):** `push_in` / `CatmullRomCurve3`, `35mm -> 42mm` (`vFOV 54.4° -> 46.5°`), `pos: (-2.95, 3.25, 8.95) -> (-0.85, 2.15, 5.45)`, `target: (0.25, 1.32, 0.95)`, handheld amp `0.012`.
- **Color Script / Lighting:** `moonlit_chase` (`key 4200K #8BA7C9`, `rim 2800K #E3A762`, ratio `6:1`, `ACESFilmicToneMapping`, exp `1.08`).
- **Matriks Efek `01–16`:**
  - `01–03` Noise/Bump/Roughness: Lantai beton ubin basah (`bumpScale: 0.036`, genangan `rough: 0.08` vs kering `0.80`), dinding bata gelap (`bumpScale: 0.062`).
  - `04 & 14` AO + Contact Decal: Decal `0.46m` bawah barel lantai, `1.25m` bawah ban forklift, `0.42m` bawah sepatu Broker.
  - `05` Shadow: `PCFShadowMap 2048` dari skylight & rim belakang.
  - `06` SSS: Telinga/pipi Broker (`#C95B48`, `0.34`).
  - `07` Planar Reflection: Strip lantai basah `Reflector` (`opacity 0.38`) memantulkan rak biru & lampu gantung.
  - `08` Fresnel Rim: Tepi jaket Broker, barel baja, forklift (`#E3A762`, power `3.0`).
  - `09` Fog: `FogExp2(#2E3543, 0.024)`.
  - `10` Bloom: 3 lampu gantung tungsten + senter + spark wrench (`t=0.85s, 2.15s`).
  - `11` ACES Filmic `1.08`.
  - `12` Edge Wear: Rak baja & pinggiran barel.
  - `13` Vertical Gradient: Dinding bata bawah gelap (`strength 0.30`).
  - `15` Sheen: Jaket & kupluk Broker (`0.68`).
  - `16` God Rays: `createGodRayCone` skylight biru perak `#B8D4FF` (`opacity 0.19`).
- **HyperFrames Overlay:** Badge pembuka minimal `QUEBEC · 2011` (`0.2s–2.6s`, top-safe) + flash spark glow sinkron `0.85s`/`2.15s`.
- **Remotion & SFX:** Whisper caption pill kuning-emas + `wrench_clank.wav` (`0.85s -12 dB`, `2.15s -12.5 dB`).

### `S02` — `s02_aisle_drone` (`4.13s – 6.94s`, Frames `124–208`)
- **Narasi:** *"Not one drum went missing from those towering steel stacks."*
- **Zona & Cast:** `warehouse_day` (`X=60`), `char_auditor` berjalan (`strut`) menyusuri lorong rak 3 tingkat.
- **Kamera:** `drone_sweep` curved `CatmullRomCurve3`, `28mm -> 34mm` (`vFOV 65.5° -> 55.8°`), bank `3.0°`.
- **Color Script:** `pastel_comedy_day` (`5400K`, `AgXToneMapping`, exp `1.04`).
- **Efek `01–16`:** `01–03` Bata terakota (`bump 0.068`) & lantai beton (`rough 0.72`); `04/14` AO rak & sepatu Auditor; `05` bayangan panjang rak melintang lorong; `06` SSS halus pada pipi Auditor; `07` nonaktif (lantai kering); `08` rim hangat di barel baja; `09` `FogExp2(#B8CBD6, 0.014)`; `10` lampu gantung + pantulan jendela; `11` AgX `1.04`; `12` edge wear pada balok oranye rak; `13` gradien debu dinding; `15` sheen jas Auditor; `16` God Ray miring kuning `#FFF0C4` dari jendela pabrik kanan (`opacity 0.16`).
- **HyperFrames / Remotion / SFX:** Counter subtle `3,000+ DRUMS` (`4.4s–6.5s`), BGM underscore naik halus.

### `S03` — `s03_puzzle_syrup` (`6.94s – 12.17s`, Frames `208–365`)
- **Narasi:** *"But why? Inside that warehouse sits a giant reserve of pure maple syrup that's worth millions."*
- **Zona & Cast:** `cutaway_barrel` (`X=180`), `char_broker` memegang jeriken sirup amber di sebelah **drum cutaway 180°** + lengkung bata + pohon maple di luar.
- **Kamera:** `arc_orbit`, `32mm -> 36mm` (`vFOV 58.7° -> 53.1°`), sudut `-16° -> +12°`.
- **Color Script:** `golden_hour_nostalgia` (`3400K`, `AgXToneMapping`, exp `1.08`).
- **Efek `01–16`:** `01–03` Papan oak panggung + bata lengkung (`bump 0.065`) + cairan sirup licin (`rough 0.14`); `04/14` AO drum cutaway `1.45m` & pump rig `0.78m`; `05` shadow kolom lengkung; `06` **SSS kuat** daun maple di luar lengkung (`#D46A22`, `0.72`); `07` nonaktif (panggung kayu); `08` Fresnel rim emas pada dinding potongan baja cutaway; `09` `FogExp2(#C2A187, 0.018)`; `10` kilau cairan emas & valve; `11` AgX `1.08`; `12` bevel potongan baja; `13` gradien kolom bata; `15` sheen pakaian Broker; `16` God Ray hangat dari lengkungan luar.
- **HyperFrames / Remotion / SFX:** Callout panah tipis `66° BRIX · $18M CAD` (`8.2s–11.8s`).

### `S04` — `s04_heavy_gate` (`12.17s – 16.06s`, Frames `365–482`) — **SHOWCASE 11+5 EFEK**
- **Narasi:** *"Each heavy drum's packed so tight, sneaking stacks past the gate seems impossible."*
- **Zona & Cast:** `truck_yard` (`X=240`), `char_insider` gugup di dekat barel, **truk box pengiriman**, **Vespa merah klasik** di tepi **genangan hujan besar**, dan **pohon maple musim gugur backlit**.
- **Kamera:** `transition_zoom_push`, `30mm -> 38mm -> 33mm`, bergerak `(5.4, 3.1, 10.2) -> (1.8, 2.2, 5.2)`.
- **Color Script:** `golden_hour_nostalgia` (`sunset_back` matahari sore dari belakang kanan `+X, -Z`, `AgXToneMapping`, exp `1.06`).
- **Efek `01–16`:**
  - `01–03` Aspal berlubang + patch **genangan basah (`rough 0.05`) vs kering (`0.84`)** + fasad bata (`bump 0.068`).
  - `04 & 14` Contact AO hitam-biru gelap di bawah **ban Vespa, standar kaki Vespa, ban truk, 3 barel, dan sepatu Insider**.
  - `05` Directional Shadow sore panjang dari belakang-kanan (`PCFShadowMap 2048`).
  - `06` **SSS backlit** penuh di daun maple merah-oranye-emas (`#F08A28`, `0.78`).
  - `07` **`Reflector` planar puddle** memantulkan **Vespa merah + headlamp + jaket kuning Insider + truk + bata** terbalik!
  - `08` Fresnel rim emas hangat menyala di bodi lengkung Vespa, truk, & barel.
  - `09` `FogExp2(#C2A187, 0.022)`.
  - `10` Bloom selektif pada **headlamp Vespa**, **lampu depan truk**, dan **2 lampu jalan**.
  - `11` AgX filmic `1.06`.
  - `12–13` Edge wear pada bodi truk & gradien debu dinding bata.
  - `15` Sheen jok kulit Vespa & rompi Insider.
  - `16` God Ray tipis menembus cabang pohon maple.
- **HyperFrames / Remotion / SFX:** Label tipis `284 KG / DRUM` (`13.2s–15.6s`).

### `S05` — `s05_scale_check_long` (`16.06s – 23.04s`, Frames `482–691`, **Long Take #1 + Lip-Sync**)
- **Narasi:** *"So every morning, the boss checks the aisles, weighs one barrel, and grins. 'Heavy as gold,' he laughs, stamping his sheet without cracking a single lid."*
- **Lip-Sync ARKit 52:** **AKTIF pada `char_boss`** tepat di kutipan **`"Heavy as gold,"`** (`jawOpen`, `mouthSmile`, `browInnerUp`, `cheekSquint`).
- **Zona & Cast:** `scale_office` (`X=120`), `char_boss` menimbang drum di pallet scale sambil mencap dokumen di bawah **monitor BAY 04 (`284.6 KG`)**.
- **Kamera:** `travel_path` 4 keyframe + FOV kick `-2.6°` saat *"Heavy as gold"*.
- **Color Script:** `warm_workshop_cozy` (`3200K`, `AgXToneMapping`).
- **Efek `01–16`:** `01–03` Lantai keramik berurat (`rough 0.28`), dinding plaster 2-nada (`bump 0.032`); `04/14` AO skala `1.08m` & barel; `05` bayangan Boss & skala; `06` SSS pipi Boss; `07` nonaktif; `08` rim hangat topi & bahu; `09` fog `0.014`; `10` **lampu gantung atas + layar monitor emissive**; `11` AgX `1.10`; `12–13` edge wear stanchion skala & gradien dinding; `15` sheen baju Boss; `16` cone cahaya lembut di atas meja skala.
- **HyperFrames Overlay:** **`hud_scale.html`** live animado (`284.4 -> 284.8 KG`, pulse badge `SEAL OK` -> stempel `VERIFIED` sinkron pada `T_Q1_S + 0.45s`).
- **SFX:** `scale_beep.wav` (`-12.0 dB` saat stempel).

### `S06` — `s06_night_skylight` (`23.04s – 26.21s`, Frames `691–786`)
- **Narasi:** *"And every night, the thief slips back beneath the skylight with a wrench."*
- **Zona & Cast:** `warehouse_night` (`X=0`), `char_broker` mengendap (`sneak`) di bawah sinar bulan skylight.
- **Kamera:** `snap_zoom` cepat (`snap_at=0.24`, `fov 54° -> 43°`).
- **Color Script:** `moonlit_chase` (`4200K`, `ACESFilmicToneMapping`).
- **Efek `01–16`:** Semua aktif serupa `S01` dengan **God Ray skylight `16` lebih dramatis (`0.26`)** + pantulan `07` strip lantai basah + bloom senter/headlamp `10`.

### `S07` — `s07_side_bay_pump` (`26.21s – 30.10s`, Frames `786–903`)
- **Narasi:** *"He rolls barrels into a dark side bay, drains the syrup, and swaps it fast."*
- **Zona & Cast:** `warehouse_night` side bay (`X=-6.8`), `char_broker` memegang nozzle selang dekat **siphon pump rig** + genangan sirup emas + uap.
- **Kamera:** `track_character` + zoom beat `-4.0°` pada `T07+1.6s`.
- **Color Script:** `moonlit_chase` + practical orange lamp pool (`2700K`).
- **Efek `01–16`:** `01–03` Baja pump rig (`rough 0.28`), lantai basah gelap (`rough 0.08`); `04/14` AO pump rig `0.78m` & 3 barel; `05` bayangan Broker ke dinding bata; `06` SSS halus pipi; `07` pantulan lantai basah amber; `08` Fresnel rim oranye-emas kuat; `09` fog `0.025`; `10` bloom lampu gantung & percikan api pump; `11` ACES `1.08`; `12` edge wear rangka pump; `13` gradien dinding; `15` sheen jaket; `16` uap & rim beam atas pump.
- **SFX:** `pump_motor.wav` (`T07+0.55s`, `-12.5 dB`).

### `S08` — `s08_morning_climb` (`30.10s – 33.58s`, Frames `903–1007`)
- **Narasi:** *"Then, one morning, a sharp inspector climbs up the tall rack to count."*
- **Zona & Cast:** `warehouse_day` (`X=60`), `char_auditor` memanjat tangga kuning ke rak tingkat 3.
- **Kamera:** `drone_sweep` naik vertikal 3/4 profil (`y 1.35 -> 3.35`, `head unclipped`).
- **Color Script:** `pastel_comedy_day` (`5400K`, `AgXToneMapping`).
- **Efek `01–16`:** `01–03` Bata (`bump 0.068`), tangga logam (`rough 0.34`); `04/14` AO kaki tangga & rak; `05` shadow jendela & tangga; `06` SSS pipi Auditor; `08` rim siluet tangga & barel; `09` fog `0.013`; `10` pantulan jendela; `11` AgX `1.05`; `12–13` edge wear anak tangga; `15` sheen jas Auditor; `16` God Ray jendela pabrik kanan (`0.22`).

### `S09` — `s09_wobble_knock_long` (`33.58s – 40.08s`, Frames `1007–1202`, **Long Take #2 + Lip-Sync**)
- **Narasi:** *"A top drum wobbles hard under his boot, nearly knocking him off. 'Wait, it's hollow,' he gasps, knocking steel that rings like an empty can."*
- **Lip-Sync ARKit 52:** **AKTIF pada `char_auditor`** saat kutipan **`"Wait, it's hollow,"`** (`jawOpen`, `eyeWideLeft/Right`, `browInnerUp`, `mouthFunnel`).
- **Zona & Cast:** `warehouse_day` atas rak (`y=3.31`), barel bergoyang `±16°` dengan partikel debu & spark ketukan.
- **Kamera:** `travel_path` 4 keyframe + 2 FOV kicks + impact shake saat drum goyang & diketuk.
- **Color Script:** `overcast_mystery` (`6800K` sejuk menegangkan, `AgXToneMapping`).
- **Efek `01–16`:** `01–03` Logam barel (`rough 0.32`) & bata belakang (`bump 0.068`); `04/14` AO drum di papan kayu; `05` shadow tajam rak tinggi; `06` SSS halus; `08` rim dingin cyan-amber; `09` fog `0.022`; `10` electric arc & spark ketukan; `11` AgX `1.05`; `12–13` edge wear bibir drum; `15` sheen jas; `16` haze cahaya atas.
- **SFX:** `barrel_thud.wav` (`T09+0.95s`, `-11.5 dB`), `hollow_knock.wav` (`T_Q2_S+0.55s`, `-11.0 dB`).

### `S10` — `s10_insider_keys` (`40.08s – 44.13s`, Frames `1202–1324`)
- **Narasi:** *"You see, the thief didn't take the barrels, because a warehouse insider slipped him the keys."*
- **Zona & Cast:** `scale_office` pintu baja belakang gelap (`X=115.1`), `char_insider` menyelipkan kunci kuningan ke `char_broker` sebagai ganti uang tunai.
- **Kamera:** `whip_pan` (`whip_at=0.26`, `fov_punch=5.0°`, bank `3.8°`).
- **Color Script:** `moonlit_chase` (`4200K` + sconce hangat pintu `2900K`, `ACESFilmicToneMapping`).
- **Efek `01–16`:** `01–03` Dinding dua-nada & pintu baja (`bump 0.042`, `rough 0.38`); `04/14` AO sepatu dua karakter; `05` shadow panjang pintu; `06` SSS kulit tangan; `08` Fresnel rim oranye-emas kuat; `09` fog `0.020`; `10` **lampu sconce pintu + kilau spark kunci**; `11` ACES `1.08`; `12–13` edge wear kusen pintu; `15` sheen jaket & rompi.
- **SFX:** `keys_jingle.wav` (`T10+1.05s`, `-12.5 dB`).

### `S11` — `s11_cutaway_siphon_long` (`44.13s – 48.55s`, Frames `1324–1456`, **Long Take #3**)
- **Narasi:** *"For months, he siphoned pure syrup into trucks and pumped plain water right back inside."*
- **Zona & Cast:** `cutaway_barrel` (`X=180`), **partikel cairan ganda teranimasi**: aliran biru air masuk kiri -> dalam drum, aliran amber sirup keluar kanan -> pompa -> drum tanker.
- **Kamera:** `travel_path` orbit mulus 4 keyframe + FOV kick `T11+2.0s`.
- **Color Script:** `golden_hour_nostalgia` (`3400K`, `AgXToneMapping`).
- **Efek `01–16`:** Sama seperti `S03` ditambah **`10` bloom pada tetes air biru bercahaya** + **`06` SSS daun maple latar** + **`08` rim ganda biru-emas di pipa dan barel potongan**.
- **HyperFrames Overlay:** Diagram alir minimalis panah `WATER IN -> / <- SYRUP OUT` (`44.6s–48.2s`).

### `S12` — `s12_audit_alarm_screen` (`48.55s – 52.98s`, Frames `1456–1589`)
- **Narasi:** *"That fooled every scale until his crew got greedy and couldn't bother filling the top row."*
- **Zona & Cast:** `scale_office` (`X=120`), `char_officer` (marah) & `char_auditor` (kaget) berdiri di depan **monitor lab Brix TAMPER ALERT (`98% WATER`)**.
- **Kamera:** `snap_zoom` (`fov 54° -> 44°`).
- **Color Script:** `overcast_mystery` + alarm crimson practical glow.
- **Efek `01–16`:** `01–03` Lantai keramik & dinding bata belakang (`bump 0.062`); `04/14` AO sepatu & skala; `05` shadow dingin; `08` rim merah-biru di bahu Officer & Auditor; `09` fog `0.016`; `10` **lampu gantung + busur listrik + border merah ALERT monitor bloom**; `11` AgX `1.06`; `12–13` gradien dinding; `15` sheen seragam.
- **HyperFrames Overlay:** **`hud_tamper.html`** (`98% WATER`, scan laser bergerak, tombol `RAID AT DAWN` berdenyut merah).

### `S13` — `s13_police_raid_burst` (`52.98s – 55.20s`, Frames `1589–1656`, **HARD CUT**)
- **Narasi:** *"So police raided the warehouse at dawn,"*
- **Zona & Cast:** `warehouse_day` pintu ganda belakang (`X=60, Z=-10.85`), pintu terlempar terbuka, `char_officer` + `char_auditor` berlari masuk (`march`/`strut` sprint).
- **Kamera:** `snap_zoom` `hard_cut=true` + impact shake `0.11`.
- **Color Script:** `pastel_comedy_day` (sorot fajar luar kontras tajam).
- **Efek `01–16`:** `01–03` Bata merah (`bump 0.068`); `04/14` AO lari & debu ledakan; `05` bayangan panjang meluncur dari pintu terbuka; `06` SSS daun maple terlihat di luar pintu; `08` rim emas kuat di tubuh Officer & Auditor; `09` fog `0.018`; `10` bloom spark engsel pintu; `11` AgX `1.08`; `16` **God Ray fajar sangat kuat (`0.32`) menyembur dari celah pintu**.
- **HyperFrames Overlay:** **`fx_raid.html`** (radial anime speedlines hitam-putih + flash burst 2 frame).
- **SFX:** `door_burst.wav` (`T13+0.22s`, `-10.5 dB`).

### `S14` — `s14_water_barrel_spill` (`55.20s – 57.10s`, Frames `1656–1713`)
- **Narasi:** *"tipping over barrels of plain tap water"*
- **Zona & Cast:** `truck_yard` (`X=240`), `char_officer` menyeringai menggulingkan barel, memancurkan **air keran biru jernih** ke atas **genangan hujan di depan Vespa merah**.
- **Kamera:** `pull_reveal`, `fov 44° -> 52°`, impact shake saat air menghantam lantai.
- **Color Script:** `golden_hour_nostalgia` (`golden_back` matahari sore dari kiri-belakang `-X, -Z`).
- **Efek `01–16`:** Sama seperti `S04` + **pantulan `07` `Reflector`** menangkap Vespa merah, aliran air biru, & sepatu Officer + **`06` SSS maple kiri** + **`03` kontras wet/dry tajam** + **`04/14` AO barel terguling & kaki Officer**.
- **SFX:** `liquid_splash.wav` (`T14+0.45s`, `-11.5 dB`).

### `S15` — `s15_sticky_finale` (`57.10s – 59.26s`, Frames `1713–1778`, **Settled Finale**)
- **Narasi:** *"and following a sticky trail right back to him."*
- **Zona & Cast:** `finale_plaza` (`X=300`), `char_broker` (tertangkap, pegang jeriken sirup) diapit `char_officer` (kiri) & `char_auditor` (kanan) di atas **jejak sirup emas lengket**, **Vespa merah klasik** (kanan), **mobil polisi** dengan lightbar merah-biru (kiri), **2 pohon maple musim gugur backlit**, **lampu jalan menyala**, dan **menara gereja putih** di kabut senja.
- **Kamera:** `travel_path` zoom-out lembut yang berhenti halus (`settle_end=true`, `48° -> 54.5°`).
- **Color Script:** `golden_hour_nostalgia` (`sunset_back`, `AgXToneMapping`, exp `1.06`).
- **Efek `01–16`:** **SELURUH 16 EFEK AKTIF BERSAMAAN:**
  - `01–03` Batu plaza basah (`rough 0.045`) vs kering (`0.80`) + bata gedung kiri/kanan/tengah (`bump 0.068`).
  - `04 & 14` AO tebal bawah ban Vespa, standar Vespa, cruiser, barel sitaan, & sepatu 3 karakter.
  - `05` Directional Shadow sore panjang dari belakang-kanan (`PCFShadowMap 2048`).
  - `06` **SSS backlit penuh** pada **2 kanopi pohon maple musim gugur** di kiri & kanan atas (`#F08A28`, `0.78`).
  - `07` **`Reflector` planar puddle** besar di separuh bawah layar memantulkan **wajah ke-3 karakter, Vespa merah, lampu jalan kuning, kanopi maple, langit senja, & mobil polisi**!
  - `08` Fresnel rim emas hangat pada Vespa, cruiser, barel, & ke-3 karakter.
  - `09` `FogExp2(#C2A187, 0.025)` memudarkan menara gereja putih & gedung jauh.
  - `10` Bloom selektif pada **headlamp Vespa**, **lampu jalan**, **headlight & lightbar merah-biru cruiser**, & spark selebrasi.
  - `11` AgX filmic tone mapping menyatukan terang lampu & bayangan basah.
  - `12–13` Edge wear barel & gradien dinding bata bawah.
  - `15` Sheen jok kulit Vespa, jas Auditor, jaket Broker.
  - `16` God Ray senja tipis melintasi menara & kanopi maple.
- **HyperFrames / Remotion / SFX:** End sting `MAPLE HEIST · QUEBEC 2012` (`57.9s–59.26s`, top-safe) + logo maple 3D halus `@remotion/three`.

---

## D. Pipeline Audio, Subtitle, Overlay & Cloud Render

1. **OmniVoice (`k2-fsa/OmniVoice` GPU `fp16`):** Sintesis 16 kalimat `script.txt` -> `voice_omnivoice.wav` (24 kHz mono) -> FFmpeg `loudnorm=I=-14:TP=-1.5:LRA=11` (fallback ke `voice.mp3` terbundel jika HF gagal, tercatat di `run_report.json`).
2. **`faster-whisper` (GPU `large-v3-turbo`, fallback `medium.en`):** Ekstraksi `word_timestamps=True` -> `words_whisper.json` + sinkronisasi ARKit 52 viseme via `extract_vo_lipsync.py` -> `audio_track_arkit52.json` (lolos `validate_lipsync.mjs`).
3. **Three.js `0.187.0` (`threejs_app/`):** Render deterministik `t = frame / 30` (`window.seekAndRender(f)`), self-test SHA-256 `frame 120 -> 300 -> 120` identik, PNG RGB -> `threejs_base_bt709.mp4`.
4. **HyperFrames (`hyperframes_app/`):** Render HTML/GSAP overlay transparan (`hud_scale`, `hud_tamper`, `fx_raid`, `scene_telemetry`) -> `hyperframes_hud.mov` / PNG RGBA sequence.
5. **Remotion v4 + `@remotion/three` (`remotion_app/`):** Komposit akhir video Three.js + overlay HyperFrames + emblem 3D maple `@remotion/three` + kinetic caption `words_whisper.json` + audio mix (OmniVoice + 8 Earshot SFX + BGM `-16.5 dB`) -> FFmpeg **BT.709** (`libx264 -crf 16 -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart`).
6. **Cloud GPU Execution:** Dijalankan serentak lewat **Kaggle GPU (`T4x2` API headless)** dan **Google Colab CLI (`D:\tools\bin\colab.exe`, `T4`)** dengan output terverifikasi `ffprobe` BT.709 + `contact_sheet_final.jpg` + `thumbnail_4k.png`.
