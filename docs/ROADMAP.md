# Zone Frontline — Development Roadmap (`docs/ROADMAP.md`)

> **Namespace Prefix:** `zftl_`  
> **Target Engine:** S.T.A.L.K.E.R. Anomaly 1.5.2 / 1.5.3 + TheMrDemonized's Modded Exes (`2026.11.27`)  
> **MVP Testbed:** Cordon (`l01_escape`)

Each task below is designed to be **atomic and verifiable in-game** via MO2 with `-dbg` enabled.

---

## Phase 0: Engine API Audit (`Modded Exes 2026.11.27`)
*Goal: Confirm the exact Lua bindings, function signatures, and behavior exposed in `STALKER-Anomaly-modded-exes_2026.11.27.zip` before writing production engine adapters.*

- [x] **0.1 Replace Prototype Stub:** Retire legacy `rts_test.script` and create `zftl_audit.script` (gated behind `-dbg` / hotkey `F8` and console command) to log verified runtime API probes to the Anomaly console/log.
- [x] **0.2 Audit Native ImGui Bindings:** Enumerate `ImGui` (`pairs(ImGui)` — `1.91.8`, 230 keys, 0 drawlist/viewport keys), inspect `lua_help_imgui.script` and `imgui_lua_debug.script` (`ImGui.Groups`), and confirm X-Ray `CUIScriptWnd` (`AllowCursor`, `GetCursorPosition`) + ImGui overlay strategy.
- [x] **0.3 Audit Camera Control API:** Verified `level.set_cam_custom_position_direction(pos, dir, smoothing, hudDraw, hudAffect)` and `level.remove_cam_custom_position_direction()` visually in-game on Cordon.
- [x] **0.4 Audit Raycasting & Screen Projection:** Verified exact signatures for `game.ui2world(Fvector2) -> (Fvector, u16 obj_id)`, `game.world2ui_with_depth`, `game.world2ui_many`, `ray_pick(pos, dir, range, rq_target, ignore)`, `level.vertex_id`, and `level.get_nearby_vertices(Fvector pos, radius) -> { [lvid]=true }`.
- [x] **0.5 Audit Invisible Commander Anchor Primitives:** Verified `alife():switch_distance()` (`750`), `set_switch_distance`, `db.actor` anchor methods (`set_actor_position`, `set_invisible`, `invulnerable`, `hide_weapon`), and `on_enemy_eval` override.
- [x] **0.6 Document Verified Findings:** Updated **Appendix A** in `docs/ARCHITECTURE.md` with confirmed runtime signatures, coordinate spaces, and quirks.

---

## Phase 1: Rapid Playable MVP (Cordon `l01_escape`)
*Goal: A minimal, rock-solid playable prototype where you enter top-down view on Cordon, pan/zoom/rotate the camera, select one or more stalkers, and issue Move & Attack orders.*

