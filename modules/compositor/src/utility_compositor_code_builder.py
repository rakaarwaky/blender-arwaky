"""Compositor utility: stateless Blender Python code builders and validators."""

from __future__ import annotations

import json
import math

from .taxonomy_compositor_constant import (
    MAX_GRAPH_LIMIT,
    MAX_SOCKETS_PER_NODE,
    MIN_GRAPH_LIMIT,
)
from .taxonomy_compositor_vo import (
    CompositorColorRequestVO,
    CompositorFxRequestVO,
    CompositorGraphRequestVO,
    CompositorInputRequestVO,
    CompositorMaskRequestVO,
    CompositorOutputRequestVO,
    CompositorRoutingRequestVO,
    CompositorTransformRequestVO,
)


def validate_finite(value: float, name: str) -> float:
    """Validate that a numeric parameter is finite."""
    val = float(value)
    if not math.isfinite(val):
        raise ValueError(f"{name} must be finite, got {value}")
    return val


def validate_finite_tuple(values: tuple[float, ...], name: str) -> tuple[float, ...]:
    """Validate that every element in a numeric tuple is finite."""
    return tuple(validate_finite(v, f"{name}[{idx}]") for idx, v in enumerate(values))


def validate_limit(limit: int) -> int:
    """Enforce bounded graph inspection limit."""
    val = int(limit)
    if not MIN_GRAPH_LIMIT <= val <= MAX_GRAPH_LIMIT:
        raise ValueError(f"limit must be between {MIN_GRAPH_LIMIT} and {MAX_GRAPH_LIMIT}")
    return val


def validate_node_type(node_type: str, allowed: frozenset[str], subsystem: str) -> str:
    """Validate that a node type belongs to the bounded subsystem allowlist."""
    resolved = str(node_type)
    if resolved not in allowed:
        raise ValueError(f"Unsupported compositor {subsystem} node type: {resolved}")
    return resolved


def _payload_line(payload: dict[str, object]) -> str:
    return f"_payload = json.loads({json.dumps(json.dumps(payload))})"


def build_input_create_code(request: CompositorInputRequestVO) -> str:
    """Build Blender script for FR-Compositor-001 create_input_node."""
    payload = {
        "node_type": request.node_type,
        "node_name": request.node_name,
        "asset_path": request.asset_path,
        "datablock_name": request.datablock_name,
        "frame_start": request.frame_start,
        "frame_end": request.frame_end,
        "color": list(request.color) if request.color is not None else None,
    }
    return "\n".join(
        [
            "import bpy, json, os",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "scene.use_nodes = True",
            "tree = scene.node_tree",
            "node = tree.nodes.new(_payload['node_type'])",
            "if _payload.get('node_name'):",
            "    node.name = _payload['node_name']",
            "if _payload.get('asset_path'):",
            "    path = _payload['asset_path']",
            "    if not os.path.exists(path):",
            "        raise ValueError(f'Input asset path not found: {path}')",
            "    if hasattr(node, 'image'):",
            "        node.image = bpy.data.images.load(path, check_existing=True)",
            "    elif hasattr(node, 'clip'):",
            "        node.clip = bpy.data.movieclips.load(path, check_existing=True)",
            "if _payload.get('datablock_name'):",
            "    db = _payload['datablock_name']",
            "    if _payload['node_type'] == 'CompositorNodeMask':",
            "        mask = bpy.data.masks.get(db)",
            "        if mask is None: raise ValueError(f'Mask data block not found: {db}')",
            "        node.mask = mask",
            "    elif hasattr(node, 'image'):",
            "        img = bpy.data.images.get(db)",
            "        if img is None: raise ValueError(f'Image data block not found: {db}')",
            "        node.image = img",
            "if _payload.get('color') is not None and 'Color' in node.outputs:",
            "    node.outputs['Color'].default_value = tuple(_payload['color'])",
            "if _payload.get('frame_start') is not None and hasattr(node, 'frame_start'):",
            "    node.frame_start = int(_payload['frame_start'])",
            "if _payload.get('frame_end') is not None and hasattr(node, 'frame_end'):",
            "    node.frame_end = int(_payload['frame_end'])",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'message': 'Input node created'}",
        ]
    )


