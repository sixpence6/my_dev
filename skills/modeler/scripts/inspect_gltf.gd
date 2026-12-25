extends SceneTree

var nodes := []
var meshes := []
var animations := []
var skeletons := []
var color_checks := []
var bounds := AABB()
var has_vertices := false
var invalid_vertices := false
var triangles := 0

func xyz(v: Vector3) -> Array:
    return [v.x, v.y, v.z]

func inspect(node: Node, path: String, parent_transform: Transform3D) -> void:
    var world := parent_transform
    if node is Node3D:
        var local: Transform3D = node.transform
        world = parent_transform * local
        nodes.append({"path": path, "origin": xyz(local.origin),
            "basis": [xyz(local.basis.x), xyz(local.basis.y), xyz(local.basis.z)]})
    var mesh: Mesh
    if node is MeshInstance3D:
        mesh = node.mesh
    elif node is ImporterMeshInstance3D and node.mesh != null:
        mesh = node.mesh.get_mesh()
    if mesh != null:
        var count := 0
        var materials := []
        for i in mesh.get_surface_count():
            var material: Material = mesh.surface_get_material(i)
            if node is MeshInstance3D:
                material = node.get_active_material(i)
            materials.append(material.resource_name if material != null else null)
            var arrays := mesh.surface_get_arrays(i)
            if arrays[Mesh.ARRAY_COLOR] != null and material is BaseMaterial3D:
                color_checks.append({"path": path, "surface": i,
                    "vertex_color_as_albedo": material.vertex_color_use_as_albedo})
            var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
            for vertex in vertices:
                var point := world * vertex
                if not point.is_finite():
                    invalid_vertices = true
                    continue
                bounds = bounds.expand(point) if has_vertices else AABB(point, Vector3.ZERO)
                has_vertices = true
            var indices = arrays[Mesh.ARRAY_INDEX]
            var n: int = indices.size() if indices != null else vertices.size()
            match mesh.surface_get_primitive_type(i):
                Mesh.PRIMITIVE_TRIANGLES:
                    count += floori(n / 3.0)
                Mesh.PRIMITIVE_TRIANGLE_STRIP:
                    count += maxi(0, n - 2)
        triangles += count
        meshes.append({"path": path, "triangles": count, "materials": materials,
            "blend_shapes": mesh.get_blend_shape_count()})
    if node is Skeleton3D:
        var names := []
        for i in node.get_bone_count():
            names.append(node.get_bone_name(i))
        skeletons.append({"path": path, "bones": names})
    if node is AnimationPlayer:
        animations.append_array(node.get_animation_list())
    for child in node.get_children():
        inspect(child, path + "/" + str(child.name), world)

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() != 1 or not args[0].is_absolute_path() or not FileAccess.file_exists(args[0]):
        printerr("Expected an absolute path to one glTF or GLB file.")
        quit(2)
        return
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    state.handle_binary_image_mode = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
    var error := doc.append_from_file(args[0], state)
    if error != OK:
        printerr("Import failed: ", error_string(error))
        quit(1)
        return
    var scene := doc.generate_scene(state)
    if scene == null:
        printerr("No scene generated.")
        quit(1)
        return
    inspect(scene, str(scene.name), Transform3D.IDENTITY)
    scene.free()
    if triangles <= 0 or not has_vertices or invalid_vertices or not bounds.is_finite():
        printerr("No triangles or invalid bounds.")
        quit(1)
        return
    print(JSON.stringify({"asset": args[0], "nodes": nodes, "instances": meshes.size(),
        "triangles": triangles, "min": xyz(bounds.position), "size": xyz(bounds.size),
        "meshes": meshes, "skeletons": skeletons, "animations": animations, "color_checks": color_checks}))
    quit(0)
