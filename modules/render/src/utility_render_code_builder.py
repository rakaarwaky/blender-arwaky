"""Render utility: Blender code builders.

Stateless technical functions that generate Blender Python code.
"""

from __future__ import annotations

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_render_vo import (
    BakeVO,
    CameraConfigVO,
    ColorManagementVO,
    FreestyleVO,
    HdriConfigVO,
    RenderSceneVO,
    RenderSettingsVO,
    ViewLayerVO,
    ViewportCaptureVO,
)


def build_viewport_capture_code(request: ViewportCaptureVO) -> PythonCode:
    """Build viewport capture code."""
    output_path = str(request.output_path)
    image_format = str(request.image_format).upper()

    lines = [
        "import bpy",
        "import json",
        "",
        f"output_path = {output_path!r}",
        f"image_format = {image_format!r}",
        "",
        "scene = bpy.context.scene",
        "scene.render.filepath = output_path",
        "scene.render.image_settings.file_format = image_format",
        "",
        "bpy.ops.render.render(write_still=True)",
        "",
        "result = {",
        "    'artifact_path': bpy.path.abspath(scene.render.filepath),",
        "    'width': int(scene.render.resolution_x),",
        "    'height': int(scene.render.resolution_y),",
        "    'format': image_format",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_scene_render_code(request: RenderSceneVO) -> PythonCode:
    """Build scene render code."""
    output_path = str(request.output_path)
    engine = str(request.render_engine).upper()
    resolution_x = int(request.resolution_x)
    resolution_y = int(request.resolution_y)
    samples = int(request.samples)
    use_denoising = bool(request.use_denoising)

    lines = [
        "import bpy",
        "import json",
        "import time",
        "",
        f"output_path = {output_path!r}",
        f"engine = {engine!r}",
        f"resolution_x = {resolution_x!r}",
        f"resolution_y = {resolution_y!r}",
        f"samples = {samples!r}",
        f"use_denoising = {use_denoising!r}",
        "",
        "scene = bpy.context.scene",
        "start_time = time.perf_counter()",
        "",
        "scene.render.filepath = output_path",
        "scene.render.resolution_x = resolution_x",
        "scene.render.resolution_y = resolution_y",
        "",
        "if engine == 'CYCLES':",
        "    scene.render.engine = 'CYCLES'",
        "    scene.cycles.samples = samples",
        "    scene.cycles.use_denoising = use_denoising",
        "elif engine == 'BLENDER_EEVEE':",
        "    scene.render.engine = 'BLENDER_EEVEE'",
        "    if hasattr(scene, 'eevee'):",
        "        scene.eevee.taa_render_samples = samples",
        "else:",
        "    scene.render.engine = 'CYCLES'",
        "    scene.cycles.samples = samples",
        "    scene.cycles.use_denoising = use_denoising",
        "",
        "bpy.ops.render.render(write_still=True)",
        "",
        "render_time = round(time.perf_counter() - start_time, 3)",
        "actual_engine = scene.render.engine",
        "denoising_applied = bool(use_denoising and actual_engine == 'CYCLES')",
        "",
        "result = {",
        "    'artifact_path': bpy.path.abspath(scene.render.filepath),",
        "    'width': int(scene.render.resolution_x),",
        "    'height': int(scene.render.resolution_y),",
        "    'render_time': render_time,",
        "    'engine_used': actual_engine,",
        "    'denoising_applied': denoising_applied",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_camera_config_code(request: CameraConfigVO) -> PythonCode:
    """Build camera configuration code."""
    camera_name = str(request.camera_ref or "Camera")
    focal_length = float(request.focal_length)
    sensor_fit = str(request.sensor_fit).upper()
    set_active = bool(request.set_active)
    create_if_missing = bool(request.create_if_missing)
    use_dof = bool(request.depth_of_field_enabled)
    focus_distance = float(request.focus_distance or 0.0)
    aperture = float(request.aperture)

    lines = [
        "import bpy",
        "import json",
        "",
        f"camera_name = {camera_name!r}",
        f"focal_length = {focal_length!r}",
        f"sensor_fit = {sensor_fit!r}",
        f"set_active = {set_active!r}",
        f"create_if_missing = {create_if_missing!r}",
        f"use_dof = {use_dof!r}",
        f"focus_distance = {focus_distance!r}",
        f"aperture = {aperture!r}",
        "",
        "scene = bpy.context.scene",
        "camera = bpy.data.objects.get(camera_name)",
        "",
        "if camera is None and create_if_missing:",
        "    bpy.ops.object.camera_add()",
        "    camera = bpy.context.active_object",
        "    camera.name = camera_name",
        "",
        "if camera is not None and camera.type == 'CAMERA':",
        "    camera.data.lens = focal_length",
        "    camera.data.sensor_fit = sensor_fit",
        "    camera.data.dof.use_dof = use_dof",
        "    if use_dof:",
        "        camera.data.dof.focus_distance = focus_distance",
        "        camera.data.dof.aperture_fstop = aperture",
        "    if set_active:",
        "        scene.camera = camera",
        "",
        "active_status = bool(camera is not None and scene.camera == camera)",
        "",
        "result = {",
        "    'camera_reference': camera.name if camera else '',",
        "    'final_focal_length': float(camera.data.lens) if camera and camera.type == 'CAMERA' else focal_length,",
        "    'active_status': active_status,",
        "    'depth_of_field_applied': bool(camera.data.dof.use_dof) if camera and camera.type == 'CAMERA' else False",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_hdri_config_code(request: HdriConfigVO) -> PythonCode:
    """Build HDRI configuration code."""
    hdri_path = str(request.hdri_path)
    strength = float(request.strength)
    rotation = float(request.rotation)
    background_visible = bool(request.background_visible)

    lines = [
        "import bpy",
        "import json",
        "",
        f"hdri_path = {hdri_path!r}",
        f"strength = {strength!r}",
        f"rotation = {rotation!r}",
        f"background_visible = {background_visible!r}",
        "",
        "scene = bpy.context.scene",
        "world = scene.world",
        "",
        "if world is None:",
        "    world = bpy.data.worlds.new('World')",
        "    scene.world = world",
        "",
        "world.use_nodes = True",
        "tree = world.node_tree",
        "nodes = tree.nodes",
        "links = tree.links",
        "",
        "output_node = nodes.get('World Output')",
        "if output_node is None:",
        "    output_node = nodes.new('ShaderNodeOutputWorld')",
        "    output_node.name = 'World Output'",
        "",
        "background_node = nodes.get('Background')",
        "if background_node is None:",
        "    background_node = nodes.new('ShaderNodeBackground')",
        "    background_node.name = 'Background'",
        "",
        "environment_node = nodes.get('Environment Texture')",
        "if environment_node is None:",
        "    environment_node = nodes.new('ShaderNodeTexEnvironment')",
        "    environment_node.name = 'Environment Texture'",
        "",
        "mapping_node = nodes.get('Mapping')",
        "if mapping_node is None:",
        "    mapping_node = nodes.new('ShaderNodeMapping')",
        "    mapping_node.name = 'Mapping'",
        "",
        "texcoord_node = nodes.get('Texture Coordinate')",
        "if texcoord_node is None:",
        "    texcoord_node = nodes.new('ShaderNodeTexCoord')",
        "    texcoord_node.name = 'Texture Coordinate'",
        "",
        "environment_node.image = bpy.data.images.load(hdri_path)",
        "mapping_node.inputs['Rotation'].default_value[2] = rotation",
        "background_node.inputs['Strength'].default_value = strength",
        "",
        "links.new(texcoord_node.outputs['Generated'], mapping_node.inputs['Vector'])",
        "links.new(mapping_node.outputs['Vector'], environment_node.inputs['Vector'])",
        "links.new(environment_node.outputs['Color'], background_node.inputs['Color'])",
        "links.new(background_node.outputs['Background'], output_node.inputs['Surface'])",
        "",
        "if hasattr(world, 'cycles_visibility'):",
        "    world.cycles_visibility.camera = background_visible",
        "",
        "result = {",
        "    'environment_ref': world.name,",
        "    'applied_strength': strength,",
        "    'applied_rotation': rotation",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_render_settings_code(request: RenderSettingsVO) -> PythonCode:
    """Build render settings configuration code."""
    engine = str(request.engine).upper()
    resolution_x = int(request.resolution_x)
    resolution_y = int(request.resolution_y)
    resolution_percentage = int(request.resolution_percentage)
    file_format = str(request.file_format).upper()
    quality = int(request.quality)
    color_mode = str(request.color_mode).upper()
    ffmpeg_format = request.ffmpeg_format
    ffmpeg_video_codec = request.ffmpeg_video_codec
    ffmpeg_audio_codec = request.ffmpeg_audio_codec
    gopsize = request.gopsize
    constant_rate_factor = request.constant_rate_factor
    use_raytracing = request.use_raytracing
    use_shadows = request.use_shadows
    taa_samples = request.taa_samples
    taa_render_samples = request.taa_render_samples
    use_stereo_3d = bool(request.use_stereo_3d)
    stereo_display_mode = request.stereo_display_mode
    cycles_preset = request.cycles_preset
    samples = int(request.samples) if request.samples is not None else None
    use_transparent = request.use_transparent
    preset_normalized = bool(request.preset_normalized)

    lines = [
        "import bpy",
        "import json",
        "",
        f"engine = {engine!r}",
        f"resolution_x = {resolution_x!r}",
        f"resolution_y = {resolution_y!r}",
        f"resolution_percentage = {resolution_percentage!r}",
        f"file_format = {file_format!r}",
        f"quality = {quality!r}",
        f"color_mode = {color_mode!r}",
        f"ffmpeg_format = {ffmpeg_format!r}",
        f"ffmpeg_video_codec = {ffmpeg_video_codec!r}",
        f"ffmpeg_audio_codec = {ffmpeg_audio_codec!r}",
        f"gopsize = {gopsize!r}",
        f"constant_rate_factor = {constant_rate_factor!r}",
        f"use_raytracing = {use_raytracing!r}",
        f"use_shadows = {use_shadows!r}",
        f"taa_samples = {taa_samples!r}",
        f"taa_render_samples = {taa_render_samples!r}",
        f"use_stereo_3d = {use_stereo_3d!r}",
        f"stereo_display_mode = {stereo_display_mode!r}",
        f"cycles_preset = {cycles_preset!r}",
        f"samples = {samples!r}",
        f"use_transparent = {use_transparent!r}",
        f"preset_normalized = {preset_normalized!r}",
        "",
        "scene = bpy.context.scene",
        "scene.render.engine = engine",
        "scene.render.resolution_x = resolution_x",
        "scene.render.resolution_y = resolution_y",
        "scene.render.resolution_percentage = resolution_percentage",
        "scene.render.image_settings.file_format = file_format",
        "if file_format != 'FFMPEG':",
        "    scene.render.image_settings.quality = quality",
        "scene.render.image_settings.color_mode = color_mode",
        "",
        "if use_transparent is not None:",
        "    scene.render.film_transparent = bool(use_transparent)",
        "if cycles_preset is not None and engine == 'CYCLES' and hasattr(scene, 'cycles'):",
        "    _cycles_presets = {",
        "        'Default': {'samples': 128, 'max_bounces': 12, 'diffuse_bounces': 4, 'glossy_bounces': 4},",
        "        'Final': {'samples': 256, 'max_bounces': 12, 'diffuse_bounces': 4, 'glossy_bounces': 4},",
        "        'Preview': {'samples': 32, 'max_bounces': 4, 'diffuse_bounces': 2, 'glossy_bounces': 2},",
        "        'Fast': {'samples': 16, 'max_bounces': 4, 'diffuse_bounces': 1, 'glossy_bounces': 1},",
        "        'High': {'samples': 512, 'max_bounces': 16, 'diffuse_bounces': 6, 'glossy_bounces': 6},",
        "    }",
        "    _preset_cfg = _cycles_presets.get(cycles_preset, _cycles_presets['Default'])",
        "    for _k, _v in _preset_cfg.items():",
        "        if hasattr(scene.cycles, _k):",
        "            setattr(scene.cycles, _k, _v)",
        "if samples is not None and engine == 'CYCLES' and hasattr(scene, 'cycles'):",
        "    scene.cycles.samples = samples",
        "if ffmpeg_format is not None and hasattr(scene.render, 'ffmpeg'):",
        "    scene.render.ffmpeg.format = ffmpeg_format",
        "    if ffmpeg_video_codec is not None:",
        "        scene.render.ffmpeg.codec = ffmpeg_video_codec",
        "    if ffmpeg_audio_codec is not None:",
        "        scene.render.ffmpeg.audio_codec = ffmpeg_audio_codec",
        "    if gopsize is not None:",
        "        scene.render.ffmpeg.gopsize = int(gopsize)",
        "    if constant_rate_factor is not None:",
        "        scene.render.ffmpeg.constant_rate_factor = constant_rate_factor",
        "if hasattr(scene, 'eevee'):",
        "    if use_raytracing is not None and hasattr(scene.eevee, 'use_raytracing'):",
        "        scene.eevee.use_raytracing = bool(use_raytracing)",
        "    if use_shadows is not None and hasattr(scene.eevee, 'use_shadows'):",
        "        scene.eevee.use_shadows = bool(use_shadows)",
        "    if taa_samples is not None:",
        "        scene.eevee.taa_samples = int(taa_samples)",
        "    if taa_render_samples is not None:",
        "        scene.eevee.taa_render_samples = int(taa_render_samples)",
        "if hasattr(scene.render, 'use_multiview'):",
        "    scene.render.use_multiview = use_stereo_3d",
        "if stereo_display_mode is not None and hasattr(scene.render, 'stereo_3d_display'):",
        "    scene.render.stereo_3d_display.display_mode = stereo_display_mode",
        "",
        "result = {",
        "    'applied_resolution_x': int(scene.render.resolution_x),",
        "    'applied_resolution_y': int(scene.render.resolution_y),",
        "    'applied_format': str(scene.render.image_settings.file_format),",
        "    'preset_normalized': preset_normalized",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_view_layer_code(request: ViewLayerVO) -> PythonCode:
    """Build view layer configuration code."""
    layer_name = str(request.view_layer_name)
    passes = list(request.passes)
    exposure = float(request.exposure)
    look = request.look
    use_raytraced_shadows = request.use_raytraced_shadows
    use_raytraced_motion_blur = request.use_raytraced_motion_blur
    use_fast_gi = request.use_fast_gi
    fast_gi_mode = request.fast_gi_mode
    light_sampling_mode = request.light_sampling_mode

    lines = [
        "import bpy",
        "import json",
        "",
        f"layer_name = {layer_name!r}",
        f"passes = {passes!r}",
        f"exposure = {exposure!r}",
        f"look = {look!r}",
        f"use_raytraced_shadows = {use_raytraced_shadows!r}",
        f"use_raytraced_motion_blur = {use_raytraced_motion_blur!r}",
        f"use_fast_gi = {use_fast_gi!r}",
        f"fast_gi_mode = {fast_gi_mode!r}",
        f"light_sampling_mode = {light_sampling_mode!r}",
        "",
        "scene = bpy.context.scene",
        "vl = scene.view_layers.get(layer_name)",
        "if vl is None:",
        "    vl = scene.view_layers.new(name=layer_name)",
        "",
        "applied_passes = []",
        "_pass_attr_map = {",
        "    'COMBINED': 'use_pass_combined',",
        "    'AO': 'use_pass_ambient_occlusion',",
        "    'POSITION': 'use_pass_position',",
        "    'NORMAL': 'use_pass_normal',",
        "    'VECTOR': 'use_pass_vector',",
        "    'MIST': 'use_pass_mist',",
        "    'OBJECT_INDEX': 'use_pass_object_index',",
        "    'MATERIAL_INDEX': 'use_pass_material_index',",
        "    'EMIT': 'use_pass_emission',",
        "    'Z': 'use_pass_z',",
        "}",
        "for pass_name in passes:",
        "    attr = _pass_attr_map.get(pass_name, f'use_pass_{pass_name.lower()}')",
        "    if hasattr(vl, attr):",
        "        setattr(vl, attr, True)",
        "        applied_passes.append(pass_name)",
        "",
        "if hasattr(vl, 'eevee'):",
        "    if use_raytraced_shadows is not None and hasattr(vl.eevee, 'use_raytraced_shadows'):",
        "        vl.eevee.use_raytraced_shadows = bool(use_raytraced_shadows)",
        "    if use_raytraced_motion_blur is not None and hasattr(vl.eevee, 'use_raytraced_motion_blur'):",
        "        vl.eevee.use_raytraced_motion_blur = bool(use_raytraced_motion_blur)",
        "    if use_fast_gi is not None and hasattr(vl.eevee, 'use_fast_gi'):",
        "        vl.eevee.use_fast_gi = bool(use_fast_gi)",
        "    if fast_gi_mode is not None and hasattr(vl.eevee, 'fast_gi_mode'):",
        "        vl.eevee.fast_gi_mode = fast_gi_mode",
        "    if light_sampling_mode is not None and hasattr(vl.eevee, 'light_sampling_mode'):",
        "        vl.eevee.light_sampling_mode = light_sampling_mode",
        "",
        "# Blender ViewLayer has no per-layer view_settings; exposure/look apply scene-wide.",
        "scene.view_settings.exposure = exposure",
        "if look is not None:",
        "    scene.view_settings.look = look",
        "",
        "result = {",
        "    'resolved_layer_ref': vl.name,",
        "    'applied_passes': applied_passes",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_color_management_code(request: ColorManagementVO) -> PythonCode:
    """Build color management configuration code."""
    view_transform = str(request.view_transform)
    look = request.look
    display_device = str(request.display_device)
    sequencer_colorspace = request.sequencer_colorspace

    lines = [
        "import bpy",
        "import json",
        "",
        f"view_transform = {view_transform!r}",
        f"look = {look!r}",
        f"display_device = {display_device!r}",
        f"sequencer_colorspace = {sequencer_colorspace!r}",
        "",
        "scene = bpy.context.scene",
        "scene.display_settings.display_device = display_device",
        "scene.view_settings.view_transform = view_transform",
        "if look is not None:",
        "    scene.view_settings.look = look",
        "if sequencer_colorspace is not None:",
        "    scene.sequencer_colorspace_settings.name = sequencer_colorspace",
        "",
        "result = {",
        "    'applied_view_transform': str(scene.view_settings.view_transform),",
        "    'applied_look': scene.view_settings.look if look is not None else None",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_bake_code(request: BakeVO) -> PythonCode:
    """Build texture bake code."""
    target_objects = list(request.target_objects)
    bake_type = str(request.bake_type).upper()
    margin = int(request.margin)
    image_name = str(request.image_name)
    image_resolution_x = int(request.image_resolution_x)
    image_resolution_y = int(request.image_resolution_y)
    color_mode = str(request.color_mode).upper()
    use_selected_to_active = bool(request.use_selected_to_active)

    lines = [
        "import bpy",
        "import json",
        "",
        f"target_objects = {target_objects!r}",
        f"bake_type = {bake_type!r}",
        f"margin = {margin!r}",
        f"image_name = {image_name!r}",
        f"image_resolution_x = {image_resolution_x!r}",
        f"image_resolution_y = {image_resolution_y!r}",
        f"color_mode = {color_mode!r}",
        f"use_selected_to_active = {use_selected_to_active!r}",
        "",
        "scene = bpy.context.scene",
        "bpy.ops.object.select_all(action='DESELECT')",
        "for obj_name in target_objects:",
        "    obj = bpy.data.objects.get(obj_name)",
        "    if obj is not None:",
        "        obj.select_set(True)",
        "        bpy.context.view_layer.objects.active = obj",
        "",
        "img = bpy.data.images.get(image_name) if image_name else None",
        "if img is None and image_name:",
        "    img = bpy.data.images.new(",
        "        image_name,",
        "        width=image_resolution_x,",
        "        height=image_resolution_y,",
        "        float_buffer=(color_mode in ('FLOAT', '16BIT')),",
        "    )",
        "",
        "if img is not None:",
        "    if not img.filepath_raw:",
        "        img.filepath_raw = f'//{img.name}.png'",
        "    for obj_name in target_objects:",
        "        obj = bpy.data.objects.get(obj_name)",
        "        if obj is not None and getattr(obj, 'active_material', None) and obj.active_material.use_nodes:",
        "            nt = obj.active_material.node_tree",
        "            tex_node = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == img), None)",
        "            if tex_node is None:",
        "                tex_node = nt.nodes.new('ShaderNodeTexImage')",
        "                tex_node.image = img",
        "            nt.nodes.active = tex_node",
        "",
        "scene.render.bake.margin = margin",
        "scene.render.bake.use_selected_to_active = use_selected_to_active",
        "bpy.ops.object.bake(type=bake_type)",
        "if img is not None:",
        "    img.update()",
        "    try:",
        "        img.save()",
        "    except Exception as e:",
        "        print(json.dumps({'bake_save_error': str(e)}))",
        "",
        "result = {",
        "    'baked_image_ref': img.name if img is not None else image_name",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))


def build_freestyle_code(request: FreestyleVO) -> PythonCode:
    """Build Freestyle configuration code."""
    layer_name = str(request.view_layer_name)
    use_freestyle = bool(request.use_freestyle)
    modules = [str(m).upper() for m in request.modules]
    line_width = float(request.line_width)
    color = tuple(float(c) for c in request.color)
    stroke_length = float(request.stroke_length)
    module_visibility = float(request.module_visibility)

    lines = [
        "import bpy",
        "import json",
        "",
        f"layer_name = {layer_name!r}",
        f"use_freestyle = {use_freestyle!r}",
        f"modules = {modules!r}",
        f"line_width = {line_width!r}",
        f"color = {color!r}",
        f"stroke_length = {stroke_length!r}",
        f"module_visibility = {module_visibility!r}",
        "",
        "_module_attr_map = {",
        "    'LINES': 'select_edge_mark',",
        "    'CREASE': 'select_crease',",
        "    'CONTOUR': 'select_contour',",
        "    'MATERIAL_BOUNDARY': 'select_material_boundary',",
        "    'RIDGES_AND_VALLEYS': 'select_ridge_valley',",
        "    'EXTERNAL_CONTOUR': 'select_external_contour',",
        "    'EVERY_EDGE': 'select_edge_mark',",
        "}",
        "",
        "scene = bpy.context.scene",
        "vl = scene.view_layers.get(layer_name)",
        "applied_modules = []",
        "if vl is not None:",
        "    vl.use_freestyle = use_freestyle",
        "    if hasattr(vl, 'freestyle_settings'):",
        "        if not vl.freestyle_settings.linesets:",
        "            vl.freestyle_settings.linesets.new('LineSet')",
        "        ls = vl.freestyle_settings.linesets[0]",
        "        ls.linestyle.thickness = line_width",
        "        ls.linestyle.color = color[:3]",
        "        if hasattr(ls.linestyle, 'alpha'):",
        "            ls.linestyle.alpha = color[3] * (module_visibility / 100.0)",
        "        if stroke_length > 0.0:",
        "            if hasattr(ls.linestyle, 'use_length_min'):",
        "                ls.linestyle.use_length_min = True",
        "            if hasattr(ls.linestyle, 'length_min'):",
        "                ls.linestyle.length_min = stroke_length",
        "        for mod in modules:",
        "            attr = _module_attr_map.get(mod)",
        "            if attr and hasattr(ls, attr):",
        "                setattr(ls, attr, True)",
        "                applied_modules.append(mod)",
        "",
        "result = {",
        "    'view_layer_found': vl is not None,",
        "    'applied_modules': applied_modules,",
        "}",
        "",
        "print(json.dumps(result))",
    ]

    return PythonCode("\n".join(lines))