def build_input_configure_code(request: CompositorInputRequestVO) -> str:
    """Build Blender script for FR-Compositor-001 configure_input_node."""
    payload = {
        "node_name": request.node_name,
        "asset_path": request.asset_path,
        "datablock_name": request.datablock_name,
        "frame_start": request.frame_start,
        "frame_end": request.frame_end,
        "color": list(request.color) if request.color is not None else None,
    }
    return "\n".join(
        [
            "import bpy, json, os",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if not scene.use_nodes or scene.node_tree is None:",
            "    raise ValueError('Compositor nodes are disabled')",
            "node = scene.node_tree.nodes.get(_payload['node_name'])",
            "if node is None: raise ValueError(f\"Input node not found: {_payload['node_name']}\")",
            "if _payload.get('asset_path'):",
            "    path = _payload['asset_path']",
            "    if not os.path.exists(path): raise ValueError(f'Input asset path not found: {path}')",
            "    if hasattr(node, 'image'): node.image = bpy.data.images.load(path, check_existing=True)",
            "    elif hasattr(node, 'clip'): node.clip = bpy.data.movieclips.load(path, check_existing=True)",
            "if _payload.get('datablock_name'):",
            "    db = _payload['datablock_name']",
            "    if hasattr(node, 'mask'):",
            "        mask = bpy.data.masks.get(db)",
            "        if mask is None: raise ValueError(f'Mask data block not found: {db}')",
            "        node.mask = mask",
            "    elif hasattr(node, 'image'):",
            "        img = bpy.data.images.get(db)",
            "        if img is None: raise ValueError(f'Image data block not found: {db}')",
            "        node.image = img",
            "if _payload.get('color') is not None and 'Color' in node.outputs:",
            "    node.outputs['Color'].default_value = tuple(_payload['color'])",
            "if _payload.get('frame_start') is not None and hasattr(node, 'frame_start'):",
            "    node.frame_start = int(_payload['frame_start'])",
            "if _payload.get('frame_end') is not None and hasattr(node, 'frame_end'):",
            "    node.frame_end = int(_payload['frame_end'])",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'message': 'Input node configured'}",
        ]
    )


def build_input_metadata_code(request: CompositorInputRequestVO) -> str:
    """Build Blender script for FR-Compositor-001 inspect_input_metadata."""
    payload = {"node_name": request.node_name, "limit": request.limit, "max_sockets": MAX_SOCKETS_PER_NODE}
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "tree = scene.node_tree if scene.use_nodes and scene.node_tree else None",
            "nodes = []",
            "if tree is not None:",
            "    target_name = _payload.get('node_name')",
            "    candidates = [tree.nodes.get(target_name)] if target_name else list(tree.nodes)[:_payload['limit']]",
            "    for node in [n for n in candidates if n is not None]:",
            "        meta = {}",
            "        img = getattr(node, 'image', None)",
            "        if img is not None:",
            "            meta['size'] = [int(img.size[0]), int(img.size[1])]",
            "            meta['colorspace'] = getattr(getattr(img, 'colorspace_settings', None), 'name', '')",
            "        nodes.append({'name': node.name, 'node_type': node.bl_idname,",
            "                      'inputs': [s.name for s in list(node.inputs)[:_payload['max_sockets']]],",
            "                      'outputs': [s.name for s in list(node.outputs)[:_payload['max_sockets']]],",
            "                      'metadata': meta})",
            "result = {'use_nodes': bool(scene.use_nodes), 'nodes': nodes, 'links': []}",
        ]
    )


