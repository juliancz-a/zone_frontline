"""
Zone Frontline — 1-Click Blender OGF Prop Prepper (Blender 4.x/5.x + io_scene_xray 2.47+)
-----------------------------------------------------------------------------------------
HOW TO USE:
1. Open Blender's 'Scripting' tab -> click 'Open' -> select this file.
2. In the 3D Viewport, select all mesh pieces of ONE building (wherever it sits in the scene—
   no need to move it to 0,0,0!).
3. Click the 'Run Script' (Play) button.

WHAT IT DOES AUTOMATICALLY:
- Computes the building's exact bottom-center in world space.
- Strips extra lightmap UVs ('lmap*') and empty material slots.
- Sets X-Ray material shaders to 'models\\model' (keeps 'models\\transparent' if already set).
- Creates a 1-bone Dynamic Armature at the building's bottom-center, parents all meshes to it,
  and assigns all vertices to 'Bone'.
- Sets Exportable = True, Mass = 500.0, Shape = Box, and auto-fits the Box collision shape
  to the building's exact bounding box.
- Selects the new Armature so you can immediately File -> Export -> X-Ray game object (.ogf)
  (or select multiple Armatures to batch-export them all at once!).
"""

import math
import struct
import sys

try:
    import bpy
    from mathutils import Matrix, Vector
    HAS_BPY = True
except ImportError:
    bpy = None
    Matrix = None
    Vector = None
    HAS_BPY = False

# --- Configurable defaults ---
DEFAULT_MASS = 500.0
DEFAULT_BONE_MTL = "default_object"
DEFAULT_SHADER = "models\\model"
DEFAULT_CSHADER = "default"
DEFAULT_GAMEMTL = "default"
BONE_NAME = "Bone"


def pad_ogf_bounds(ogf_path, min_half_xz=8.0, min_y=-2.0, max_y=11.0, min_radius=12.5):
    """Pad an exported OGF's root header bbox & bsphere so steep RTS camera angles / HOM never cull it."""
    with open(ogf_path, "rb") as f:
        data = bytearray(f.read())

    pos = 0
    while pos + 8 <= len(data):
        cid, csz = struct.unpack_from("<II", data, pos)
        cid_clean = cid & 0x7FFFFFFF
        if cid_clean == 1 and csz >= 44:
            bbox = list(struct.unpack_from("<6f", data, pos + 12))
            bbox[0] = min(bbox[0], -float(min_half_xz))
            bbox[1] = min(bbox[1], float(min_y))
            bbox[2] = min(bbox[2], -float(min_half_xz))
            bbox[3] = max(bbox[3], float(min_half_xz))
            bbox[4] = max(bbox[4], float(max_y))
            bbox[5] = max(bbox[5], float(min_half_xz))

            cx = (bbox[0] + bbox[3]) * 0.5
            cy = (bbox[1] + bbox[4]) * 0.5
            cz = (bbox[2] + bbox[5]) * 0.5
            hx = (bbox[3] - bbox[0]) * 0.5
            hy = (bbox[4] - bbox[1]) * 0.5
            hz = (bbox[5] - bbox[2]) * 0.5
            box_rad = math.sqrt(hx * hx + hy * hy + hz * hz)
            rad = max(float(min_radius), box_rad)

            struct.pack_into("<6f", data, pos + 12, *bbox)
            struct.pack_into("<4f", data, pos + 36, cx, cy, cz, rad)
            with open(ogf_path, "wb") as f:
                f.write(data)
            return bbox, (cx, cy, cz, rad)
        pos += 8 + csz
    raise RuntimeError(f"OGF header chunk not found in {ogf_path}")


