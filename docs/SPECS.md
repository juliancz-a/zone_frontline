# Zone Frontline — Project Specifications (`docs/SPECS.md`)

> **Project Name:** Zone Frontline  
> **Namespace Prefix:** `zftl_`  
> **Target Platform:** S.T.A.L.K.E.R. Anomaly 1.5.2 / 1.5.3 + TheMrDemonized's Modded Exes (`2026.11.27`+)  
> **Genre:** Real-Time Strategy (RTS) Framework & Total-Conversion Game Mode inside X-Ray Monolith

---

## 1. Vision & Philosophy

**Zone Frontline** transforms S.T.A.L.K.E.R. Anomaly into a tactical and economic real-time strategy game played from a free-roaming top-down/isometric 3D camera, while keeping the lethal gunplay, atmosphere, factions, and mutant threats of the Zone intact.

The project is engineered from day one as **two strictly separated layers**:

1. **The Zone Frontline Framework (Core):** A reusable, addon-friendly RTS engine layer inside X-Ray (camera, invisible commander anchor, raycasting, ImGui shell, hybrid selection, dual-mode AI orders, event bus, DLTX-driven registries).
2. **Zone Frontline Content (Default Mod):** The playable RTS experience built on top of that framework (factions, combat squads, specialized workers, hybrid economy, strategic territories, hybrid base building, global mutant threats, and skirmish/campaign modes).

Third-party Anomaly modders must be able to add new factions, units, worker roles, buildings, tech upgrades, or custom maps via **DLTX `.ltx` configs** and **`zftl_on_*` Lua callbacks** without editing core scripts.

---

## 2. Game Modes & Scope

The framework is designed to support multiple game modes on the same core engine:

| Mode | Priority | Description |
| :--- | :--- | :--- |
| **Skirmish (Dedicated New Game Mode)** | **P0 (Primary Target)** | Isolated new-game mode starting directly in RTS view on a single level. Clean state, zero interference from vanilla storyline quests, survival needs, or random scripted events. 30–90 minute matches with clear victory/defeat conditions (HQ destruction, territory dominance, or custom scenario objectives). |
| **Persistent Zone Campaign** | **P2 (Post-Skirmish)** | Long-running multi-session campaign spanning multiple connected Zone levels. Retains faction resources, veteran squads, and territory ownership across map transitions, backed by an offline A-Life abstraction layer for unloaded maps. |
| **Hybrid FPS ↔ RTS Layer** | **P3 (Framework Capability)** | Optional toggleable mode inside a standard Anomaly playthrough (or unit possession inside Skirmish/Campaign), allowing the player to switch between tactical commander view and boots-on-the-ground FPS action. |

### MVP Testbed Map
- **Cordon (`l01_escape`)** is the official MVP and early-development testbed due to its clear north–south lane topology, recognizable landmarks (Rookie Village, Car Park, Rail Bridge, Military Outpost, Farm), well-understood smart terrains, and manageable performance footprint.

---

## 3. Core Gameloop

Zone Frontline blends **Age of Empires 2** macro-economy and worker specialization with **Company of Heroes** squad tactics, cover, and territory control—filtered through S.T.A.L.K.E.R.'s hostile ecosystem.

```text
[1. Establish HQ & Economy]
   Capture nearby territory (passive Rubles/Supplies)
   + Assign Workers (Food, Artifacts, Salvage, Construction)
            │
            ▼
[2. Expand & Fortify]
   Upgrade Map Sockets / Smart Terrains (Barracks, Workshop, Trader Post)
   + Place Field Defenses (Sandbags, Turrets, Mines, Supply Caches)
            │
            ▼
[3. Recruit, Equip & Trade]
   Train Combat Squads + Specialist Units (Leaders, Engineers, Bounty Hunters)
   + Trade Artifacts/Loot via Traders for high-tier gear & Rubles
            │
            ▼
[4. Contest the Zone]
   Fight AI Factions for Strategic Points while surviving Global Mutant Threats
   + Engage in Diplomacy (Alliances, Ceasefires, Trade)
            │
            ▼
[5. Achieve Victory]
   Destroy Enemy HQs / Hold Territory Threshold / Complete Scenario Goal
```

---

## 4. Camera, Player Anchor & Visibility