- [x] **1.1 Core Bootstrap & Event Bus:** Created `zftl_core.script`, `zftl_events.script` (load-order-safe `zftl_on_*` callbacks), `zftl_config.script`, `zftl_mcm.script`, `st_zftl_ui.xml`, and `gamedata/configs/zftl/zftl_settings.ltx`.
- [x] **1.2 Invisible Commander Anchor:** Implemented `zftl_anchor.script` (hidden/invulnerable actor, `on_enemy_eval` ignore, navmesh camera-focus tracking, `switch_distance` guard, symmetric exit restore).
- [x] **1.3 Free-Roam 3D RTS Camera:** Implemented `zftl_camera.script` (screen-aligned WASD, mouse-wheel zoom + pitch curve, Q/E + MMB orbit via X-Ray HPB Euler angles with zero roll, AI-Mesh terrain elevation tracking).
- [x] **1.4 Input Router & Raycast Adapter:** Implemented `zftl_input.script` (HUD-aware routing, LMB click/marquee drag, RMB context orders, armed command modes, control group hotkeys) and `zftl_raycast.script` (`game.ui2world`, `game.world2ui_many`, `ray_pick`, `level.get_nearby_vertices` snapping).
- [x] **1.5 Minimal Stylized RTS HUD (`CUIScriptWnd`):** Implemented `zftl_ui.script` + `ui_zftl_hud[_16].xml` (unlocked 1024×768 cursor, PDA status bar, command card + MVP squad spawners, solid 4-edge marquee box, color-coded ping crosshair, pooled 2D unit health bars & selection brackets).
- [x] **1.6 Hybrid Unit Registry & Selection:** Implemented `zftl_units.script` (squad & individual descriptors, weapon-pack-agnostic test squad spawner) and `zftl_selection.script` (squad-first click, Alt solo micro, Shift toggle, batch marquee select, `Ctrl+1..9` control groups).
- [x] **1.7 Custom AI Scheme (`zftl_ai_scheme.script`):** Implemented non-destructive generic GOAP scheme via `LoadScheme("zftl_ai_scheme", "zftl_order", modules.stype_stalker)` supporting strict Move locomotion and native-combat-handoff Attack-Move / Attack-Target / Hold.
- [x] **1.8 Dual-Mode Orders (`zftl_orders.script`):** Implemented Move (with `level.get_nearby_vertices` squad formation spread), Attack-Move, Attack-Target, Hold, Stop, and `zftl_on_before_order_issued` / `zftl_on_order_issued` callbacks.
- [x] **1.9 MVP Smoke Test on Cordon:** Verify full loop on `l01_escape` (toggle RTS mode, spawn friendly & hostile test squads, box-select, move across Rookie Village → Car Park, attack-move into bandits, exit cleanly without leaks or crashes).

---

## Phase 2: Dedicated Skirmish Mode, Registries & Addon Foundations
*Goal: Transition from dev toggle to a clean, dedicated New Game Skirmish mode powered by DLTX `.ltx` configs, MCM settings, and save/load persistence.*

- [x] **2.1 DLTX Config & Registry System:** Implement `zftl_registry.script` loading `mod_system_zftl.ltx`, `zftl_factions.ltx`, `zftl_units.ltx`, `zftl_buildings.ltx`, `zftl_economy.ltx`, and `maps/zftl_map_<level>.ltx`, firing `zftl_on_register_content` for Lua addons.
- [x] **2.2 Dedicated New Game Mode Entry:** Add a clean Skirmish mode entry point (bypassing vanilla Anomaly storyline quests, scripted camp spawns, and survival degradation) spawning the player directly in RTS mode on Cordon with a starting HQ and units.
- [x] **2.3 MCM Integration (`zftl_mcm.script`):** Expose keybinds, camera speeds, edge-pan toggle, `switch_distance` ceiling, UI scale, and debug tools in MCM with graceful `.ltx` fallback if MCM is absent.
- [x] **2.4 Serialization & Save/Load Integrity:** Implement full `save_state` / `load_state` persistence in `zftl_core.script` (and `zftl_on_save_state` / `zftl_on_load_state`) storing only serializable IDs and restoring camera, units, orders, and mode cleanly after quickload.
- [x] **2.5 Production & Match Loop:** Add basic unit recruitment queues (spawning squads/individuals at valid rally `level_vertex_id`s), basic win/loss condition evaluation (HQ destroyed), and match summary screen.

---

## Phase 3: Hybrid Economy & Worker Ecosystem
*Goal: Bring the AoE2-inspired macro economy and specialized S.T.A.L.K.E.R. worker roles online.*

- [x] **3.1 Resource Ledger (`zftl_economy.script`):** Implement per-faction resource tracking (`rubles`, `supplies`, `food`, `artifacts` + addon-extensible types), cost validation, upkeep ticks, and `zftl_on_resource_changed` events.
- [x] **3.2 Resource Nodes & Drop-Offs:** Define Cordon resource nodes in `zftl_map_l01_escape.ltx` (salvage piles, anomaly fields, hunting grounds) and HQ/Depot drop-off targets.
- [x] **3.3 Worker State Machine Framework (`zftl_workers.script`):** Implement reusable worker task FSM supporting both **Generalists** (multi-task capable) and **Specialists** (role efficiency & equipment bonuses):
  - **Food Hunters:** Seek/hunt fauna or mutants and haul provisions back.
  - **Artifact Hunters:** Move to anomaly fields, run extraction timers with anomaly protection, return Artifacts.
  - **Bounty Hunters:** Accept marked enemy leader/mutant targets and grant Ruble rewards upon elimination.
  - **Engineers:** Move to construction/repair targets and advance build/repair progress.
