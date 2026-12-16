# Zone Frontline — Engineering & Agent Guidelines (`docs/AGENT.md`)

This document defines the mandatory coding conventions, X-Ray Monolith rules, addon-compatibility constraints, and development workflow for all contributors and AI agents working on **Zone Frontline**.

---

## 1. Naming & Namespace Conventions

Everything in this repository uses the **`zftl_`** prefix to prevent symbol, config, and callback collisions with other S.T.A.L.K.E.R. Anomaly addons.

- **Script Modules:** `gamedata/scripts/zftl_<module>.script` (lowercase `snake_case`, e.g., `zftl_camera.script`).
- **Public Callbacks:** `zftl_on_<event>` (registered in `zftl_events.script` via `AddScriptCallback`, emitted via `SendScriptCallback`).
- **LTX Config Files:** `gamedata/configs/zftl/zftl_<domain>.ltx`, map configs in `gamedata/configs/zftl/maps/zftl_map_<level_name>.ltx`, root DLTX include in `gamedata/configs/mod_system_zftl.ltx`.
- **LTX Sections:** `[zftl_<type>_<name>]` (e.g., `[zftl_unit_loner_rifle_sq]`, `[zftl_bldg_barracks]`).
- **Localization Keys:** `st_zftl_<category>_<key>` inside `gamedata/configs/text/eng/st_zftl_ui.xml`.
- **Save-State Root Key:** `m_data.zftl_state` (single root namespace in Anomaly's `save_state` table).
- **Language:** All code, identifiers, comments, logs, and documentation must be written in **English**.
- **Log Prefix & Formatting:** Anomaly's global `printf()` uses `strformat`, which **only expands `%s`** (not `%d` or `%.2f`). Always format with `string.format(...)` first and pass a single `%s` to `printf`, e.g. `printf("%s", "[ZFTL][" .. module_name .. "] " .. string.format(fmt, ...))` (gated by a debug log level in `zftl_config` for verbose traces).

---

## 2. X-Ray LuaJIT GC64 Coding Rules

X-Ray Monolith runs **LuaJIT (Lua 5.1 semantics, GC64)** inside a real-time C++ game loop. Follow these rules strictly:

1. **Lua 5.1 Compatibility Only:**
   - Do **not** use Lua 5.2+ features (`goto`, `table.pack`, bitwise operators `& | ~`, `//` integer division). Use `bit.*` if bitwise ops are needed and `math.floor(a / b)` for integer division.
2. **Never Store `game_object` Userdata Across Ticks/Saves:**
   - C++ `game_object` userdata becomes invalid when an NPC goes offline, dies, or after save/load—causing silent bugs or hard CTDs.
   - Always store numeric **`se_obj.id` / `squad_id`**, and re-resolve live objects via `level.object_by_id(id)` or `alife_object(id)` with nil & `alive()` checks before use.
3. **Cache Hot-Path Globals & Avoid Per-Frame Allocations:**
   - Cache frequently called globals (`local level = level`, `local math_floor = math.floor`, `local vector = vector`) at file scope.
   - Avoid allocating temporary tables or `vector()` objects inside per-frame loops (`actor_on_update` / `zftl_on_ui_render`) when reusable scratch tables or scalar math suffice.
4. **Tiered Update Discipline:**
   - Put only camera smoothing, input, and ImGui rendering in per-frame callbacks.
   - Put raycast hover, order checks, and anchor tracking in the **100 ms** tick; worker/territory logic in **500 ms**; economy/AI director in **2000–5000 ms** ticks.
5. **Defensive Vector & Vertex Validation:**
   - Always validate `level_vertex_id` before issuing movement or spawning:
     ```lua
     local INVALID_LVID = 4294967295
     if not lvid or lvid >= INVALID_LVID then return nil end
     ```
   - Never assume a raycast hit returns a valid object or ground vertex; always check for `nil`.
   - **Plain `{x,y,z}` Tables vs. `Fvector`:** `vector():set(v)` throws `no matching overload for 'set'` if `v` is a plain Lua `{ x, y, z }` table instead of an `Fvector` userdata. Always construct via `vector():set(v.x, v.y, v.z)` when accepting coordinates from save-safe modules (`zftl_building`, `zftl_workers`, `zftl_territory`).
   - **Entity Guard Before `:alive()`:** Always check `(IsStalker(obj) or IsMonster(obj))` before calling `obj:alive()`, and guard `obj:set_dest_level_vertex_id` on mutants/invalid handles.
6. **UI Safety (`CUIScriptWnd` & `ImGui`):**
   - Player-facing RTS HUDs and 2D overlays live in `zftl_ui.script` (`CUIScriptWnd` + `ui_zftl_hud[_16].xml`, DXML-skinnable); keep `ImGui` (`zftl_debug_ui.script`) strictly for `-dbg` developer/editor tools.
   - Always check whether the cursor is over a HUD panel (`panel:IsCursorOverWindow()`) before forwarding clicks to the 3D world viewport.
   - Wrap any `ImGui` render passes in `pcall` and guarantee balanced `Begin`/`End` pairs.

---

## 3. Anomaly Addon Compatibility Rules (Critical)

Preserving out-of-the-box compatibility with the Anomaly ecosystem (MCM, BaS/TAZ weapon packs, GAMMA/EFP item lists, custom maps, SSS/shaders) is a core requirement:

1. **Zero Vanilla File Overrides:**
   - **Never** copy and edit vanilla `.script`, `.ltx`, or `.xml` files directly into `gamedata/`.
   - Use **DLTX** (`mod_*.ltx` with `![section]` / `@[section]` syntax) for config extensions and **DXML** for XML edits.
2. **Chained Monkeypatching Only (When No Callback Exists):**
   - Prefer `RegisterScriptCallback` over monkeypatching whenever possible.
   - If patching an existing Anomaly function is strictly required, **always save and chain the original function** and isolate the patch behind an active-mode guard:
     ```lua
     local orig_fn = some_module.target_fn
     some_module.target_fn = function(...)
         if zftl_core.is_active() then
             -- ZFTL-specific behavior
         end
         return orig_fn(...)
     end
     ```
3. **Weapon, Item & Economy Pack Agnosticism:**
   - Never hardcode assumptions that only vanilla weapon/item sections exist or that specific trader inventories match vanilla Anomaly.
   - Read unit loadouts, squad sections, and item definitions from `zftl_*.ltx` configs and validate section existence with `ini_sys:section_exist(sec)` before spawning.
4. **Optional MCM Dependency:**
   - `zftl_config.script` must read from `ui_mcm.get("zftl/...")` when `ui_mcm` is present, and fall back transparently to `gamedata/configs/zftl/zftl_settings.ltx` when MCM is not installed.
5. **No Invasive Post-Process / Shader Overrides:**
   - Render player-facing RTS HUDs, selection brackets, marquee boxes, task labels, and minimaps through native X-Ray `CUIScriptWnd` (`.xml` + `.dds`, DXML-skinnable) and dev tools through `ImGui`.
   - **Never overwrite vanilla shaders** (`models_model.s`, `deffer_*`, etc.). For 3D occluded unit silhouettes, use custom-prefixed shaders (`models_zftl_rim_*.s`, `zftl_rim.vs`, `zftl_rim_*.ps`) swapped dynamically per-object via Modded Exes `obj:set_shader` / `obj:reset_shader` (`zftl_rim.script`) strictly while occluded so SSS / Enhanced Shaders remain 100% untouched.
6. **Main Menu Injection, Prop Skeletons & Vanilla Save Isolation:**
   - **Main Menu Timing:** `axr_main.on_game_start()` does not execute at the Main Menu; register `main_menu_on_init` inside a `modxml_*.script`'s `on_xml_read()` callback (executed at Main Menu boot by `dxml_core.script`) when patching `ui_mm_faction_select.UINewGame` (`Main_Controls`, `Main_CallBacks`, `OnStartGame`).
   - **Vanilla Save Isolation (`fake_start`):** Anomaly triggers `save_state` during `fake_start` before level load. When RTS mode is inactive (`not is_active() and not is_rts_save()`), explicitly set `m_data.zftl_state = nil` so normal Anomaly saves never carry RTS state.
   - **Physics Prop Bones:** Never set `fixed_bones = link` on props inheriting from vanilla `dynamic_objects.ltx` (`box_wood_*`, `box_metall_*`, `bochka_*`, `ph_tent`, etc.) unless the target `.ogf` skeleton actually contains a `link` bone — otherwise `PhysicsShell.cpp:150` throws a hard `wrong fixed bone` crash.
   - **Callback Flag Conventions:** `on_try_respawn(self, flags)` uses `flags.disabled = true` (not `flags.ret_value`), whereas `actor_on_before_hit` and `actor_on_feeling_anomaly` use `flags.ret_value = false`.

---

## 4. X-Ray A-Life & Static AI-Mesh Rules

1. **Symmetric State Restoration:**
   - Any global engine state modified by `zftl_anchor.script` or `zftl_camera.script` (actor visibility, god mode, `switch_distance`, HUD flags, input locks) **must** be snapshotted on enter and cleanly restored on exit or before level transition.
2. **Respect Static AI-Mesh:**
   - Never place impassable solid physics objects across narrow doorways, bridges, or smart-terrain waypoints.
   - Major structures must use pre-validated socket coordinates + verified `rally_lvid` entries in `zftl_map_<level>.ltx`.
   - Free-placed defenses must pass `level_vertex_id` walkability, terrain slope, and clearance validation.
3. **Never Fight Vanilla Smart Terrains Blindly:**
   - Tag every Zone Frontline-managed squad/NPC with persistent metadata (`zftl_managed = true`) and drive movement through `zftl_ai_scheme.script` rather than issuing one-shot `set_dest_level_vertex_id` calls that get overwritten by `xr_motivator` on the next tick.

---

## 5. Module Boundaries & Architectural Discipline

- **Single Responsibility:** Each `zftl_<module>.script` owns one domain (see `docs/ARCHITECTURE.md`). Do not mix ImGui rendering into `zftl_orders.script`, or raycast math into `zftl_ui.script`.
- **Engine Bindings Stay in Adapters:** Direct calls to Modded Exes camera, raycast, ImGui, or actor-teleport APIs belong strictly inside `zftl_camera`, `zftl_raycast`, `zftl_ui`, and `zftl_anchor`.
- **Emit Events for Cross-Cutting Side Effects:** When state changes (unit selected, order issued, territory captured, resource changed), emit the corresponding `zftl_on_*` callback via `zftl_events.emit(...)` instead of hard-wiring circular dependencies between modules.
- **Load-Order Safe Callback Registration:** Register all `zftl_on_*` callbacks via `AddScriptCallback` at module load time inside `zftl_events.script` (not only inside `on_game_start()`) so alphabetically earlier addon scripts can safely call `RegisterScriptCallback` inside their own `on_game_start()`.
- **Non-Destructive GOAP Schemes:** Register `zftl_ai_scheme.script` via Anomaly's built-in `LoadScheme("zftl_ai_scheme", "zftl_order", modules.stype_stalker)` instead of editing `modules.script`.
- **Read-Only Reference Data:** The local `anomaly_data/` directory holds unpacked vanilla Anomaly scripts and Modded Exes binaries for reference only—never modify or ship files inside `anomaly_data/`.

---

## 6. Development, Debugging & Testing Workflow

1. **Environment:**
   - Mod directory mounted via **Mod Organizer 2 (MO2)** pointing to `RTS_Prototype/` (`gamedata/...`).
   - Always launch Anomaly with **`-dbg`** enabled during development.
2. **Phase 0 First:**
   - Never guess undocumented Modded Exes Lua signatures. Verify every engine binding against `STALKER-Anomaly-modded-exes_2026.11.27.zip` using `zftl_audit.script` and record verified signatures in `docs/ARCHITECTURE.md`.
3. **Incremental Verification:**
   - Implement one atomic task from `docs/ROADMAP.md` at a time.
   - After each change, check the Anomaly log (`appdata/logs/xray_<user>.log`) for Lua syntax errors, nil dereferences, or stack traces—zero warnings/errors before moving to the next task.
   - Test **save → quickload** whenever modifying persistent state in `zftl_core`, `zftl_units`, `zftl_economy`, `zftl_territory`, or `zftl_building`.
4. **Keep Docs Synchronized:**
   - Whenever a new `zftl_on_*` callback, `.ltx` schema field, or verified Modded Exes binding is added, update `docs/ARCHITECTURE.md` and check off completed items in `docs/ROADMAP.md`.