### 4.1 Invisible Commander Anchor
Because X-Ray ties its A-Life online simulation bubble (`switch_distance`) directly to `db.actor`, Zone Frontline decouples the player's physical avatar from the battlefield in RTS modes:
- Upon entering Dedicated RTS mode, `db.actor` is rendered invisible, invulnerable, stripped of survival degradation (hunger, thirst, sleep, radiation, bleeding), ignored by NPCs/mutants, and detached from FPS movement/weapon inputs.
- An anchor controller (`zftl_anchor.script`) silently keeps `db.actor` positioned at a safe vertical offset/spot tracking the camera's ground focus point, ensuring the region currently observed by the commander remains **online** in real time.
- `switch_distance` is dynamically managed and restored cleanly on mode exit or game reload.

### 4.2 Free-Roaming RTS Camera
- Full 3D angled top-down/isometric camera with:
  - **Panning:** WASD / arrow keys, optional screen-edge scroll, and middle-mouse drag.
  - **Zoom:** Mouse wheel smoothly interpolating height and pitch angle within terrain-safe bounds.
  - **Orbit / Rotation:** Q/E or Alt+Mouse / Right-drag rotation around the focal point.
  - **Terrain Clamping:** Camera altitude stays above level geometry using raycast ground height probes.

### 4.3 Visibility, Occlusion & Interior/Bunker Strategy (X-Ray Constraints)
Because static level geometry (building roofs, baked trees) in X-Ray Monolith is compiled into `level.geom` and cannot be dynamically hidden per-mesh from Lua, Zone Frontline adopts proven RTS visibility patterns:
- **Roofs & Garrisoned Buildings:** Units inside buildings remain 100% visible and selectable through roofs via always-on-top **2D tactical unit badges / CoH-style Garrison Banners** projected via `game.world2ui_many`. Player-constructed buildings (`zftl_building`) use open-top or cutaway-friendly props.
- **Underground Bunkers (e.g., Sidorovich's Bunker):** Modeled as **Surface Entrance Proxies / Trader Sockets**—clicking the surface entrance banner opens trading/base actions and workers drop off at the entrance rally vertex without sending the camera underground. Dedicated underground levels in Campaign mode use ceiling-clamped camera profiles.
- **Tree Canopies & Camera Obstruction:** Camera elevation follows walkable AI-Mesh height (never raycasting onto tree canopies), operates at steep tactical pitch angles (46°–70°), and may optionally explore dynamic near-clip / foliage-fade shaders as an opt-in visual addon later.
- **Occluded Unit Readability:** Staggered camera-to-unit `ray_pick` occlusion checks switch hidden units behind walls/trees to high-contrast **2D silhouette/chevron markers** on top of the 3D scene—preserving 100% compatibility with SSS, Enhanced Shaders, and ReShade.
- **Fog of War (Post-MVP):** MVP runs with full map visibility; post-MVP adds a grid/radius-based Fog of War driven by friendly sightlines and watchposts.

---

## 5. Units, Squads & AI Control

### 5.1 Hybrid Selection Model
Zone Frontline supports both **Squad-level** and **Individual-level** control:
- **Combat Squads (CoH-style):** Backed by `sim_squad_scripted` (2–5 stalkers per squad). Selected, moved, reinforced, and given tactical stances as a single logical unit.
- **Individual & Specialist Units (AoE2-style):** Single NPCs controlled directly—including **Squad Leaders / Heroes**, **Dedicated Workers**, **Engineers**, **Bounty Hunters**, **Artifact Hunters**, and **Traders**.
- Selection supports single-click, Shift-add/remove, marquee box-select, double-click select-all-of-type, and control groups (`Ctrl+1..9`).

### 5.2 Dual-Mode AI Order System
To preserve Anomaly's native combat quality and full compatibility with weapon/AI addons:
- **Forced Locomotion / Task Orders (`Move`, `Retreat`, `Gather`, `Build`, `Repair`, `Haul`):** Override native AI wandering/distraction using a custom `xr_logic` / planner scheme (`zftl_ai_scheme.script`) so units reliably execute player movement and economic tasks without wandering back to vanilla smart terrains.
- **Tactical Combat Orders (`Attack-Move`, `Attack Target`, `Hold Position`, `Guard`):** Move units toward the objective while delegating active firefights, cover-seeking, grenades, and weapon handling to Anomaly's native stalker combat AI.

### 5.3 Unit Ranks, Tiers & Visual Progression
Units follow a 4-tier S.T.A.L.K.E.R. rank progression reflected both in **UI rank badges** (overhead pips & AoE2-style bottom group cards) and **in-world visual equipment/loadouts**:
1. **Tier 1 — Novice / Trainee (Cordon Baseline):** Leather jackets/anoraks, pistols & sawed-off shotguns. Cheap, fast to recruit.
2. **Tier 2 — Experienced / Professional:** Sunrise suits/tactical vests, SMGs & entry rifles (AK-74U / MP5).
3. **Tier 3 — Veteran / Expert:** Combat armor / SEVA suits, scoped assault rifles & sniper rifles.
4. **Tier 4 — Master / Legend:** Heavy armor / Exoskeletons, high-tier NATO/Warsaw weaponry.

Researching tech upgrades at a Barracks/Workshop (or promoting veteran squads) visually upgrades unit equipment and rank insignia via `.ltx` visual/loadout templates (weapon-pack agnostic).

### 5.4 Unit & Worker Roster Roles
Workers can be either **Generalists** (capable of performing baseline gathering/hunting/scavenging tasks at standard efficiency) or **Specialists** (bonuses, specialized gear, unique abilities):

| Category | Role Examples | Primary Function |
| :--- | :--- | :--- |
| **Combat Squads** | Rookies, Riflemen, Assault, Snipers, Heavy/Exo, Fire Support | Territory capture, frontline combat, suppression, flanking |
| **Command / Special** | Squad Leaders, Field Officers | Aura buffs (morale, accuracy, capture speed), tactical abilities |
| **Engineers** | Sappers, Technicians | Construct socket buildings & field defenses, repair structures/gear, lay/clear mines |
| **Food Hunters** | Stalker Hunters | Track and hunt fauna/mutants for Food/Provisions; bonus damage vs. mutants |
| **Artifact Hunters** | Ecologists / Detectors | Locate and extract Artifacts from anomaly fields with reduced anomaly lethality |
| **Bounty Hunters** | Mercenary Trackers | Hunt high-value enemy leaders, elite mutants, or marked targets for Ruble bounties |
| **Traders** | Sidorovich-style Vendors / Convoys | Buy harvested Artifacts/Loot, sell specialized weapons/ammo/supplies, run trade routes |

---

## 6. Economy & Territory Control (Hybrid Model)

Zone Frontline uses a **Hybrid Economy** combining passive territory income with active field gathering and trading:

### 6.1 Core Resources (Extensible via `.ltx`)
1. **Rubles (`rubles`):** Primary currency for recruitment, structures, upgrades, and trading. Generated by controlled territories, bounties, and selling artifacts/loot to Traders.
2. **Supplies / Ammo (`supplies`):** Logistics resource used for combat squad upkeep, reinforcement, defenses, and heavy weaponry. Generated by territory supply points and salvage nodes.
3. **Food / Provisions (`food`):** Sustains active population cap / worker & squad maintenance. Harvested by Food Hunters and traded via supply depots.
4. **Artifacts / Zone Tech (`artifacts`):** High-value strategic resource extracted from anomaly zones by Artifact Hunters; spent on high-tier tech/units or liquidated at Traders for large Ruble surges.

### 6.2 Territory Control
- Maps are divided into **Strategic Zones** anchored to existing Anomaly smart terrains and landmarks (e.g., Rookie Village, Car Park, Mill, Rail Bridge).
- Friendly combat squads/units standing within a zone's capture radius progress ownership (`Neutral → Contested → Owned`).
- Controlled zones provide passive resource ticks, forward reinforcement/drop-off points, and unlocked building sockets.

---

## 7. Base Building & Static AI-Mesh Constraints

Because X-Ray Monolith uses a **precompiled static AI-Mesh** (dynamically spawned physics geometry does not recalculate NPC navigation meshes), Zone Frontline enforces a **Hybrid Construction Model**:

### 7.1 Tier A — Socket / Smart Terrain Major Buildings (Zero Pathfinding Breakage)
- Major structures (**HQ / Command Post**, **Barracks**, **Engineering Workshop**, **Trader Post**, **Watchtower / Radio Relay**) are built on **pre-validated map sockets** defined per level in `gamedata/configs/zftl/maps/zftl_map_<level>.ltx`.
- Sockets either upgrade existing map structures (populating interiors/props around pre-existing navmesh cutouts) or spawn structures in pre-tested clearings with verified entry/exit `level_vertex_id` rally points.
- Addon authors can support custom maps simply by shipping a `zftl_map_<custom_level>.ltx` file.

### 7.2 Tier B — Free-Placement Field Defenses & Utility Props
- Engineers can freely place lightweight structures (**Sandbag Walls**, **Automated/Manned Turrets**, **Minefields**, **Campfires / Forward Drop-Off Crates**, **Barbed Wire**) anywhere on a valid walkable `level_vertex` that passes slope, clearance, and exclusion checks.
- To prevent AI pathing lockups, free-placed objects use low-footprint/step-over geometry or pair with dynamic avoidance/restrictor margins so NPCs route around obstacles instead of getting trapped.

---

## 8. AI Factions, Diplomacy & Global Mutant Threats

- **AI Faction Commanders (`zftl_factions.script`):** Each competing faction runs a modular AI director managing economy, worker assignment, territory expansion, base upgrades, and coordinated squad attack waves.
- **Diplomacy:** Dynamic faction relations (Allied, Neutral, Hostile) supporting shared vision, trade access, ceasefires, and alliances—exposed via callbacks for scenario scripts.
- **Mutants as a Global Threat (`zftl_mutants.script`):** Mutants belong to a global hostile faction that threatens **all** stalker factions equally. Roaming packs guard high-value artifact fields and launch periodic raids (potentially escalated around Emissions/Psy-Storms), creating shared hazards and hunting opportunities for Food/Bounty Hunters.

---

## 9. Addon Compatibility & Design Rules

Compatibility with the broader S.T.A.L.K.E.R. Anomaly modding ecosystem is a **non-negotiable requirement**:

1. **Zero Vanilla Overwrites:** Never replace vanilla Anomaly `.ltx`, `.xml`, or `.script` files outright. Use **DLTX** (`mod_*.ltx`), **DXML**, script callbacks, and surgical runtime monkeypatching (always preserving and chaining the original function).
2. **Weapon & Item Pack Agnostic:** Never hardcode exclusive vanilla weapon/item lists in core logic. Resolve equipment loadouts and trader inventories through `.ltx` templates or safe dynamic lookups so **BaS**, **TAZ**, **GAMMA**, and **EFP** packs work cleanly.
3. **MCM First:** All player-configurable settings (keybinds, camera speed, edge-pan, `switch_distance` ceiling, UI scale, debug overlay) must register cleanly with **Mod Configuration Menu (MCM)** while gracefully falling back to `.ltx` defaults if MCM is not installed.
4. **Custom Map Friendly:** Map-specific data (sockets, zones, resource nodes, spawn bases) lives exclusively in per-level `.ltx` files; the core engine must degrade gracefully or auto-discover basic smart terrains on maps without hand-authored configs.
5. **Graphics & Shader Agnostic:** All player-facing RTS UI renders through native X-Ray `CUIScriptWnd` (`.xml` + `.dds`, 100% skinnable via DXML) while optional dev/editor tools use native Modded Exes `ImGui`—avoiding invasive shader/postprocess hacks and preserving compatibility with **Screen Space Shaders (SSS)**, **Enhanced Shaders**, **Atmospheric Weathers**, and **ReShade**.

---

## 10. Minimum Viable Product (MVP) Definition

Before building economy, base building, or diplomacy, **Phase 1 (MVP)** must deliver a rock-solid playable prototype on **Cordon (`l01_escape`)** featuring:

1. **RTS Mode Toggle / Entry:** Clean entry into top-down RTS view with the Invisible Commander Anchor keeping the viewed area online.
2. **Free-Roam RTS Camera:** Smooth panning (WASD/edge), zoom (scroll), and rotation with terrain height clamping.
3. **Minimal Stylized RTS HUD & Cursor (`CUIScriptWnd`):** Unlocked mouse cursor in native 1024×768 UI space, compact top status bar (camera coords, hovered vertex, selected count), basic command buttons, and marquee selection box overlay (plus optional `-dbg` ImGui tools).
4. **Selection & World Raycasting:** Left-click and marquee box-select on friendly stalkers/squads; right-click ground projection via `level.ray_pick` + `level.vertex_id`.
5. **Basic Orders:** Issue **Move** (strict AI-mesh navigation via custom scheme) and **Attack-Move / Attack Target** orders to one or more NPCs/squads with clear visual feedback.

