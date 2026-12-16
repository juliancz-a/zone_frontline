# Zone Frontline — Addon Author SDK & Examples

Zone Frontline (`zftl_`) is designed so third-party S.T.A.L.K.E.R. Anomaly modders can add **factions, units, buildings, abilities, and maps** without editing any core `zftl_*` file or overriding vanilla Anomaly files.

All example packages in this directory mirror the exact `gamedata/` layout so they can be dropped directly into an MO2 mod folder:

- [`addon_custom_faction_dltx/`](addon_custom_faction_dltx/gamedata/configs/zftl/addons/zftl_addon_clear_sky_plus.ltx) — Data-driven faction & unit pack via `.ltx` / DLTX.
- [`addon_custom_ability_lua/`](addon_custom_ability_lua/gamedata/scripts/zftl_addon_flare_strike.script) — Lua 5.1 extension hooking `zftl_on_*` callbacks and raycast/economy APIs.
- [`addon_custom_map/`](addon_custom_map/gamedata/configs/zftl/maps/zftl_map_l02_garbage.ltx) — Full strategic map definition for Garbage (`l02_garbage`).

---

## 1. Adding Custom Factions & Units (`.ltx` & DLTX)

`zftl_registry.script` loads core `.ltx` definitions from `gamedata/configs/zftl/` and then automatically discovers addon configs in two places (plus standard Modded Exes DLTX overrides):

1. **Dedicated Addon Folder:** `gamedata/configs/zftl/addons/*.ltx` (recommended for standalone addon packs).
2. **Prefixed Configs:** `gamedata/configs/zftl/zftl_addon_*.ltx`.
3. **DLTX In-Place Patches:** `gamedata/configs/mod_zftl_*.ltx` (patches core `zftl_factions.ltx`, `zftl_units.ltx`, `zftl_buildings.ltx`, `zftl_economy.ltx`, or `zftl_tech.ltx` via `![section]` / `@[section]`) and `gamedata/configs/mod_system_*.ltx` (registers new `ini_sys` squad or prop sections).

### Faction Schema (`[zftl_factions]` & `[zftl_faction_<id>]`)

```ini
[zftl_factions]
factions            = csky

[zftl_faction_csky]
display_name        = st_zftl_fac_csky
color_rgb           = 85, 210, 240
default_hq_unit     = csky_novice
starter_squads      = csky_novice, csky_swamp_recon_sq
starter_workers     = worker_general, artifact_hunter
ai_aggression       = 0.55
default_enemies     = bandit, army, killer
default_allies      = stalker, ecolog
```

### Unit / Squad Schema (`[zftl_units]` & `[zftl_unit_<id>]`)

```ini
[zftl_units]
units               = csky_swamp_recon_sq

[zftl_unit_csky_swamp_recon_sq]
faction             = csky                       ; Faction id or "any" for shared specialists
kind                = squad                      ; "squad" | "individual"
role                = combat                     ; "combat" | "worker" | "engineer" | "food_hunter" | "artifact_hunter" | "bounty_hunter" | "trader" | "leader"
squad_section       = csky_sim_squad_advanced    ; Any Anomaly squad section in ini_sys
fallback_section    = stalker_sim_squad_novice   ; Validated via ini_sys:section_exist() if weapon/squad mods are absent
display_name        = st_zftl_unit_csky_swamp_recon_sq
rank_tier           = 2
cost_rubles         = 1350
cost_supplies       = 65
cost_food           = 3
cost_artifacts      = 0
build_time          = 12
required_building   = barracks                   ; "hq" | "barracks" | "workshop" | "trader_post" | "none"
required_tech       = tech_tier_2                ; Tech id or "none"
sight_radius        = 92
upkeep_food         = 2
upkeep_supplies     = 4
```

> **Weapon/Faction Pack Safety:** `zftl_registry.script` validates `squad_section` against `ini_sys:section_exist(...)` at load time and transparently falls back to `fallback_section` (and finally `stalker_sim_squad_novice`) so missing third-party squad packs never CTD.

See the complete working example in [`addon_custom_faction_dltx/`](addon_custom_faction_dltx/gamedata/configs/zftl/addons/zftl_addon_clear_sky_plus.ltx).

---

## 2. Hooking `zftl_on_*` Callbacks in Lua

`zftl_events.script` registers all official `zftl_on_*` callbacks at **module load time** via `AddScriptCallback`. That means even if your script is named alphabetically before `zftl_events` (e.g., `aaa_my_addon.script`), subscribing inside `on_game_start()` will never fail with `"callback doesn't exist!"`.

Subscribe using either `zftl_events.register(event_name, fn)` or vanilla `RegisterScriptCallback(event_name, fn)`.

### Official Callback Reference