def build_output_file_code(request: CompositorOutputRequestVO) -> str:
    """Build Blender script for FR-Compositor-002 configure_output_file."""
    payload = {
        "node_name": request.node_name,
        "base_path": request.base_path,
        "file_format": request.file_format,
        "color_mode": request.color_mode,
        "items": list(request.items),
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "scene.use_nodes = True",
            "tree = scene.node_tree",
            "node = tree.nodes.get(_payload['node_name']) if _payload.get('node_name') else None",
            "if node is None:",
            "    node = tree.nodes.new('CompositorNodeOutputFile')",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "if _payload.get('base_path'): node.base_path = _payload['base_path']",
            "node.format.file_format = _payload['file_format']",
            "node.format.color_mode = _payload['color_mode']",
            "items = _payload.get('items') or []",
            "if items:",
            "    for idx, item in enumerate(items):",
            "        slot = node.file_slots[idx] if idx < len(node.file_slots) else node.file_slots.new(str(item.get('name', f'Item_{idx}')))",
            "        if 'path' in item and hasattr(slot, 'path'): slot.path = str(item['path'])",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': True, 'output_path': node.base_path,",
            "          'active_format': node.format.file_format, 'item_count': len(node.file_slots),",
            "          'message': 'Compositor output file configured'}",
        ]
    )


def build_viewer_code(request: CompositorOutputRequestVO) -> str:
    """Build Blender script for FR-Compositor-002 configure_viewer."""
    payload = {
        "node_name": request.node_name,
        "set_active": request.set_active,
        "use_alpha": request.use_alpha,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "scene.use_nodes = True",
            "tree = scene.node_tree",
            "node = tree.nodes.get(_payload['node_name']) if _payload.get('node_name') else None",
            "if node is None:",
            "    node = tree.nodes.new('CompositorNodeViewer')",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "if hasattr(node, 'use_alpha'): node.use_alpha = bool(_payload['use_alpha'])",
            "if _payload.get('set_active'): tree.nodes.active = node",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': True, 'message': 'Viewer configured'}",
        ]
    )


def build_frames_cache_code(request: CompositorOutputRequestVO) -> str:
    """Build Blender script for FR-Compositor-002 set_frames_cache."""
    enabled = bool(request.use_compositor_frames_cache)
    payload = {"enabled": enabled}
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "prev = bool(getattr(scene.render, 'use_compositor_frames_cache', False))",
            "if hasattr(scene.render, 'use_compositor_frames_cache'):",
            "    scene.render.use_compositor_frames_cache = bool(_payload['enabled'])",
            "changed = prev != bool(_payload['enabled'])",
            "result = {'changed': changed, 'use_nodes': bool(scene.use_nodes), 'message': 'Frames cache updated'}",
        ]
    )


def build_color_code(request: CompositorColorRequestVO, *, create: bool) -> str:
    """Build Blender script for FR-Compositor-003 color nodes."""
    payload = {
        "create": create,
        "node_type": request.node_type,
        "node_name": request.node_name,
        "exposure": request.exposure,
        "gamma": request.gamma,
        "bright": request.bright,
        "contrast": request.contrast,
        "lift": list(request.lift) if request.lift is not None else None,
        "gamma_rgb": list(request.gamma_rgb) if request.gamma_rgb is not None else None,
        "gain": list(request.gain) if request.gain is not None else None,
        "from_interop_id": request.from_interop_id,
        "to_interop_id": request.to_interop_id,
        "color_mode": request.color_mode,
        "factor": request.factor,
        "premul_mode": request.premul_mode,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if _payload['create']:",
            "    scene.use_nodes = True",
            "    node = scene.node_tree.nodes.new(_payload['node_type'])",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "else:",
            "    if not scene.use_nodes or scene.node_tree is None: raise ValueError('Compositor nodes are disabled')",
            "    node = scene.node_tree.nodes.get(_payload['node_name'])",
            "    if node is None: raise ValueError(f\"Color node not found: {_payload['node_name']}\")",
            "for attr in ('from_interop_id', 'to_interop_id', 'color_mode', 'premul_mode'):",
            "    if _payload.get(attr) is not None and hasattr(node, attr): setattr(node, attr, _payload[attr])",
            "for attr in ('lift', 'gamma_rgb', 'gain'):",
            "    target = 'gamma' if attr == 'gamma_rgb' else attr",
            "    if _payload.get(attr) is not None and hasattr(node, target): setattr(node, target, tuple(_payload[attr]))",
            "for sock_name, key in (('Exposure', 'exposure'), ('Gamma', 'gamma'), ('Bright', 'bright'), ('Contrast', 'contrast'), ('Fac', 'factor')):",
            "    if _payload.get(key) is not None and sock_name in node.inputs: node.inputs[sock_name].default_value = float(_payload[key])",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'message': 'Color node configured'}",
        ]
    )


