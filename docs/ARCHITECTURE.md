# Zone Frontline — Framework Architecture (`docs/ARCHITECTURE.md`)

> **Namespace Prefix:** `zftl_`  
> **Runtime:** X-Ray Monolith (Modded Exes `2026.11.27`+, LuaJIT GC64, Native ImGui, DLTX/DXML)

---

## 1. Architectural Principles

1. **Core vs. Content Separation:** Core engine modules (`zftl_core`, `zftl_camera`, `zftl_orders`, etc.) never hardcode specific factions, Cordon coordinates, or unit rosters. All domain content is loaded from DLTX-patchable `.ltx` configs and Lua registries.
2. **Event-Driven Extensibility:** Modules communicate primarily through Anomaly's callback bus (`AddScriptCallback` / `RegisterScriptCallback` / `SendScriptCallback`) using the `zftl_on_*` convention. Third-party addons hook into the exact same events used internally.
3. **Engine Isolation Layer:** All Modded Exes bindings (camera API, raycasting, ImGui draw/input calls, actor visibility/teleport) are wrapped behind thin adapter modules (`zftl_camera`, `zftl_raycast`, `zftl_anchor`, `zftl_ui`) so future engine updates only require localized fixes.
4. **Deterministic State & Save Compatibility:** All persistent RTS state is stored in a single serializable table (`zftl_state`) marshaled through Anomaly's `save_state` / `load_state` callbacks, avoiding dangling `game_object` userdata references (always store numeric `se_obj.id` / `squad_id`).
5. **Non-Destructive Modding:** Zero overwritten vanilla scripts or configs. All engine integration uses callbacks, DLTX (`mod_*.ltx`), DXML, or chained monkeypatches.

---

## 2. Layered Architecture Overview

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    THIRD-PARTY ADDONS & EXTENSIONS                      │
│   Custom Factions (.ltx) | Custom Units/Roles | Custom Maps | Lua Hooks │
└───────────────────────────────┬──────────────────────────┬──────────────┘
                                │ DLTX / .ltx              │ zftl_on_*
┌───────────────────────────────▼──────────────────────────▼──────────────┐
│                       CONTENT & GAMEPLAY LAYER                          │
│  zftl_economy   zftl_workers   zftl_territory   zftl_building           │
│  zftl_factions  zftl_mutants   zftl_fog         zftl_campaign           │
├─────────────────────────────────────────────────────────────────────────┤
│                     FRAMEWORK CORE & SERVICES                           │
│  zftl_core      zftl_events    zftl_registry    zftl_config / zftl_mcm  │
│  zftl_units     zftl_selection zftl_orders      zftl_ai_scheme          │
├─────────────────────────────────────────────────────────────────────────┤
│                    ENGINE ADAPTERS (X-RAY / EXES)                       │
│  zftl_anchor    zftl_camera    zftl_input       zftl_raycast   zftl_ui  │
└─────────────────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────────────┐
│     X-Ray Monolith (Anomaly 1.5.2/1.5.3 + Modded Exes 2026.11.27)       │
│     LuaJIT GC64 | ImGui | Raycast | A-Life / Smart Terrains | DLTX      │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Directory & Module Map