- [x] **3.4 Traders & Market System:** Implement Trader Posts (Sidorovich-style vendor sockets) and basic buy/sell market orders (liquidating Artifacts/loot for Rubles, buying Supplies or weapon-pack-agnostic gear upgrades via `.ltx` lookup).
- [x] **3.5 Economy & Worker HUD:** Extend `zftl_ui.script` with top resource bar, worker idle-alert button, recruitment panel, and Trader exchange window.

---

## Phase 4: Territory Control & Hybrid Base Building
*Goal: Deliver Company of Heroes-style strategic zone capture and AI-Mesh-safe hybrid construction.*

- [x] **4.1 Strategic Zones (`zftl_territory.script`):** Map Cordon landmarks (Rookie Village, Car Park, Mill, Rail Bridge, Farm, Military Outpost) in `zftl_map_l01_escape.ltx`; implement capture radius checks, contested states, ownership flips (`zftl_on_territory_captured`), and passive resource ticks.
- [x] **4.2 Tier A — Socket Major Buildings (`zftl_building.script`):** Implement pre-validated map socket placement for HQ, Barracks, Engineering Workshop, Trader Post, and Watchtower, complete with Engineer construction progress, visual prop spawning, rally points, and damage/destruction handling.
- [x] **4.3 Tier B — Free-Placement Field Defenses:** Implement raycast ghost preview with live validity checks (walkable `level_vertex`, slope threshold, clearance, friendly territory bounds) for Sandbags, Turrets, Minefields, and Forward Supply Crates, paired with soft avoidance/restrictors to prevent AI-Mesh trapping.
- [x] **4.4 Tech Tiers, Unit Ranks & Visual Upgrades:** Implement `zftl_tech.ltx` unlocks and 4-tier rank progression (Novice pistol/shotgun → Experienced SMG/AK → Veteran scoped rifle/SEVA → Master Exo) reflected by visible weapon/outfit upgrades and rank insignia badges, plus upgraded detectors for Artifact Hunters and reinforced fortifications.

---

## Phase 5: AI Factions, Diplomacy & Global Mutant Threats
*Goal: Turn Cordon into a living, contested RTS battlefield with intelligent rival factions and shared environmental danger.*

- [x] **5.1 AI Faction Commander (`zftl_factions.script`):** Build modular AI director managing rival faction economy, worker assignment, territory capture priorities, socket construction, and timed squad attack/defense waves.
- [x] **5.2 Diplomacy System:** Implement dynamic faction relation matrix (`Allied`, `Neutral`, `Hostile`), peace/alliance offers, shared vision toggles, and `zftl_on_diplomacy_changed` hooks.
- [x] **5.3 Global Mutant Threat Director (`zftl_mutants.script`):** Spawn hostile-to-all mutant packs guarding anomaly fields and launching periodic multi-faction raids (optionally tied to Emissions/Psy-Storms), feeding natural targets to Food Hunters and Bounty Hunters.

---

## Phase 6: Tactical Polish, Fog of War & Addon Ecosystem Readiness
*Goal: Polish UX, implement Fog of War, verify third-party addon compatibility, and ship official modding examples.*

- [x] **6.1 Vision & Fog of War (`zftl_fog.script`):** Implement grid/radius-based sight system driven by friendly squads, leaders, scouts, and Watchtowers; hide enemy markers/healthbars outside vision and render tactical Fog of War on the minimap/HUD.
- [x] **6.2 Tactical Minimap, Patrol & Command Card Polish:** Add interactive ImGui/CUIScriptWnd minimap (click-to-pan, right-click move orders, zone ownership colors, combat alert pings), **Patrol** waypoints & tactical stances (Aggressive/Defensive/Stand Ground), unit portraits/icons in the AoE2 bottom group panel, and localized `st_zftl_ui.xml` strings.
- [x] **6.3 Compatibility Verification Pass:** Test and fix edge cases alongside popular Anomaly addons: **MCM**, **BaS / weapon packs**, **GAMMA/EFP-style item lists**, **SSS / weather mods**, and **custom map packs**.
- [x] **6.4 Addon Author SDK & Example Addons:** Ship minimal reference templates demonstrating (a) adding a custom faction/unit via DLTX `.ltx`, (b) adding a custom ability via `zftl_on_*` Lua callbacks, and (c) adding a new playable map (`zftl_map_<level>.ltx`).