| Callback | Arguments | Purpose |
| :--- | :--- | :--- |
| `zftl_on_init` | `(api)` | Core initialization finished |
| `zftl_on_register_content` | `(zftl_registry)` | Fired right after `.ltx` loading; use `zftl_registry.register_*` to add content dynamically |
| `zftl_on_mode_enter` | `(mode_name)` | Entered RTS mode (`"skirmish"` \| `"campaign"` \| `"hybrid"`) |
| `zftl_on_mode_exit` | `(mode_name)` | Exited RTS mode |
| `zftl_on_match_start` | `(match_cfg)` | Skirmish or campaign match started |
| `zftl_on_match_end` | `(result)` | Match ended (`{ winner_faction, reason, stats }`) |
| `zftl_on_save_state` | `(m_data)` | Persist addon state under a unique key on `m_data` |
| `zftl_on_load_state` | `(m_data)` | Restore addon state from `m_data` |
| `zftl_on_unit_selected` | `(uid_list)` | Selection set updated (non-empty) |
| `zftl_on_unit_deselected` | `(prev_uid_list)` | Selection cleared or replaced |
| `zftl_on_world_click` | `(hit, button, mods)` | 3D world click not consumed by HUD panels |
| `zftl_on_marquee_select` | `(rect, uid_list)` | Marquee box selection completed |
| `zftl_on_unit_spawned` | `(unit_handle)` | New RTS-managed unit or squad spawned |
| `zftl_on_unit_destroyed` | `(unit_handle, killer_id)` | Unit or squad eliminated |
| `zftl_on_before_order_issued` | `(order_ctx)` | Mutable hook: set `order_ctx.cancel = true` or modify `dest_lvid` / `mode` |
| `zftl_on_order_issued` | `(order_ctx)` | Order accepted and dispatched to `zftl_ai_scheme` |
| `zftl_on_order_completed` | `(order_ctx, status)` | Order finished (`"done"` \| `"failed"` \| `"cancelled"`) |
| `zftl_on_resource_changed` | `(faction, res, delta, total, reason)` | Faction ledger transaction occurred |
| `zftl_on_worker_task_completed` | `(unit_handle, task, payload)` | Worker finished gather, hunt, build, or trade task |
| `zftl_on_trade_executed` | `(faction, trade_id, payload)` | Trader exchange executed |
| `zftl_on_territory_capture_started` | `(zone_id, faction_id)` | Territory capture begun |
| `zftl_on_territory_captured` | `(zone_id, new_faction, old_faction)` | Territory ownership changed |
| `zftl_on_building_placed` | `(building_handle)` | Structure foundation placed |
| `zftl_on_building_completed` | `(building_handle)` | Structure construction finished |
| `zftl_on_building_destroyed` | `(building_handle, killer_id)` | Structure destroyed |
| `zftl_on_diplomacy_changed` | `(faction_a, faction_b, relation)` | Faction relation updated |
| `zftl_on_mutant_wave_spawned` | `(wave_ctx)` | Global mutant threat wave spawned |
| `zftl_on_ui_render` | `(ui_wnd)` | Per-frame hook while `CUIScriptWnd` RTS HUD is visible |

### Programmatic Registration API (`zftl_on_register_content`)

Inside your `zftl_on_register_content(registry)` handler you can call:

- `registry.register_faction(id, table)`
- `registry.register_unit(id, table)`
- `registry.register_building(id, table)`
- `registry.register_tech(id, table)`
- `registry.register_resource(id, table)`
- `registry.register_map_zone(level_name, zone_id, table)`

### Mandatory LuaJIT / X-Ray Safety Rules

- **Lua 5.1 only:** Never use `goto`, `//`, `table.pack`, or Lua 5.3 bitwise operators (`&`, `|`, `~`). Use `math.floor(a / b)` and `bit.*`.
- **Never store `game_object` userdata:** Store numeric `se_obj.id` / `squad_id` and re-resolve via `level.object_by_id(id)` or `alife_object(id)` with nil and `alive()` checks.
- **Validate AI-Mesh vertices:** Always check `lvid ~= nil and lvid < 4294967295` before issuing movement or spawning.
- **Logging:** Use `zftl_events.log(module_name, fmt, ...)` instead of raw `printf` (Anomaly's `printf` only expands `%s`).

See the complete working example in [`addon_custom_ability_lua/`](addon_custom_ability_lua/gamedata/scripts/zftl_addon_flare_strike.script).

---

## 3. Adding Custom Maps (`zftl_map_<level>.ltx` & `SIMBOARD` Fallback)

Zone Frontline resolves map data via `zftl_registry.get_map_config(level_name)`:

1. **Authored Map Config (Recommended):** Place `gamedata/configs/zftl/maps/zftl_map_<level_name>.ltx` (for example `zftl_map_l02_garbage.ltx` or `zftl_map_l07_military.ltx`).
2. **`SIMBOARD` Auto-Discovery Fallback:** If no `zftl_map_<level>.ltx` exists for the loaded level, `zftl_registry.autodiscover_map_config(level_name)` automatically iterates `SIMBOARD.smarts_by_names`, filters smart terrains belonging to `level_name`, computes camera bounds (`bounds_min` / `bounds_max` / `default_cam_pos`), and generates a strategic zone + 3 default building sockets (`hq`/`trader_post`, `barracks`/`workshop`, `watchtower`) for every smart terrain on the map.

### Map Config Schema (`[zftl_map_<level>]`)

```ini
[zftl_map_l02_garbage]
bounds_min          = -260, -20, -300
bounds_max          =  280,  90,  340
default_cam_pos     =  -85,  45,   15
faction_starts      = stalker:zone_gar_depot, bandit:zone_gar_flea
zones               = zone_gar_depot, zone_gar_flea, ...
nodes               = node_gar_salvage, node_gar_hunting, node_gar_anomaly
```

- **Zone Sections (`[zone_*]`):** Define `display_name`, `smart_terrain`, `center`, `capture_radius`, `income_rubles`, `income_supplies`, `income_food`, and `sockets`. At runtime `zftl_registry` queries `SIMBOARD.smarts_by_names[smart_terrain].position` and falls back to `center` if offline.
- **Socket Sections (`[sock_*]`):** Define `offset` (relative to parent zone center), `dir`, and `allowed_types` (`hq`, `barracks`, `workshop`, `trader_post`, `watchtower`).
- **Node Sections (`[node_*]`):** Define `display_name`, `smart_terrain`, `node_type` (`salvage` | `hunting_ground` | `anomaly_field`), and `center`.

See the complete 5-zone Garbage example in [`addon_custom_map/`](addon_custom_map/gamedata/configs/zftl/maps/zftl_map_l02_garbage.ltx).