def prep_selected_for_ogf():
    ctx = bpy.context
    if ctx.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    meshes = [o for o in ctx.selected_objects if o.type == 'MESH']
    if not meshes:
        raise RuntimeError("Select at least one MESH object belonging to your building first!")

    active = ctx.active_object if (ctx.active_object in meshes) else meshes[0]
    base_name = active.name.split('.')[0]

    # 1. Compute combined world-space bounding box of all selected meshes
    min_co = Vector((float('inf'), float('inf'), float('inf')))
    max_co = Vector((float('-inf'), float('-inf'), float('-inf')))
    for obj in meshes:
        for corner in obj.bound_box:
            w = obj.matrix_world @ Vector(corner)
            min_co.x = min(min_co.x, w.x)
            min_co.y = min(min_co.y, w.y)
            min_co.z = min(min_co.z, w.z)
            max_co.x = max(max_co.x, w.x)
            max_co.y = max(max_co.y, w.y)
            max_co.z = max(max_co.z, w.z)

    # Bottom-center of the building in world space
    bottom_center = Vector((
        (min_co.x + max_co.x) * 0.5,
        (min_co.y + max_co.y) * 0.5,
        min_co.z,
    ))
    box_center_local = Vector((0.0, 0.0, (max_co.z - min_co.z) * 0.5))
    box_half_size = Vector((
        max((max_co.x - min_co.x) * 0.5, 0.05),
        max((max_co.y - min_co.y) * 0.5, 0.05),
        max((max_co.z - min_co.z) * 0.5, 0.05),
    ))

    # 2. Clean UVs & X-Ray materials on all selected meshes
    for obj in meshes:
        mesh = obj.data

        # Strip secondary lightmap UVs (e.g., 'lmap') if more than 1 UV exists
        if len(mesh.uv_layers) > 1:
            to_remove = [uv for uv in mesh.uv_layers if 'lmap' in uv.name.lower()]
            for uv in to_remove:
                if len(mesh.uv_layers) > 1:
                    mesh.uv_layers.remove(uv)

        # Remove empty material slots
        for idx in range(len(obj.material_slots) - 1, -1, -1):
            if obj.material_slots[idx].material is None:
                obj.active_material_index = idx
                ctx.view_layer.objects.active = obj
                bpy.ops.object.material_slot_remove()

        # Fix X-Ray material shaders for dynamic OGF
        for slot in obj.material_slots:
            mat = slot.material
            if mat and hasattr(mat, "xray"):
                if not mat.xray.eshader.startswith("models\\"):
                    mat.xray.eshader = DEFAULT_SHADER
                mat.xray.cshader = DEFAULT_CSHADER
                if not mat.xray.gamemtl:
                    mat.xray.gamemtl = DEFAULT_GAMEMTL

    # 3. Move selected meshes so building bottom-center sits at WORLD (0, 0, 0)
    # (io_scene_xray exports child mesh vertices in world space, so Armature MUST be at 0,0,0!)
    for obj in meshes:
        obj.location -= bottom_center
    ctx.view_layer.update()

    # Put this building into its own Collection so multiple buildings stay organized at (0, 0, 0)
    bldg_col = bpy.data.collections.get(base_name) or bpy.data.collections.new(base_name)
    if bldg_col.name not in ctx.scene.collection.children:
        ctx.scene.collection.children.link(bldg_col)

    # Create 1-bone Armature at World Origin (0, 0, 0)
    arm_data = bpy.data.armatures.new(f"{base_name}_armature")
    arm_obj = bpy.data.objects.new(base_name, arm_data)
    arm_obj.location = Vector((0.0, 0.0, 0.0))
    bldg_col.objects.link(arm_obj)

    bpy.ops.object.select_all(action='DESELECT')
    arm_obj.select_set(True)
    ctx.view_layer.objects.active = arm_obj

    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones.new(BONE_NAME)
    eb.head = Vector((0.0, 0.0, 0.0))
    eb.tail = Vector((0.0, 0.0, 1.0))
    bpy.ops.object.mode_set(mode='OBJECT')

    # Configure X-Ray Object properties on Armature (Root + Dynamic)
    if hasattr(arm_obj, "xray"):
        arm_obj.xray.isroot = True
        arm_obj.xray.flags = 0x01  # Dynamic
    if hasattr(arm_data, "xray") and hasattr(arm_data.xray, "display_bone_shapes"):
        arm_data.xray.display_bone_shapes = True

    # 4. Parent each mesh to Armature at (0, 0, 0), move into building Collection & assign verts
    ctx.view_layer.update()
    for obj in meshes:
        world_mat = obj.matrix_world.copy()
        obj.parent = arm_obj
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_world = world_mat
        for old_col in list(obj.users_collection):
            if old_col != bldg_col:
                old_col.objects.unlink(obj)
        if bldg_col not in obj.users_collection:
            bldg_col.objects.link(obj)
        if hasattr(obj, "xray"):
            obj.xray.isroot = False

        # Clean any old Armature modifiers, add fresh one
        for mod in list(obj.modifiers):
            if mod.type == 'ARMATURE':
                obj.modifiers.remove(mod)
        mod = obj.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = arm_obj

        # Assign 100% of vertices to the root bone vertex group
        vg = obj.vertex_groups.get(BONE_NAME) or obj.vertex_groups.new(name=BONE_NAME)
        all_verts = [v.index for v in obj.data.vertices]
        if all_verts:
            vg.add(all_verts, 1.0, 'REPLACE')

    # 5. Configure X-Ray Bone physics + auto-fit Box collision shape
    ctx.view_layer.update()
    bone = arm_data.bones[BONE_NAME]
    pose_bone = arm_obj.pose.bones[BONE_NAME]
    if hasattr(bone, "xray"):
        bone.xray.exportable = True
        bone.xray.gamemtl = DEFAULT_BONE_MTL
        bone.xray.mass.value = DEFAULT_MASS

        xsh = bone.xray.shape
        xsh.type = '1'  # Box
        xsh.flags = 0x05  # NoPickable (0x1) | NoPhysics (0x4): RTS buildings never block AI/bullets/clicks
        xsh.set_curver()

        # Match io_scene_xray's exact apply_shape() matrix convention
        shape_matrix = (
            Matrix.Translation(box_center_local)
            @ Matrix.Diagonal((box_half_size.x, box_half_size.y, box_half_size.z, 1.0))
        )
        flip_z = Matrix.Scale(-1.0, 4, (0.0, 0.0, 1.0))
        mat = (pose_bone.matrix @ flip_z).inverted() @ shape_matrix @ flip_z

        xsh.box_trn = mat.to_translation().to_tuple()
        s = mat.to_scale()
        sx, sy, sz = max(abs(s.x), 1e-6), max(abs(s.y), 1e-6), max(abs(s.z), 1e-6)
        xsh.box_hsz = (sx, sy, sz)

        mrt = (mat @ Matrix.Diagonal((1.0 / sx, 1.0 / sy, 1.0 / sz, 1.0))).to_3x3().transposed()
        for r in range(3):
            xsh.box_rot[r * 3 : r * 3 + 3] = mrt[r].to_tuple()

    # Select only the ready-to-export Armature
    bpy.ops.object.select_all(action='DESELECT')
    arm_obj.select_set(True)
    ctx.view_layer.objects.active = arm_obj

    print(
        f"[ZFTL Prep] Ready to export '{arm_obj.name}' "
        f"({len(meshes)} mesh(es), box={tuple(round(v * 2, 2) for v in box_half_size)}m)"
    )