---

## Phase 7: Long-Term Expansion — Persistent Campaign & Hybrid FPS↔RTS
*Goal: Unlock multi-level Zone conquest and optional FPS commander play using the expansion seams built into the core.*

- [x] **7.1 Multi-Level Campaign State (`zftl_campaign.script`):** Track global Zone territory map, faction treasuries, and veteran squad rosters across multiple Anomaly levels.
- [x] **7.2 Offline A-Life Battle & Economy Abstraction:** Simulate simplified resource ticks, squad movement between connected levels, and auto-resolved skirmishes on non-loaded maps while the player commands the active level.
- [x] **7.3 Hybrid FPS ↔ RTS Mode:** Implement `"physical_actor"` strategy in `zftl_anchor.script` allowing seamless toggling between FPS stalker gameplay (or direct unit possession) and tactical RTS command mode.

---

## Phase 8: Alpha RTS Polish & Overhaul (100% Shader-Safe)
*Goal: Address playtest feedback and elevate Zone Frontline into an authentic, intuitive AoE2/StarCraft/CoH RTS experience on Cordon with zero shader conflicts.*

- [x] **8.1 Stage A — Stability, New Game Mode & Purge:**
  - Fixed `Esc` crash (`zb.fill` typo in `zftl_ui.script`) and mutant `set_dest_level_vertex_id` `BusyHandsDebug` spam in `zftl_mutants.script`.
  - Injected DXML `"Zone Frontline (RTS)"` checkbox into Anomaly's New Game menu (`modxml_zftl_newgame.script` + `zftl_newgame.script`), locking Alpha to Loners on Cordon, auto-launching Skirmish, removing `F8` toggle, and routing `Esc` cleanly to Anomaly's Pause Menu.
  - Implemented full vanilla Cordon A-Life purge on RTS start + `on_try_respawn` (`flags.disabled = true`) blocking for exact RTS population counts.
  - Eliminated actor anomaly/radiation/hit visual effects in `zftl_anchor.script` (`actor_on_before_hit`, `actor_on_feeling_anomaly`, PP clearing, parked safe anchor with `switch_distance = 750`).
  - Fixed scroll-wheel zoom (`always_show_scroll="1"`, `3200px` spacer, dynamic midpoint, removed false `> 200` cutoff).
- [x] **8.2 Stage B — Minimap, Tactical FoW, Scoreboard & 2D Silhouettes:**
  - Wired real Cordon minimap (`map\map_escape` aligned to `minimap_bound_rect`) with a live 4-edge AoE2 camera viewport box.
  - Upgraded 16×16 Tactical Fog of War shroud over `map\map_escape`, gating unseen enemy units, buildings, zones, and undiscovered resource nodes.
  - Added AoE2 Faction Scoreboard above the minimap displaying Loners, Bandits, and Military with live color-coded composite scores.
  - Added shader-safe stylized 2D occluded unit silhouettes (`ray_pick` visibility checks) behind walls, roofs, and trees.
- [x] **8.3 Stage C — Building-Driven UI, Unified Workers, Visible Nodes, Clickable Sockets & Prefabs:**
  - Removed global top-bar `Recruit`/`Build`/`Tech`/`Market`/`CAM`/`POS`/`Skirmish`/`Zone` clutter; clicking owned buildings opens contextual Command Card actions (HQ, Barracks, Market, Workshop, Defenses) and RMB sets Rally Points.
  - Consolidated field workers into a unified Worker class (`worker_general`) with a Worker Build UI (`B`), StarCraft-style continuous gather + auto-deposit, and scout-to-discover 3D + color-coded world/minimap Resource Nodes.
  - Implemented visible clickable 2D/3D Building Sockets during socket placement so the player picks the exact slot instead of auto-assigning by order.
  - Upgraded `mod_system_zftl.ltx` & `zftl_buildings.ltx` to multi-prop composed S.T.A.L.K.E.R. prefabs (`ph_tent`, `awr_tiski`, `disel_generator`, `med_stolik_01`, `wood_fence_1`, `debris_01`, `transiver`, `rupor`, crates, barrels) with safe skeleton physics (no invalid `fixed_bones = link`).