```text
RTS_Prototype/
├── docs/
│   ├── examples/                            # Official Addon Author SDK & reference templates
│   ├── SPECS.md
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   └── AGENT.md
├── meta.ini
└── gamedata/
    ├── configs/
    │   ├── mod_system_zftl.ltx                  # DLTX root include
    │   ├── text/eng/st_zftl_ui.xml              # English localization strings
    │   └── zftl/
    │       ├── zftl_settings.ltx                # Core defaults (camera, ticks, switch_distance)
    │       ├── zftl_factions.ltx                # Faction definitions & starting kits
    │       ├── zftl_units.ltx                   # Squad & individual unit templates
    │       ├── zftl_buildings.ltx               # Socket buildings & free-placement defenses
    │       ├── zftl_economy.ltx                 # Resource types, node yields, trader rules
    │       ├── zftl_tech.ltx                    # Tech tiers & upgrades (post-MVP)
    │       └── maps/
    │           └── zftl_map_l01_escape.ltx      # Cordon zones, sockets, nodes, spawn points
    └── scripts/
        ├── zftl_audit.script                    # Phase 0 Engine API probe (-dbg gated)
        ├── zftl_core.script                     # Lifecycle, mode state machine, schedulers, save/load
        ├── zftl_events.script                   # Official zftl_on_* callback registration & dispatch
        ├── zftl_registry.script                 # LTX parser & runtime registry API
        ├── zftl_config.script                   # Unified config getter (MCM override -> LTX default)
        ├── zftl_mcm.script                      # Optional MCM registration UI
        ├── zftl_anchor.script                   # Invisible Commander Anchor & switch_distance manager
        ├── zftl_camera.script                   # Free-roam 3D RTS camera controller
        ├── zftl_input.script                    # Keyboard/mouse capture, marquee drag, hotkeys
        ├── zftl_raycast.script                  # 2D screen -> 3D raycast -> level_vertex & entity hit
        ├── zftl_ui.script                       # Native CUIScriptWnd player HUD, command card & world overlays (ui_zftl_hud.xml)
        ├── zftl_debug_ui.script                 # Optional -dbg ImGui dev/inspector/map-socket authoring panel
        ├── zftl_units.script                    # Unit/squad abstraction, spawning, alive/online sync
        ├── zftl_selection.script                # Hybrid squad + individual selection & control groups
        ├── zftl_orders.script                   # Order queue & dual-mode execution dispatcher
        ├── zftl_ai_scheme.script                # Custom xr_logic/GOAP scheme for strict movement & tasks
        ├── zftl_economy.script                  # Faction ledgers, income ticks, drop-offs, trade
        ├── zftl_workers.script                  # Worker/specialist task runners (Gather/Hunt/Build/Trade)
        ├── zftl_territory.script                # Strategic zone ownership, capture logic & bonuses
        ├── zftl_building.script                 # Socket upgrades + free-placement validation & spawning
        ├── zftl_tech.script                     # Tech research queues & 4-tier rank loadout upgrades
        ├── zftl_factions.script                 # AI faction commanders & diplomacy matrix
        ├── zftl_mutants.script                  # Global hostile mutant threat director
        ├── zftl_fog.script                      # Vision grid & Fog of War culling
        └── zftl_campaign.script                 # Multi-level persistence & offline sim bridge
```

---

## 4. Core Module Responsibilities