def pad_ogf_bounds(ogf_path, min_half_xz=8.0, min_y=-2.0, max_y=11.0, min_radius=12.5):
    """Pad an exported OGF's root header bbox & bsphere so steep RTS camera angles / HOM never cull it."""
    with open(ogf_path, "rb") as f:
        data = bytearray(f.read())

    pos = 0
    while pos + 8 <= len(data):
        cid, csz = struct.unpack_from("<II", data, pos)
        cid_clean = cid & 0x7FFFFFFF
        if cid_clean == 1 and csz >= 44:
            bbox = list(struct.unpack_from("<6f", data, pos + 12))
            bbox[0] = min(bbox[0], -float(min_half_xz))
            bbox[1] = min(bbox[1], float(min_y))
            bbox[2] = min(bbox[2], -float(min_half_xz))
            bbox[3] = max(bbox[3], float(min_half_xz))
            bbox[4] = max(bbox[4], float(max_y))
            bbox[5] = max(bbox[5], float(min_half_xz))

            cx = (bbox[0] + bbox[3]) * 0.5
            cy = (bbox[1] + bbox[4]) * 0.5
            cz = (bbox[2] + bbox[5]) * 0.5
            hx = (bbox[3] - bbox[0]) * 0.5
            hy = (bbox[4] - bbox[1]) * 0.5
            hz = (bbox[5] - bbox[2]) * 0.5
            box_rad = math.sqrt(hx * hx + hy * hy + hz * hz)
            rad = max(float(min_radius), box_rad)

            struct.pack_into("<6f", data, pos + 12, *bbox)
            struct.pack_into("<4f", data, pos + 36, cx, cy, cz, rad)
            with open(ogf_path, "wb") as f:
                f.write(data)
            return bbox, (cx, cy, cz, rad)
        pos += 8 + csz
    raise RuntimeError(f"OGF header chunk not found in {ogf_path}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--pad-bounds":
        for path in sys.argv[2:]:
            bbox, bsph = pad_ogf_bounds(path)
            print(f"[ZFTL OGF] Padded {path}: bbox={tuple(round(x, 2) for x in bbox)} bsphere={tuple(round(x, 2) for x in bsph)}")
    elif HAS_BPY:
        prep_selected_for_ogf()
    else:
        print("Usage inside Blender: Run Script. CLI usage: python blender_zftl_prep_ogf.py --pad-bounds <file.ogf> ...")