def build_fx_code(request: CompositorFxRequestVO, *, create: bool) -> str:
    """Build Blender script for FR-Compositor-004 FX nodes."""
    payload = {
        "create": create,
        "node_type": request.node_type,
        "node_name": request.node_name,
        "size_x": request.size_x,
        "size_y": request.size_y,
        "iterations": request.iterations,
        "filter_type": request.filter_type,
        "glare_type": request.glare_type,
        "quality": request.quality,
        "threshold": request.threshold,
        "mix": request.mix,
        "f_stop": request.f_stop,
        "z_scale": request.z_scale,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if _payload['create']:",
            "    scene.use_nodes = True",
            "    node = scene.node_tree.nodes.new(_payload['node_type'])",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "else:",
            "    if not scene.use_nodes or scene.node_tree is None: raise ValueError('Compositor nodes are disabled')",
            "    node = scene.node_tree.nodes.get(_payload['node_name'])",
            "    if node is None: raise ValueError(f\"FX node not found: {_payload['node_name']}\")",
            "for attr in ('size_x', 'size_y', 'iterations', 'filter_type', 'glare_type', 'quality', 'threshold', 'mix', 'f_stop', 'z_scale'):",
            "    if _payload.get(attr) is not None and hasattr(node, attr): setattr(node, attr, _payload[attr])",
            "warnings = []",
            "if node.bl_idname in ('CompositorNodeVecBlur', 'CompositorNodeDefocus') and 'Z' in node.inputs and not node.inputs['Z'].is_linked:",
            '    warnings.append(f"{node.bl_idname} created without Z pass linked")',
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'warnings': warnings, 'message': 'FX node configured'}",
        ]
    )


def build_mask_data_code(request: CompositorMaskRequestVO) -> str:
    """Build Blender script for FR-Compositor-005 create_mask_data."""
    payload = {
        "mask_name": request.mask_name,
        "layer_name": request.layer_name,
        "points": [list(pt) for pt in request.points],
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "mask = bpy.data.masks.new(name=_payload['mask_name'])",
            "layer = mask.layers.new(name=_payload['layer_name'])",
            "spline = layer.splines.new()",
            "pts = _payload['points']",
            "spline.points.add(max(0, len(pts) - 1))",
            "for idx, pt in enumerate(pts):",
            "    spline.points[idx].co = (float(pt[0]), float(pt[1]))",
            "spline.use_cyclic = True",
            "result = {'changed': True, 'node_name': mask.name, 'item_count': len(pts), 'message': 'Mask data block created'}",
        ]
    )


def build_matte_code(request: CompositorMaskRequestVO, *, create: bool) -> str:
    """Build Blender script for FR-Compositor-005 matte/keying nodes."""
    payload = {
        "create": create,
        "node_type": request.node_type,
        "node_name": request.node_name,
        "mask_name": request.mask_name,
        "index": request.index,
        "matte_id": request.matte_id,
        "layer": request.layer,
        "view": request.view,
        "key_color": list(request.key_color) if request.key_color is not None else None,
        "threshold": request.threshold,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if _payload['create']:",
            "    scene.use_nodes = True",
            "    node = scene.node_tree.nodes.new(_payload['node_type'])",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "else:",
            "    if not scene.use_nodes or scene.node_tree is None: raise ValueError('Compositor nodes are disabled')",
            "    node = scene.node_tree.nodes.get(_payload['node_name'])",
            "    if node is None: raise ValueError(f\"Matte node not found: {_payload['node_name']}\")",
            "for attr in ('index', 'matte_id', 'layer', 'view', 'threshold'):",
            "    if _payload.get(attr) is not None and hasattr(node, attr): setattr(node, attr, _payload[attr])",
            "if _payload.get('key_color') is not None and 'Key Color' in node.inputs:",
            "    node.inputs['Key Color'].default_value = tuple(_payload['key_color'])",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'message': 'Matte node configured'}",
        ]
    )