- [x] **8.4 Stage D — True RTS AI Overhaul:**
  - Upgraded rival AI commanders (`zftl_factions.script`) to train 3–5 unified Workers, gather real resources across node types, construct Barracks/Watchtowers/Workshops/Markets on owned sockets with worker assistance, muster squads at base until wave strength (while defending HQ/workers immediately), expand to neutral zones, and launch coordinated attacks.
- [x] **8.5 Post-Alpha Playtest Polish (3D Rim Shader, Audio, Task-Lock AI, Carcasses & UX):**
  - **Build Crash, Clear Sockets & Unstuck Spawns (#11, #7):** Fixed `zftl_input.script` `trigger_ping` `Fvector` overload crash on plain `{x,y,z}` socket tables; moved Rookie Village sockets onto open clearings with automated sky/horizontal raycast validation (`has_clear_sky`, `resolve_clear_socket_spot`), 5–8m clear rally points (`resolve_clear_rally_point`), localized Cordon zone names (`st_zftl_ui.xml`), and a 2.4s AI stuck-unit watchdog in `zftl_ai_scheme.script`.
  - **True DX11 Depth-Fail 3D Rim Outline Shader (#5):** Replaced 2D green occluded rectangles with custom 2-pass skinned DX11 shaders (`models_zftl_rim_*.s`, `zftl_rim.vs`, `zftl_rim_*.ps`) swapped dynamically via Modded Exes `obj:set_shader` / `obj:reset_shader` (`zftl_rim.script`) only while occluded — zero vanilla shader overwrites (100% SSS safe).
  - **Authentic S.T.A.L.K.E.R. Voice Audio (#2):** Added `zftl_audio.script` playing 2D faction-matched stalker voice acknowledgments (select, move, attack, work tasks) + UI click feedback with cooldown throttling.
  - **Task-Locked AI, Work Animations & Floating Task Labels (#3, #4):** Locked moving/working units against opportunistic aggro drift in `zftl_ai_scheme.script` (`task_locked` suppression in `on_enemy_eval` + `eva_zftl_order`), wired authentic Anomaly `state_mgr` animations (`pickup_crouch`, `probe_crouch`, `search_corpse`, `sit_knee`), and added floating 2D world task labels (`BUILDING 45%`, `SALVAGING 60%`, `BUTCHERING 80%`, `HAULING +25`).
  - **AoE2 Click Granularity & Worker/Fighter Differentiation (#6, #8):** Single LMB selects 1 unit, double-click (`<= 380ms`) selects all on-screen units of the same role/type; Workers carry Makarov PM + Knife only, default to `passive` stance, and display distinct Amber-Gold HUD styling.
  - **Harvestable Mutant Carcasses & Depleting Salvage Piles (#9, #10B):** Removed fixed hunting grounds; slain mutants drop harvestable `[MEAT]` carcasses butchered for Food, while 4-prop Salvage piles physically disappear crate-by-crate as stock depletes.

---

## Phase 9: RTS Refinement Suite (Debug Mode, SDK, Hybrid Combat AI, DX11 Rings, Live 2D PDA & UI Asset Pipeline)

- [x] **9.A — `F8` Debug Mode & Worker Stuck-State Overhaul:** Added MCM-rebindable `F8` Debug Mode with pooled 2D AI path breadcrumbs, GOAP telemetry labels, worker slot markers, rival AI freeze, and 6-sector perimeter gather/dropoff slots + 3-stage directional stuck watchdog.
- [x] **9.B — 4-Tab In-Game ImGui SDK (`zftl_sdk.script`):** Live Map/Socket/Node editor, live 3D Structure Prefab Composer (root + `extra_props` offsets), Unit template editor, and Sandbox controls exporting ready-to-use `.ltx` files to `gamedata/configs/zftl/_sdk_exports/`.
- [x] **9.C — Hybrid CoH + AoE2 Combat AI:** Kept GOAP direct-fire ownership inside `zftl_ai_scheme.script` for immediate shooting on `Attack-Target`, `Stand Ground`, and post-move micro arrival; weapon-raised short repositions (`assault` < 18 m); suppressed vanilla looting/campfire hijacks; added CoH RMB-drag directional line formations.
- [x] **9.D — Dedicated DX11 Terrain Rings, Holograms & Commander NVG:** Added dedicated terrain-projected DX11 ring shaders (`models_zftl_ring_friend/hostile/neutral.s` + `zftl_ring.vs/.ps`, always visible & subtle), building placement holograms (`models_zftl_ghost_ok/bad.s`), pulsing construction overlay (`models_zftl_construct.s`), and `N`-key Commander Tactical NVG in `heatvision.ps`.
- [x] **9.E — Live 2D RTS Command PDA (`zftl_pda.script`):** Zero-overwrite 2D PDA (`P` / `Tab`) running live over the battlefield with 6 tabs: Tactical Map (LMB jump / RMB move / Omniscient layer), Forces OOB, Economy, Diplomacy, clickable Comms Log, and `F8` Debug A-Life tracker enumerating all online + offline entities.
- [x] **9.F — Manual UI Art & Icon Pipeline (`zftl_ui_assets.ltx` / `.script`):** Config-driven asset registry + `ui_zftl_atlas.xml` sprite-sheet descriptor for zero-AI manual icon/background swapping.

---

## Phase 10: Cordon Skirmish MVP & Stability Suite

- [x] **10.1 — Critical Stability, Teardown Crash & Visual Culling Fixes:**
  - Added early `zftl_core.begin_teardown()` (`shutting_down` flag on `actor_on_net_destroy`, `on_before_level_changing`, console `disconnect`/`quit`, and `ui_main_menu` hooks) plus `safe_release` / `safe_release_id` guards across all `zftl_*.script` modules and deferred queues, eliminating `CObjectList::~CObjectList destroy_queue.empty()` exit crashes.
  - Guarded `(IsStalker(obj) or IsMonster(obj))` and `type(obj.alive) == "function"` in `zftl_units.script`, and removed invalid `CActor:set_invisible`/`invulnerable` calls in `zftl_anchor.script` (relying on `on_enemy_eval`, `actor_on_before_hit`, `actor_on_feeling_anomaly`, and symmetric `bind_stalker_ext.invulnerable_time`).
  - Padded `.ogf` root bounding boxes/spheres (`tools/blender_zftl_prep_ogf.py` + `market.ogf`, `hq.ogf`, `barracks.ogf`), added raycast `portal_warning` flagging, and raised `zftl_socket_pad_proxy` spawns by `+0.12m` to prevent HOM/frustum pop-out.
- [x] **10.2 — Sandbox Debug Freeze & Full Socket SDK Overhaul:**
  - Added `sandbox_freeze` (`is_sandbox_frozen()` / `set_sandbox_frozen()`, `clear_hostiles_and_mutants()`) in `F8` Debug UI and SDK Studio toolbar.
  - Standardized Cordon map sockets to `sock_<zone>_hq` (`hq`) and generic `sock_<zone>_NN` (`allowed_types = barracks, workshop, trader_post, watchtower`).
  - Fixed live `physic_object` yaw rotation (`se_obj.angle` / `set_yaw` + `m_W` transform in `zftl_socket_pad.vs` with deferred `>=400ms` ghost release), added SDK Map building ghost previews, real-time `+ Add Socket` green/red AI-mesh/sky/clearance validation, `- Delete Socket`, and **Override Map LTX** (with timestamped `.bak` backups).
- [x] **10.3 — AI Economy Deadlock, Mutant Tracking & Phased Skirmish Aggression:**
  - Decoupled AI worker production/recovery from building/combat ticks (`zftl_factions.script`) and fixed unreachable nodes (`node_no_depot_salvage`, `node_sc_*`).
  - Eliminated intra-faction/allied friendly fire (`on_enemy_eval` + `npc_on_before_hit`), capped consecutive Stage-3 unwedges (reroute after 2), implemented Early/Mid/Late AI aggression phasing + hybrid Tier B field fortifications (`sandbag_wall`, `barbed_wire`, `turret_post`).
  - Tightened vs-mutant combat (`vs_mutant_dispersion_mult = 0.22`, `MUTANT_COMBAT_RANGE_SQR = 32^2`, ranged hit floor, symmetric `ai_aim_inertia_time`/`ai_aim_queue_inertia_time`/`ai_aim_predict_time` restoration).
- [x] **10.4 — Food & Economy Rework (Fixed Ration Caches + Bonus Carcasses):**
  - Added `[zftl_node_ration_cache]` (`food`, `regen_per_min = 10`) and placed fixed ration caches across Rookie Village, South Outpost, North Outpost, Grain Mill, and Farmstead (`zftl_map_l01_escape.ltx`), keeping `[MEAT]` mutant carcasses as a high-yield bonus (`16..32` food + Rubles deposit bonus).
- [x] **10.5 — Complete Cordon Skirmish Loop & Tactical QoL:**
  - Implemented Annihilation elimination rules (0 production buildings/HQs + 0 units or insufficient rebuild resources) and 100% Zone Domination `45s` visible HUD countdown, plus enriched `match_panel` stats (`units_trained`, `units_lost`, `enemies_eliminated`, `zones_controlled`, New Skirmish & Main Menu buttons).
  - Added top-center timed `alert_banner` (`zftl_on_building_attacked`, `zftl_on_building_completed`, `zftl_on_unit_spawned`, `zftl_on_territory_captured`) with 12s under-attack throttle, 2D audio cues (`zftl_audio`), and `Space` Jump-to-Last-Alert (`last_alert_pos`).
  - Added MCM-rebindable RTS hotkeys (`key_jump_hq`, `key_idle_worker`, `key_last_alert`, `key_heal_units`) in `zftl_mcm.script` / `zftl_settings.ltx`.
  - Wired building-origin spawning + automatic `move`/`attack_move` rally orders and a projected `[RALLY]` flag marker when production buildings are selected.
  - Added persistent per-stalker medical charges (`medkits = 2/2`, `6s` cooldown, slow-tick `14m` resupply near HQ/Barracks/Supply Crate, `"Heal [T]"` command card button, single `<95%` & multi `<75%` heal, green `+HP%` popups).

---

## Phase 11: Polish & AI Refinement

- [x] **11.1 — HUD Debug Quick-Bar, Custom AI Telemetry Logger & Military South Outpost Fix:**
  - Exposed compact top-center `dbg_bar` directly below `[DEBUG MODE - F8]` on `ZFTL_HudWnd` (`ui_zftl_hud[_16].xml` + `zftl_ui.script`) with one-click `Freeze AI`, `FoW`, `Clear Hostiles`, and `AI Trace` toggles, removing the duplicate ImGui sandbox checkbox from `zftl_debug_ui.script`.
  - Created `zftl_ai_trace.script` writing 15s per-faction snapshots and immediate `[AI_DEATH]`, `[BUILD_FAIL]`, `[UNWEDGE_S3]` events to `zftl_events.log` and `gamedata/configs/zftl/_sdk_exports/zftl_ai_trace.log` (truncated on `zftl_on_match_start`).
  - Purged vanilla Cordon minefields (`zone_mine_field_soc*`), `esc_btr`, and `esc_smart_terrain_3_16_minigun` during `zftl_core.purge_vanilla_alife`, repositioned `node_sc_rations` away from hazard approaches, and added `worker_death_cd` threat dispatch in `zftl_factions.script`.
- [x] **11.2 — Rally Spawning Separation, Collision/Pathing Fixes & AoM-Style Buildable HQ:**
  - Exported `zftl_building.resolve_clear_rally_point` and persisted immutable `spawn_pos`/`spawn_lvid` separately from mutable `rally_pos`/`rally_lvid` so trained units spawn beside the structure and march (`move`/`attack_move`) to player-set rally points.
  - Disabled physics collision shells (`ps:disable_collision()`) on permanent building props via `freeze_prop_id`, upgraded `zftl_workers` to target exterior perimeter slots (`avoidance_radius + 1.4..4.0m`), and cleared dynamic vanilla anomaly `in_restrictions` (`xr_anomaly_evader.disabled = true`) on `zftl_managed` stalkers for direct cross-map routing.
  - Enabled AoM-style buildable Town Centers (`hq`) on dedicated `sock_*_hq` sockets (`allowed_types = hq`), added `sock_cp_hq` and `sock_fm_hq` on Cordon, expanded HUD Worker Build slots (`MAX_BUILD_BTNS = 10`), and wired AI HQ rebuild priority.
- [x] **11.3 — Watchtower Rebalance, Building Target Priority & Tier B Siege Rules:**
  - Rebalanced `watchtower` (`turret_range = 42`, `turret_fire_interval = 0.85`, `turret_shot_damage = 0.18`) and `turret_post` (`48`, `0.45`, `0.14`) in `zftl_buildings.ltx` + `zftl_building.script` using discrete fire intervals, `ray_pick` `rqtStatic` LOS checks (`has_turret_los`), muzzle (`amik\weapons\btr\muzzle6ways1`) & hit (`hit_fx\blood\blood`) particles, and `zftl_audio.play_turret_shot`.
  - Removed passive proximity drain on `tier == "defense"` structures in `tick_proximity_siege`, added & exported `BUILDING_TARGET_PRIORITY` (`get_target_priority`: `hq=100`, `barracks=85`, `turret_post=80`, `watchtower=75`, `workshop=65`, `trader_post=60`, `supply_crate=40`, `sandbag_wall=20`, `barbed_wire=15`), and scored AI targets accordingly.
- [x] **11.4 — LOS-Gated Combat AI, Anti-Distraction, Debug Telemetry & No-Panic Mutants:**
  - Added 120ms cached `has_los(npc, target)`, tightened `EVAL_FORCE_RANGE_SQR` (`45^2`) and `EVAL_MUTANT_RANGE_SQR` (`28^2`), stopped wall-firing after `LOS_STOP_FIRE_MS = 1500`, suppressed mutant distractions beyond `20m` while assaulting/engaging stalkers (`is_mutant_distraction`), kept strict player `move`/`retreat` GOAP priority, tightened `npc_dispersion_mult = 0.28` / `vs_mutant_dispersion_mult = 0.20`, and added live combat labels (`[FIRE -> #id]`, `[NATIVE_COMBAT -> #id]`, `[STUCK:Sn]`).
  - Removed invalid `CBaseMonster` calls to `make_object_visible_somewhen` in `zftl_mutants.script`, added `GUARDIAN_LEASH_SQR = 35^2` leashing, and added zero-overwrite DLTX RTS mutant variants (`zftl_dog_*`, `zftl_boar_*`, `zftl_flesh_*`, `zftl_bloodsucker_*`, `zftl_sim_squad_*` in `mod_system_zftl.ltx`) with `panic_threshold = 0.0` and scaled speeds (~70–75%).
- [x] **11.5 — Priority AI Build Order, Reliable Tier B Defenses & Organic Scouting Tempo:**
  - Reordered `BUILD_PRIORITY` to `{ "barracks", "trader_post", "workshop", "watchtower" }` and paused Pass 1 (`saving_for:<btype>`) instead of spending down on watchtowers before core structures are completed.
  - Enabled reliable AI Tier B defenses (`sandbag_wall`, `barbed_wire`, `turret_post`) once a faction has a completed `barracks` and `>= 2` combat squads (`28s` interval, `fort_cap` 3/4/6, `rubles >= 900`, `supplies >= 60`) sampling up to 6 candidates across base perimeter (`12–20m`, ±24°) and captured central zones (`10–18m`).
  - Added persistent `explored_zones` and `spotted_enemy_bases` intel memory (`65m` sight detection + `zftl_on_building_attacked`), accelerated match pacing (Early `0–3.5m`, Mid `3.5–9m`, Late `9m+`; `wave_interval` 65s/44s/30s), and drove Early/Mid recon patrols (`find_unexplored_scout_zone`) before coordinated Late/scouted assaults.