### 4.1 Lifecycle & Scheduling (`zftl_core.script`)
- Owns the framework state machine: `INACTIVE → INITIALIZING → ACTIVE_RTS → PAUSED → EXITING`.
- Distinguishes between **Mode Profiles**: `"skirmish"` (dedicated new game, priority #1), `"campaign"` (multi-level persistent), and `"hybrid"` (toggleable inside vanilla Anomaly).
- Runs **tiered update loops** to keep Lua frame overhead minimal:
  - **Per-frame (`actor_on_update` / ImGui frame):** Camera interpolation, input polling, ImGui rendering, selection box visuals.
  - **Fast tick (`100 ms` / 10 Hz):** Raycast hover debounce, unit state sync, order progress checks, anchor position update.
  - **Medium tick (`500 ms` / 2 Hz):** Worker task transitions, territory capture progress, Fog of War visibility updates.
  - **Slow tick (`2000–5000 ms`):** Resource income ticks, AI faction commander decisions, global mutant director, dead/orphaned object cleanup.

### 4.2 Invisible Commander Anchor (`zftl_anchor.script`)
- **Problem:** X-Ray switches NPCs/squads offline when their distance from `db.actor` exceeds `switch_distance`.
- **Solution:**
  1. On entering RTS mode, snapshot original actor state (position, visibility, god-mode/invulnerability flags, HUD state, `switch_distance`).
  2. Suppress vanilla survival ticks (hunger/thirst/sleep/radiation/bleeding) and disable actor collision/AI threat visibility (NPCs and mutants ignore the commander anchor).
  3. On each fast tick (with a deadzone threshold, e.g., >10m camera focus delta, to avoid teleport churn), relocate `db.actor` to a safe ground-or-elevated anchor coordinate tracking the camera's ground focal point.
  4. Dynamically raise `switch_distance` via `alife():set_switch_distance(dist)` to a configurable RTS ceiling (e.g., 300–500m, tuned in MCM) so both the viewed region and adjacent combat lanes stay simulated online. **Note:** Vanilla `xr_patch.script` resets `switch_distance` back to `min_dist` shortly after level load, so `zftl_anchor.script` must re-assert its target distance after `xr_patch` settles.
  5. Subscribe to `on_enemy_eval(obj, enemy, flags)` and set `flags.override = true; flags.result = false` whenever `enemy:id() == AC_ID` in Invisible Commander mode so all stalkers and mutants ignore `db.actor` without editing vanilla scripts.
  6. Maintain a clean fallback for **Hybrid mode** where the physical player stalker stays in the world instead of acting as the invisible anchor.

### 4.3 Camera, Input & Raycasting (`zftl_camera`, `zftl_input`, `zftl_raycast`)
- **`zftl_camera.script`:** Maintains logical camera state (`focus_pos`, `yaw`, `pitch`, `distance`, `target_*` for smooth damping). Queries level bounds and ground elevation via `zftl_raycast.get_ground_y(x, z)` to prevent clipping underground or flying outside playable terrain. Applies the resulting position/direction to the verified Modded Exes camera binding from Phase 0.
- **`zftl_input.script`:** Captures keyboard/mouse events when RTS mode is active, respects ImGui capture flags (`ImGui.GetIO().WantCaptureMouse` / `WantCaptureKeyboard`) so clicking HUD buttons never triggers world clicks, and distinguishes click vs. marquee box-drag (`drag_threshold_px`).
- **`zftl_raycast.script`:** Uses verified `game.ui2world(Fvector2)` (1024×768 UI coords → `(world_hit_pos, hit_object_id)`) paired with `ray_pick(pos, dir, range, rq_target, ignore)` for ground height probing, and resolves nearest valid AI-Mesh `level_vertex_id` via `level.vertex_id(pos)` with `level.get_nearby_vertices(pos, radius)` fallback when clicking slightly off-mesh geometry.
- **`zftl_ui.script` + `gamedata/configs/ui/ui_zftl_hud[_16].xml`:** Player-facing RTS interface built on X-Ray's native `CUIScriptWnd` (`.xml` + `.dds`, DXML-skinnable). Natively unlocks the mouse cursor in 1024×768 UI space (matching `game.ui2world` and `game.world2ui_many` 1:1), renders stylized S.T.A.L.K.E.R. panels, command cards, marquee drag boxes, and floating unit health/selection overlays, and forwards non-HUD viewport input to `zftl_input.script`.
- **`zftl_debug_ui.script` (`-dbg` optional):** Developer & map-authoring tools built with Modded Exes `ImGui` (`1.91.8`) for live AI/economy inspection, test spawning, and socket/zone coordinate exporting.

### 4.4 Hybrid Unit Wrapper & Selection (`zftl_units`, `zftl_selection`)
- **`zftl_units.script`:** Normalizes both **Squads** (`sim_squad_scripted`) and **Individual Units** (solo stalkers/workers/leaders) behind a unified `UnitHandle` record stored by stable numeric ID:
  ```lua
  -- Conceptual UnitHandle schema (serializable)
  {
      uid          = "u_104",          -- Stable framework UID
      kind         = "squad",          -- "squad" | "individual" | "building"
      squad_id     = 14820,            -- se_squad.id (nil for solo/building)
      member_ids   = { 14821, 14822 }, -- se_obj.id list
      template_id  = "loner_rifle_sq", -- Key from zftl_units.ltx
      faction_id   = "stalker",
      role         = "combat",         -- "combat" | "worker" | "engineer" | "hunter" | "artifact" | "bounty" | "trader" | "leader"
      stance       = "aggressive",     -- "aggressive" | "defensive" | "hold" | "passive"
      order_queue  = {},               -- Ordered list of pending orders
  }
  ```
- **`zftl_selection.script`:** Manages the currently selected `uid` set, control groups (`1..9`), screen-space bounding projection for marquee selection, and emits `zftl_on_unit_selected` / `zftl_on_unit_deselected`.

### 4.5 Dual-Mode Order System & Custom AI Scheme (`zftl_orders`, `zftl_ai_scheme`)
- **Problem:** Vanilla Anomaly squads constantly receive scripted jobs from `smart_terrain` and `xr_motivator` combat/danger evaluators, causing NPCs to abandon scripted waypoints.
- **Solution:**
  1. Units recruited/managed by Zone Frontline are detached from vanilla autonomous smart-terrain job grabbing (flagged via custom storage `zftl_managed = true`).
  2. `zftl_orders.script` accepts structured orders (`move`, `attack_move`, `attack_target`, `hold`, `retreat`, `gather`, `build`, `repair`, `trade`) with optional Shift-queuing, fires `zftl_on_before_order_issued` (cancellable/modifiable), and dispatches to `zftl_ai_scheme.script`.
  3. **`zftl_ai_scheme.script`** registers a dedicated generic X-Ray GOAP evaluator + action (`property_zftl_active`, `action_zftl_order`) non-destructively via Anomaly's built-in `LoadScheme("zftl_ai_scheme", "zftl_order", modules.stype_stalker)` (using the two-phase `setup_generic_scheme` + `configure_actions` contract in `modules.script`, with zero vanilla file edits):
     - **Strict Mode (`move`, `retreat`, `gather`, `build`):** Evaluates with higher priority than idle/danger/optional combat, calling `npc:set_dest_level_vertex_id(lvid)` with appropriate movement/body/mental states (`move.run`, `move.sprint`, `anim.free`).
     - **Combat-Handoff Mode (`attack_move`, `attack_target`, `hold`, `guard`):** Navigates toward the target vertex when no enemies are engaged, then yields cleanly to Anomaly's native combat planner (`stalker_ids.property_enemy`) so native cover, flanking, grenades, and weapon-pack mechanics execute unaltered.
  4. **Squad Formation Spread:** When issuing a move order to a squad or multi-unit selection, `zftl_orders` uses `level.get_nearby_vertices` (verified in `AnomalyDX11.exe`) to resolve valid nearby `level_vertex_id` offsets around the clicked destination so units spread into a readable formation instead of stacking onto one vertex.

### 4.6 Hybrid Economy, Workers & Base Building
- **`zftl_economy.script`:** Maintains per-faction resource ledgers (`rubles`, `supplies`, `food`, `artifacts` + any addon-registered resources), computes passive income from `zftl_territory`, validates costs, and handles drop-offs and Trader exchanges.
- **`zftl_workers.script`:** Lightweight finite state machines per worker role:
  - *Generalist / Food Hunter:* `IDLE → SEEK_PREY → ENGAGE_HARVEST → RETURN_DROPOFF → IDLE`
  - *Artifact Hunter:* `IDLE → MOVE_TO_ANOMALY → SCAN_EXTRACT → RETURN_DROPOFF → IDLE`
  - *Bounty Hunter:* `IDLE → TRACK_TARGET → ELIMINATE → CLAIM_BOUNTY → IDLE`
  - *Engineer:* `IDLE → MOVE_TO_SITE → CONSTRUCT_OR_REPAIR → IDLE`
  - *Trader:* Stationary socket post or mobile convoy executing buy/sell/supply-route loops.
- **`zftl_building.script`:**
  - **Socket Buildings:** Loaded from `zftl_map_<level>.ltx`. Each socket defines `pos`, `dir`, `rally_lvid`, `zone_id`, and `allowed_types`. Construction spawns visual props/structures via `alife_create` and activates production/tech/trader capabilities without touching active navmesh lanes.
  - **Free-Placement Defenses:** Raycast ghost preview validates walkable `level_vertex_id`, slope angle, minimum distance from other objects/sockets, and faction build radius. On completion, spawns the defense object and registers a soft avoidance zone (`zftl_avoidance` / restrictor) so friendly pathfinding routes cleanly around it.

---

## 5. Event Bus & Public Addon API (`zftl_events.script`)

All public hooks are registered via Anomaly's native `AddScriptCallback` and invoked via `SendScriptCallback`. Addons subscribe using standard `RegisterScriptCallback("<event>", handler)`.

> **Load-Order Rule (Verified from `axr_main.script`):** Because `axr_main.on_game_start()` invokes every script's `on_game_start()` in filesystem alphabetical order, `zftl_events.script` **must** register all `zftl_on_*` callbacks at module load time (top-level initialization) and expose a safe `zftl_events.register(name, fn)` wrapper. This guarantees addons named alphabetically before `zftl_events` (e.g. `aaa_my_addon.script`) never fail with `"callback doesn't exist!"`.

### 5.1 Official Callback Reference

| Callback Name | Payload / Arguments | Notes |
| :--- | :--- | :--- |
| `zftl_on_init` | `(api)` | Fired once after core initialization |
| `zftl_on_register_content` | `(registry)` | Fired after `.ltx` loading; ideal for programmatic addon registration |
| `zftl_on_mode_enter` | `(mode_name)` | `"skirmish"` \| `"campaign"` \| `"hybrid"` |
| `zftl_on_mode_exit` | `(mode_name)` | Cleanup hook when leaving RTS mode |
| `zftl_on_match_start` | `(match_cfg)` | Skirmish or campaign session started |
| `zftl_on_match_end` | `(result)` | `{ winner_faction, reason, stats }` |
| `zftl_on_save_state` | `(m_data)` | Persist addon-specific RTS data |
| `zftl_on_load_state` | `(m_data)` | Restore addon-specific RTS data |
| `zftl_on_unit_selected` | `(uid_list)` | Selection changed (non-empty) |
| `zftl_on_unit_deselected` | `(prev_uid_list)` | Selection cleared or replaced |
| `zftl_on_world_click` | `(hit, button, mods)` | Raw 3D world click (when ImGui didn't capture mouse) |
| `zftl_on_marquee_select` | `(rect, mods)` | Box selection completed (`{ x1, y1, x2, y2 }`) |
| `zftl_on_unit_spawned` | `(unit_handle)` | New RTS-managed squad/unit created |
| `zftl_on_unit_destroyed` | `(unit_handle, killer_id)` | Squad wiped or individual killed |
| `zftl_on_before_order_issued` | `(order_ctx)` | Mutable: set `order_ctx.cancel = true` to block or edit target |
| `zftl_on_order_issued` | `(order_ctx)` | Order accepted and dispatched |
| `zftl_on_order_completed` | `(order_ctx, status)` | `"done"` \| `"failed"` \| `"cancelled"` |
| `zftl_on_resource_changed` | `(faction, res, delta, total, reason)` | Ledger transaction occurred |
| `zftl_on_worker_task_completed` | `(unit_handle, task, payload)` | Harvest, hunt, build, or trade finished |
| `zftl_on_trade_executed` | `(faction, trade_id, details)` | Trader market transaction executed |
| `zftl_on_territory_capture_started` | `(zone_id, faction_id)` | Capture progress begun |
| `zftl_on_territory_captured` | `(zone_id, new_faction, old_faction)` | Ownership flipped |
| `zftl_on_building_placed` | `(building_handle)` | Construction foundation placed |
| `zftl_on_building_completed` | `(building_handle)` | Structure finished and active |
| `zftl_on_building_attacked` | `(building_handle, dmg, killer_id)` | Friendly/enemy building took damage (while HP > 0) |
| `zftl_on_building_destroyed` | `(building_handle, killer_id)` | Structure destroyed |
| `zftl_on_diplomacy_changed` | `(faction_a, faction_b, relation)` | Alliance/war/ceasefire updated |
| `zftl_on_mutant_wave_spawned` | `(wave_ctx)` | Global mutant threat wave spawned |
| `zftl_on_ui_render` | `(ui_ctx)` | Runs inside active ImGui frame for custom addon widgets |

---

## 6. Data-Driven Content & DLTX Schema

Addon authors can extend Zone Frontline purely through `.ltx` files using DLTX (`mod_zftl_*.ltx` overrides) or `#include` extensions.

### Example: Adding a Custom Unit (`mod_zftl_units_myaddon.ltx`)
```ini
[zftl_unit_freedom_marksman_sq]
faction          = freedom
kind             = squad
role             = combat
squad_section    = freedom_sim_squad_veteran
display_name     = st_zftl_unit_freedom_marksman
cost_rubles      = 4500
cost_supplies    = 120
cost_food        = 2
build_time       = 18
required_building = barracks
sight_radius     = 95
```

### Example: Defining a Map Zone & Building Socket (`zftl_map_l01_escape.ltx`)
```ini
[zftl_map_l01_escape]
bounds_min       = -320, -20, -420
bounds_max       =  360, 120,  680
default_cam_pos  = -195,  45, -135
zones            = zone_rookie_village, zone_car_park, zone_rail_bridge

[zone_rookie_village]
display_name     = st_zftl_zone_rookie_village
smart_terrain    = esc_smart_terrain_2_12
center           = -210.5, -20.0, -142.3
capture_radius   = 32
income_rubles    = 150
income_supplies  = 15
sockets          = sock_rv_hq, sock_rv_01, sock_rv_02

[sock_rv_hq]
offset           = 12.2, 0.2, -16.2
yaw_deg          = 40
rally_lvid       = 42108
allowed_types    = hq

[sock_rv_01]
offset           = 19.6, 0.5, -18.7
yaw_deg          = 0
allowed_types    = barracks, workshop, trader_post, watchtower
```

### Extended `.ltx` Schema & Per-Unit / AI Runtime Fields (`Phase 10–11`)
- **`zftl_economy.ltx` (`[zftl_node_ration_cache]`):** Fixed lootable supply-drop / ration nodes (`resource = food`, `yield_per_trip`, `gather_time_sec`, `initial_stock`, `regen_per_min`), placed across starting zones and contested mid-map lanes while keeping mutant carcasses as high-yield bonus food.
- **`zftl_buildings.ltx` & `zftl_building.script`:** Discrete turret parameters (`turret_range`, `turret_fire_interval`, `turret_shot_damage` with `ray_pick` `rqtStatic` LOS + muzzle/hit particles + gunfire audio), exported `BUILDING_TARGET_PRIORITY` (`hq=100` down to `barbed_wire=15`), and separate `spawn_pos`/`spawn_lvid` vs mutable `rally_pos`/`rally_lvid` fields.
- **`mod_system_zftl.ltx` (RTS Mutant DLTX Variants):** Zero-overwrite `zftl_dog_*`, `zftl_boar_*`, `zftl_flesh_*`, `zftl_bloodsucker_*`, and `zftl_sim_squad_*` sections setting `panic_threshold = 0.0` and scaled movement velocities (~70–75%) with `ini_sys:section_exist` fallback in `zftl_mutants.script`.
- **`zftl_settings.ltx` (`[zftl_input]` & `[zftl_combat]`):**
  - MCM-overridable DIK keybinds: `key_jump_hq` (`DIK_HOME`), `key_idle_worker` (`DIK_PERIOD`), `key_last_alert` (`DIK_SPACE`), `key_heal_units` (`DIK_T`).
  - Combat & medkit tuning: `npc_dispersion_mult = 0.28`, `vs_mutant_dispersion_mult = 0.20`, `medkit_max_charges = 2`, `medkit_heal_pct = 0.50`, `medkit_cooldown_sec = 6.0`, `medkit_resupply_radius = 14.0`, `medkit_resupply_interval_sec = 8.0`.
- **`zftl_units.script`, `zftl_factions.script` & `zftl_ai_trace.script` Persistent/Telemetry State:**
  - `st.units.medkits`: Tracks per-stalker `[npc_id] = { charges, cooldown_rem }` alongside `UnitHandle` records in `m_data.zftl_state`.
  - `st.factions.explored_zones` & `st.factions.spotted_enemy_bases`: Persist AI fog/scouting knowledge (`65m` sight radius + `zftl_on_building_attacked` triggers).
  - `zftl_ai_trace.script`: Writes 15s faction snapshots (`t`, `fac`, `phase`, `res`, `pop`, `workers`, `combat`, `bldgs`, `next_goal`, `build_status`, `tier_b`, `zones`, `wave_cd`) plus `[AI_DEATH]`, `[BUILD_FAIL]`, `[UNWEDGE_S3]` events to `zftl_events.log` and `_sdk_exports/zftl_ai_trace.log`.

---

## 7. Multi-Level & Future Expansion Seams

To ensure the architecture scales from **Single-Level Skirmish** to **Persistent Zone Campaign** and **Hybrid FPS↔RTS** without rewrites:
- Every map coordinate, zone, socket, and resource node is keyed by `(level_name, id)` rather than assuming a single active level.
- `zftl_units` separates **persistent strategic state** (faction, template, roster health, vet XP, assigned level) from **online runtime handles** (`game_object` / active `level_vertex_id`), enabling `zftl_campaign.script` to abstract offline battles/economy on non-loaded maps later.
- `zftl_anchor.script` isolates actor-mode behavior behind a strategy (`anchor_mode = "invisible_commander"` vs. `"physical_actor"`), so Hybrid FPS↔RTS mode can be plugged in without rewriting camera, selection, or orders.

---

## Appendix A: Engine Bindings Reference (`Modded Exes 2026.11.27` — Verified)

*Verified in-game on Cordon (`l01_escape`) via `zftl_audit.script` against `STALKER-Anomaly-modded-exes_2026.11.27.zip` (`lua_help_ex.script`, `lua_help_imgui.script`, `callbacks_gameobject.script`, `imgui_lua_debug.script`).*

| Domain | Verified Exact Signatures & Behavior | Notes for Phase 1 Adapters |
| :--- | :--- | :--- |
| **Camera Control** | `level.set_cam_custom_position_direction(pos, dir [, smoothing [, hudDraw [, hudAffect]]])`<br>`level.remove_cam_custom_position_direction()`<br>`device().cam_pos`, `cam_dir`, `cam_top`, `cam_right`, `fov`, `width`, `height` | Confirmed working visually on `l01_escape`. Pass `smoothing = 0, hudDraw = false, hudAffect = false` to suppress FPS weapon HUD and camera sway/tilt. `level.set_cam_collide` is `nil` (not exposed). |
| **Screen ↔ World Projection** | `game.world2ui(Fvector pos [, bool hud=false [, bool allow_offscreen=false]]) -> Fvector2`<br>`game.world2ui_with_depth(pos [, hud [, allow_offscreen]]) -> Fvector` (`x, y` in 1024×768 UI space; `z` = post-proj `w`, `< 0` behind camera, `|z|` = meters)<br>`game.world2ui_many(table positions, bool hud, bool allow_offscreen) -> table`<br>`game.ui2world(Fvector2 ui_pos) -> Fvector world_pos, u16 object_id`<br>`game.ui2world_offscreen(Fvector2 ui_pos) -> Fvector, u16` | **Major win:** `game.ui2world(vector2(x, y))` takes 1024×768 UI coords and returns `(hit_world_pos, hit_object_id)` where `65535` = static world geometry. `game.world2ui_many` batch-projects an entire unit array in one C++ call! |
| **Raycast & AI-Mesh** | `ray_pick(Fvector pos, Fvector dir, float range, rq_target flags, game_object ignore)` (`:query()`, `:get_distance()`, `:get_normal()`, `:get_result()`)<br>`rq_target`: `rqtNone=0`, `rqtObject=1`, `rqtStatic=2`, `rqtBoth=3`, `rqtShape=4`, `rqtObstacle=8`, `rqtDyn=13`<br>`level.vertex_id(Fvector pos) -> u32` (`4294967295` = invalid)<br>`level.vertex_position(u32 lvid) -> Fvector`<br>`level.get_nearby_vertices(Fvector pos, number radius) -> { [lvid] = true }`<br>`level.iterate_nearest` | **Critical:** `level.get_nearby_vertices` takes `(Fvector pos, radius)`, **never** `(lvid, radius)` (passing an integer triggers an unhandled C++ crash). Use it both for squad formation spread and snapping off-mesh clicks (`lvid == 4294967295`) to the nearest walkable vertex. |
| **ImGui Core (`1.91.8`)** | Global `ImGui` table (`230` keys), `ImGui.GetVersion() -> "1.91.8"`, `ImGui.Begin(title, open, flags) -> bool, bool`, `ImGui.Groups.Widget(...)`, `ImGui.GetMousePos() -> vector2`, `ImGui.IsMouseClicked/Down/Released/Dragging(ImGuiMouseButton)`, `ImGui.SetNextFrameWantCaptureMouse/Keyboard(bool)`<br>Engine hooks: `callbacks_gameobject.on_imgui_render`, `callbacks_gameobject.on_imgui_show` | **Confirmed:** `0` draw-list keys and `0` viewport keys are exposed in Lua `ImGui`. 2D world overlays (selection rings, health bars, marquee box) should use borderless `ImGui` windows or an X-Ray `CUIScriptWnd` / `CUIStatic` overlay layer (`AllowCursor(true)`, `AllowCenterCursor(false)`, `GetCursorPosition()` in native 1024×768 UI space). |
| **Actor Anchor & A-Life** | `alife():switch_distance() -> number` (default `750`), `alife():set_switch_distance(dist)`, `alife():teleport_object`<br>`db.actor:set_actor_position(pos)`, `hide_weapon`, `restore_weapon`, `allow_sprint`<br>`bind_stalker_ext.invulnerable_time` (numeric timestamp guard)<br>`level.disable_input()`, `enable_input()`, `is_input_captured()`, `hide_indicators_safe()`, `show_indicators()`, `show_weapon(bool)`<br>`on_enemy_eval(obj, enemy, flags)` (`flags.override = true; flags.result = false`)<br>`get_console():get_string` / `execute` on `ai_aim_inertia_time`, `ai_aim_queue_inertia_time`, `ai_aim_predict_time` | Vanilla `xr_patch.script` resets `switch_distance` after level load, so `zftl_anchor.script` re-asserts RTS `switch_distance` on mode enter and slow tick. **Critical `CActor` constraint:** `db.actor:set_invisible` and `db.actor:invulnerable` log `CAI_Bloodsucker` / `CCustomMonster` class-member errors even inside `pcall` (`CActor` inherits `CEntityAlive`, not `CCustomMonster`). Use `on_enemy_eval` + `actor_on_before_hit` + `actor_on_feeling_anomaly` + symmetric `bind_stalker_ext.invulnerable_time` instead. Tightened `ai_aim_*` cvars must also be snapshotted and restored symmetrically on `exit_rts`. |
| **Logging & VFS Quirks** | `printf()` only expands `%s` (`strformat`) — pre-format numbers with `string.format`.<br>`getFS():r_open` works, but **never** call `fs:r_close(reader)` from Lua (throws C++ exception due to `reader*&` binding). | Documented in `docs/AGENT.md`. |
| **Per-Object Dynamic Shaders & DX11 Depth-Fail** | `game_object:set_shader(int id, string shader_name, string texture_name, bool hud)`<br>`game_object:reset_shader(int id, bool hud)`<br>`game_object:get_shaders([bool hud])`, `game_object:get_default_shaders([bool hud])`<br>DX11 `.s` script API (`dx10ResourceManager_Scripting.cpp`): `dx10zfunc(cmp_func.*)` (`never`, `less`, `lessequal`, `greater`, `notequal`, `greaterequal`, `always`), `zb(test, write)`, `sorting(priority, strict)`, `blend(...)`, `dx10stencil`, `dx10stencil_ref`, `dx10cullmode`, `dx10texture`, `dx10sampler` | **Exact C++ RTTI signatures decoded from `AnomalyDX11AVX.exe` (`2026.11.27`).** Note: `set_shader` requires all 4 args `(surface_id, shader, texture, false)` — omitting `texture` passes `nullptr` and silently no-ops. Preserving each surface's original texture from `get_default_shaders(false)` enables true 3D depth-fail Fresnel rim outlines via custom 2-pass `gamedata/shaders/r3/models_zftl_rim_*.s` + `zftl_rim.vs` (`#include "skin.h"`) + `zftl_rim_*.ps`, swapped dynamically by `zftl_rim.script` **only** while occluded (**zero vanilla shader overwrites**, 100% SSS/Enhanced Shaders compatible). |
| **Fullscreen Post-Process 3D FoW (`r__heatvision`)** | `r__heatvision 1` / `0` -> `CBlender_heatvision` (`stub_screen_space.vs` -> `gamedata/shaders/r3/heatvision.ps`)<br>Bound RTs: `s_image` (`$user$generic0`), `s_position` (`$user$position`)<br>Uniforms: `m_V`, `m_P`, `eye_position`, `timers`, `shader_param_1..8` | **Verified in `AnomalyDX11AVX.exe` (`2026.11.27`).** Built-in true fullscreen post-process pass (never frustum-culled at any camera angle/zoom, zero vanilla/SSS shader overwrites, disabled cleanly via `r__heatvision 0` outside RTS mode). **Critical R3 G-Buffer detail:** `$user$position` (`s_position`) stores `(N.x, N.y, P.z, mtl)` — `.xy` is the packed view-space normal, NOT `P.xy`! Reconstruct true 3D `P_view` from `ndc = (I.tc0.x*2-1, 1-I.tc0.y*2)` and `P_view = (P_raw.z * ndc.x / m_P._11, P_raw.z * ndc.y / m_P._22, P_raw.z)`, then compute exact world offset via orthonormal transpose `mul(P_view, (float3x3)m_V)`. Formats `shader_param_1..8` as no-space `(%f,%f,%f,%f)` in `[-1, 1]`. |
| **Main Menu Boot Timing & New Game Dialog** | `axr_main.on_game_start()` does **not** run at the Main Menu (only after starting/loading a game).<br>Modded Exes `dxml_core.script` loads all `modxml_*.script` files and runs `on_xml_read()` at Main Menu boot.<br>`ui_mm_faction_select.UINewGame` real methods: `Main_Controls`, `Main_CallBacks`, `OnStartGame`; Cordon Loner start key: `"rookie_village"`. | Canonical zero-overwrite pattern for Main Menu / New Game UI injection: register `main_menu_on_init` inside `modxml_zftl_newgame.script`'s `on_xml_read()` to hook `ui_mm_faction_select.UINewGame` before the dialog opens. |
| **Callbacks & Engine Constraints** | `smart_terrain.script`: `on_try_respawn(self, flags)` uses **`flags.disabled = true`** (not `flags.ret_value`).<br>`actor_on_before_hit` & `actor_on_feeling_anomaly` use `flags.ret_value = false`.<br>`vector():set(v)` rejects plain Lua `{ x, y, z }` tables (`no matching overload for 'set'`).<br>`PhysicsShell.cpp:150` asserts `wrong fixed bone` if `fixed_bones = link` is applied to props whose `.ogf` lacks a `link` bone.<br>`CBaseMonster` does not expose `make_object_visible_somewhen` (`CAI_Stalker` only).<br>`physics_shell:disable_collision()` disables solid collision on static RTS buildings without altering AI-Mesh.<br>`xr_object_list.cpp:37` (`destroy_queue.empty()`) crashes if `alife_release` runs during level teardown (`actor_on_net_destroy`, `on_before_level_changing`, main menu disconnect).<br>`alife_create(..., 65535, false)` + `sim:register` / `.repack` triggers `xrDebugNew.cpp:1046` (`pure virtual function call`) when props/ghosts are rotated and released. | Always pass `vector():set(v.x, v.y, v.z)` for save-safe position tables; never apply `fixed_bones = link` to vanilla `dynamic_objects.ltx` crates/barrels/tents; clear `m_data.zftl_state = nil` on `fake_start` when RTS mode is inactive so vanilla saves stay 100% untouched. Always gate `alife_release` / `alife_release_id` via `zftl_core.safe_release*` / `is_shutting_down()`, spawn props with standard 4-arg `alife_create` + `.angle` / `set_yaw` (deferring ghost/pad releases `>=400ms`), transform `zftl_socket_pad.vs` vertices through `m_W`, pad static building `.ogf` root `bbox`/`bsphere` (`tools/blender_zftl_prep_ogf.py`), clear `xr_anomaly_evader` restrictions on RTS units, and use `ps:disable_collision()` on permanent building props to prevent navmesh wedging. |