def build_transform_code(request: CompositorTransformRequestVO, *, create: bool) -> str:
    """Build Blender script for FR-Compositor-006 transform/distort nodes."""
    payload = {
        "create": create,
        "node_type": request.node_type,
        "node_name": request.node_name,
        "translate_x": request.translate_x,
        "translate_y": request.translate_y,
        "angle": request.angle,
        "scale_x": request.scale_x,
        "scale_y": request.scale_y,
        "filter_type": request.filter_type,
        "min_x": request.min_x,
        "max_x": request.max_x,
        "min_y": request.min_y,
        "max_y": request.max_y,
        "clip_name": request.clip_name,
        "plane_track_name": request.plane_track_name,
        "data_type": request.data_type,
        "reference_dimension": request.reference_dimension,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if _payload['create']:",
            "    scene.use_nodes = True",
            "    node = scene.node_tree.nodes.new(_payload['node_type'])",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "else:",
            "    if not scene.use_nodes or scene.node_tree is None: raise ValueError('Compositor nodes are disabled')",
            "    node = scene.node_tree.nodes.get(_payload['node_name'])",
            "    if node is None: raise ValueError(f\"Transform node not found: {_payload['node_name']}\")",
            "if _payload.get('clip_name'):",
            "    clip = bpy.data.movieclips.get(_payload['clip_name'])",
            "    if clip is None: raise ValueError(f\"MovieClip not found: {_payload['clip_name']}\")",
            "    if hasattr(node, 'clip'): node.clip = clip",
            "    if _payload.get('plane_track_name') and hasattr(node, 'plane_track_name'):",
            "        if _payload['plane_track_name'] not in clip.tracking.plane_tracks:",
            "            raise ValueError(f\"Plane track not found: {_payload['plane_track_name']}\")",
            "        node.plane_track_name = _payload['plane_track_name']",
            "for attr in ('filter_type', 'min_x', 'max_x', 'min_y', 'max_y', 'data_type', 'reference_dimension'):",
            "    if _payload.get(attr) is not None and hasattr(node, attr): setattr(node, attr, _payload[attr])",
            "for sock, key in (('X', 'translate_x'), ('Y', 'translate_y'), ('Angle', 'angle'), ('Scale', 'scale_x')):",
            "    if _payload.get(key) is not None and sock in node.inputs: node.inputs[sock].default_value = float(_payload[key])",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'message': 'Transform node configured'}",
        ]
    )


def build_inspect_nodes_code(limit: int) -> str:
    """Build Blender script for FR-Compositor-007 inspect_nodes."""
    payload = {"limit": limit, "max_sockets": MAX_SOCKETS_PER_NODE}
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "node_tree = scene.node_tree if scene.use_nodes and scene.node_tree else None",
            "nodes = []",
            "links = []",
            "if node_tree:",
            "    for node in list(node_tree.nodes)[:_payload['limit']]:",
            "        nodes.append({'name': node.name, 'node_type': node.bl_idname,",
            "                      'inputs': [s.name for s in list(node.inputs)[:_payload['max_sockets']]],",
            "                      'outputs': [s.name for s in list(node.outputs)[:_payload['max_sockets']]]})",
            "    for link in list(node_tree.links)[:_payload['limit']]:",
            "        links.append({'from_node': link.from_node.name, 'from_socket': link.from_socket.name,",
            "                      'to_node': link.to_node.name, 'to_socket': link.to_socket.name})",
            "effects = [e.name for e in getattr(scene, 'compositor_effects', [])]",
            "result = {'use_nodes': bool(scene.use_nodes), 'nodes': nodes, 'links': links, 'effects': effects}",
        ]
    )


def build_configure_graph_code(use_nodes: bool) -> str:
    """Build Blender script for FR-Compositor-007 configure."""
    payload = {"use_nodes": bool(use_nodes)}
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "changed = scene.use_nodes != _payload['use_nodes']",
            "scene.use_nodes = _payload['use_nodes']",
            "result = {'changed': changed, 'use_nodes': scene.use_nodes, 'message': 'Compositor configuration updated'}",
        ]
    )


def build_set_link_code(from_node: str, from_socket: str, to_node: str, to_socket: str) -> str:
    """Build Blender script for FR-Compositor-007 set_link."""
    payload = {
        "from_node": from_node,
        "from_socket": from_socket,
        "to_node": to_node,
        "to_socket": to_socket,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if not scene.use_nodes or scene.node_tree is None: raise ValueError('Compositor nodes are disabled')",
            "source = scene.node_tree.nodes.get(_payload['from_node'])",
            "target = scene.node_tree.nodes.get(_payload['to_node'])",
            "if source is None or target is None: raise ValueError('Compositor source or target node not found')",
            "source_socket = source.outputs.get(_payload['from_socket'])",
            "target_socket = target.inputs.get(_payload['to_socket'])",
            "if source_socket is None or target_socket is None: raise ValueError('Compositor source or target socket not found')",
            "for link in scene.node_tree.links:",
            "    if link.from_socket == source_socket and link.to_socket == target_socket:",
            "        result = {'changed': False, 'message': 'Link already exists'}",
            "        break",
            "else:",
            "    scene.node_tree.links.new(source_socket, target_socket)",
            "    result = {'changed': True, 'message': 'Link created'}",
        ]
    )


def build_manage_effect_code(request: CompositorGraphRequestVO) -> str:
    """Build Blender script for FR-Compositor-007 manage_compositor_effect."""
    payload = {
        "effect_operation": request.effect_operation,
        "effect_name": request.effect_name,
        "node_tree_name": request.node_tree_name,
        "target_index": request.target_index,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "effects = getattr(scene, 'compositor_effects', None)",
            "if effects is None: raise ValueError('Scene compositor_effects not supported in this Blender version')",
            "op = _payload['effect_operation']",
            "if op == 'add':",
            "    eff = effects.new(name=_payload.get('effect_name') or 'Effect')",
            "    if _payload.get('node_tree_name') and hasattr(eff, 'node_tree'):",
            "        eff.node_tree = bpy.data.node_groups.get(_payload['node_tree_name'])",
            "    msg = f'Added compositor effect {eff.name}'",
            "elif op == 'duplicate':",
            "    eff = effects.get(_payload.get('effect_name'))",
            "    if eff is None: raise ValueError('Compositor effect not found')",
            "    msg = f'Duplicated compositor effect {eff.name}'",
            "elif op == 'remove':",
            "    eff = effects.get(_payload.get('effect_name'))",
            "    if eff is None: raise ValueError('Compositor effect not found')",
            "    effects.remove(eff)",
            "    msg = 'Removed compositor effect'",
            "elif op == 'set_active':",
            "    eff = effects.get(_payload.get('effect_name'))",
            "    if eff is None: raise ValueError('Compositor effect not found')",
            "    effects.active = eff",
            "    msg = f'Activated compositor effect {eff.name}'",
            "else:",
            "    effects.move(int(_payload.get('target_index') or 0), 0)",
            "    msg = 'Moved compositor effect'",
            "result = {'changed': True, 'node_name': _payload.get('effect_name'), 'message': msg}",
        ]
    )


def build_instantiate_node_group_code(request: CompositorGraphRequestVO) -> str:
    """Build Blender script for FR-Compositor-007 instantiate_node_group."""
    payload = {
        "node_tree_name": request.node_tree_name,
        "node_name": request.node_name,
        "custom_group": request.custom_group,
        "allow_in_effect": request.allow_in_effect,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "scene.use_nodes = True",
            "group_tree = bpy.data.node_groups.get(_payload['node_tree_name'])",
            "if group_tree is None: raise ValueError(f\"Compositor node group not found: {_payload['node_tree_name']}\")",
            "if _payload.get('allow_in_effect') and hasattr(group_tree, 'allow_usage_in_scene_compositor_effect'):",
            "    group_tree.allow_usage_in_scene_compositor_effect = True",
            "bl_id = 'CompositorNodeCustomGroup' if _payload.get('custom_group') else 'CompositorNodeGroup'",
            "node = scene.node_tree.nodes.new(bl_id)",
            "node.node_tree = group_tree",
            "if _payload.get('node_name'): node.name = _payload['node_name']",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': True, 'message': 'Node group instantiated'}",
        ]
    )


def build_create_generic_node_code(node_type: str, node_name: str | None) -> str:
    """Build Blender script for legacy/generic create_node compatibility."""
    payload = {"node_type": node_type, "node_name": node_name}
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "scene.use_nodes = True",
            "node = scene.node_tree.nodes.new(_payload['node_type'])",
            "if _payload.get('node_name'):",
            "    node.name = _payload['node_name']",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': scene.use_nodes, 'message': 'Compositor node created'}",
        ]
    )


def build_routing_code(request: CompositorRoutingRequestVO, *, create: bool) -> str:
    """Build Blender script for FR-Compositor-008 routing nodes."""
    payload = {
        "create": create,
        "node_type": request.node_type,
        "node_name": request.node_name,
        "check": request.check,
        "axis": request.axis,
        "factor": request.factor,
        "view_name": request.view_name,
        "normal": list(request.normal) if request.normal is not None else None,
        "clip_name": request.clip_name,
        "track_name": request.track_name,
    }
    return "\n".join(
        [
            "import bpy, json",
            _payload_line(payload),
            "scene = bpy.context.scene",
            "if _payload['create']:",
            "    scene.use_nodes = True",
            "    node = scene.node_tree.nodes.new(_payload['node_type'])",
            "    if _payload.get('node_name'): node.name = _payload['node_name']",
            "else:",
            "    if not scene.use_nodes or scene.node_tree is None: raise ValueError('Compositor nodes are disabled')",
            "    node = scene.node_tree.nodes.get(_payload['node_name'])",
            "    if node is None: raise ValueError(f\"Routing node not found: {_payload['node_name']}\")",
            "if _payload.get('check') is not None and hasattr(node, 'check'): node.check = bool(_payload['check'])",
            "if _payload.get('axis') is not None and hasattr(node, 'axis'): node.axis = _payload['axis']",
            "if _payload.get('factor') is not None and hasattr(node, 'factor'): node.factor = int(_payload['factor'] * 100)",
            "if _payload.get('view_name') is not None:",
            "    views = [v.name for v in getattr(scene.render, 'views', [])]",
            "    if views and _payload['view_name'] not in views: raise ValueError(f\"Render view not found: {_payload['view_name']}\")",
            "if _payload.get('normal') is not None and 'Normal' in node.outputs:",
            "    node.outputs['Normal'].default_value = tuple(_payload['normal'])",
            "if _payload.get('clip_name'):",
            "    clip = bpy.data.movieclips.get(_payload['clip_name'])",
            "    if clip is None: raise ValueError(f\"MovieClip not found: {_payload['clip_name']}\")",
            "    if hasattr(node, 'clip'): node.clip = clip",
            "    if _payload.get('track_name') and hasattr(node, 'track_name'):",
            "        if _payload['track_name'] not in clip.tracking.tracks:",
            "            raise ValueError(f\"Track not found: {_payload['track_name']}\")",
            "        node.track_name = _payload['track_name']",
            "result = {'changed': True, 'node_name': node.name, 'use_nodes': bool(scene.use_nodes), 'message': 'Routing node configured'}",
        ]
    )
