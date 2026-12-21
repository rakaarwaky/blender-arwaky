"""VSE utility: stateless validation and Blender gateway code builders (FR-Vse-001..007)."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_vse_constant import (
    MAX_CHANNEL,
    MAX_FRAME,
    MIN_CHANNEL,
    MIN_FRAME,
)
from .taxonomy_vse_vo import (
    SequenceMutationVO,
    VseEffectRequestVO,
    VseProxyRequestVO,
    VseRetimingRequestVO,
    VseTextRequestVO,
    VseTimelineRequestVO,
)


def validate_limit(value: int) -> int:
    limit = int(value)
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    return limit


def validate_channel(value: int) -> int:
    channel = int(value)
    if not MIN_CHANNEL <= channel <= MAX_CHANNEL:
        raise ValueError("channel must be between 1 and 128")
    return channel


def validate_frame(value: int) -> int:
    frame = int(value)
    if not MIN_FRAME <= frame <= MAX_FRAME:
        raise ValueError("frame must be between -100000 and 100000")
    return frame


def validate_strip_name(value: str, label: str = "strip_name") -> str:
    name = str(value).strip()
    if not name or len(name) > 128:
        raise ValueError(f"{label} must be 1-128 characters")
    return name


def validate_rgba(
    color: tuple[float, float, float, float] | None, label: str
) -> tuple[float, float, float, float] | None:
    if color is None:
        return None
    if len(color) != 4:
        raise ValueError(f"{label} must have 4 RGBA components")
    r, g, b, a = (float(color[0]), float(color[1]), float(color[2]), float(color[3]))
    for component in (r, g, b, a):
        if not math.isfinite(component) or not 0.0 <= component <= 1.0:
            raise ValueError(f"{label} components must be between 0.0 and 1.0")
    return (r, g, b, a)


def validate_output_file_path(output_path: str, *, allowed_suffixes: tuple[str, ...] | None = None) -> str:
    raw = str(output_path).strip()
    if not raw:
        raise ValueError("output_path is required")
    candidate = Path(raw).expanduser()
    if ".." in candidate.parts:
        raise ValueError("output_path cannot contain parent traversal ('..')")
    if candidate.exists() and candidate.is_dir():
        raise ValueError("output_path must be a file path")
    if allowed_suffixes and candidate.suffix.lower() not in allowed_suffixes:
        raise ValueError(f"output_path must end with one of: {', '.join(allowed_suffixes)}")
    return raw


async def execute_gateway_code(code_executor: Any, code: str) -> Mapping[str, Any]:
    result = await code_executor.execute_blender_code(code)
    if not isinstance(result, Mapping):
        raise RuntimeError("Gateway returned a non-object VSE result")
    return result


def parse_mutation_result(
    result: Mapping[str, Any],
    *,
    default_strip_name: str | None = None,
    default_strip_type: str | None = None,
    default_message: str = "",
) -> SequenceMutationVO:
    raw_details = result.get("details")
    details = dict(raw_details) if isinstance(raw_details, Mapping) else {}
    return SequenceMutationVO(
        changed=bool(result.get("changed", True)),
        strip_name=str(result["strip_name"]) if result.get("strip_name") else default_strip_name,
        strip_type=str(result["strip_type"]) if result.get("strip_type") else default_strip_type,
        output_path=str(result["output_path"]) if result.get("output_path") else None,
        frame_start=int(result["frame_start"]) if result.get("frame_start") is not None else None,
        frame_end=int(result["frame_end"]) if result.get("frame_end") is not None else None,
        message=str(result.get("message", default_message)),
        details=details,
    )


def _replace_tokens(template: str, tokens: dict[str, object]) -> PythonCode:
    code = template
    for token, value in tokens.items():
        code = code.replace(token, json.dumps(value))
    return PythonCode(code)


# ─── FR-Vse-001: Strip & Channel ──────────────────────────────
def build_inspect_code(limit: int) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
strips = []
if editor:
    collection = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
    if collection:
        for strip in list(collection)[:__LIMIT__]:
            strips.append({
                "name": strip.name,
                "strip_type": strip.type,
                "channel": strip.channel,
                "frame_start": strip.frame_final_start,
                "frame_final": strip.frame_final_end,
                "filepath": getattr(strip, "filepath", None),
            })
result = {"sequence_present": editor is not None, "strips": strips}
""",
        {"__LIMIT__": limit},
    )


def build_create_strip_code(
    strip_type: str,
    name: str,
    filepath: str | None,
    channel: int,
    start: int,
    end: int | None,
    scene_name: str | None = None,
    mask_name: str | None = None,
) -> PythonCode:
    return _replace_tokens(
        """
import bpy
from pathlib import Path
scene = bpy.context.scene
editor = scene.sequence_editor_create()
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
if strips is None:
    raise RuntimeError("Blender sequence editor collection is unavailable")
strip_type = __STRIP_TYPE__
name = __STRIP_NAME__
filepath = __FILEPATH__
if strip_type == "COLOR":
    strip = strips.new_effect(name=name, type="COLOR", channel=__CHANNEL__, frame_start=__FRAME__, frame_end=__END__)
elif strip_type == "IMAGE":
    if not Path(filepath).is_file():
        raise FileNotFoundError(filepath)
    strip = strips.new_image(name=name, filepath=filepath, channel=__CHANNEL__, frame_start=__FRAME__)
    if __END__ is not None:
        strip.frame_final_end = __END__
elif strip_type == "MOVIE":
    if not Path(filepath).is_file():
        raise FileNotFoundError(filepath)
    strip = strips.new_movie(name=name, filepath=filepath, channel=__CHANNEL__, frame_start=__FRAME__)
    if __END__ is not None:
        strip.frame_final_end = __END__
elif strip_type == "SOUND":
    if not Path(filepath).is_file():
        raise FileNotFoundError(filepath)
    strip = strips.new_sound(name=name, filepath=filepath, channel=__CHANNEL__, frame_start=__FRAME__)
    if __END__ is not None:
        strip.frame_final_end = __END__
elif strip_type == "SCENE":
    target_scene = bpy.data.scenes.get(__SCENE_NAME__) if __SCENE_NAME__ else scene
    if target_scene is None:
        raise ValueError(f"Scene not found: {__SCENE_NAME__}")
    strip = strips.new_scene(name=name, scene=target_scene, channel=__CHANNEL__, frame_start=__FRAME__)
    if __END__ is not None:
        strip.frame_final_end = __END__
elif strip_type == "MASK":
    target_mask = bpy.data.masks.get(__MASK_NAME__) if __MASK_NAME__ else None
    if target_mask is None:
        raise ValueError(f"Mask not found: {__MASK_NAME__}")
    strip = strips.new_mask(name=name, mask=target_mask, channel=__CHANNEL__, frame_start=__FRAME__)
    if __END__ is not None:
        strip.frame_final_end = __END__
elif strip_type == "MOVIECLIP":
    if not Path(filepath).is_file():
        raise FileNotFoundError(filepath)
    clip = bpy.data.movieclips.load(filepath)
    strip = strips.new_clip(name=name, clip=clip, channel=__CHANNEL__, frame_start=__FRAME__)
    if __END__ is not None:
        strip.frame_final_end = __END__
else:
    raise ValueError(f"Unsupported sequence strip type: {strip_type}")
result = {"changed": True, "strip_name": strip.name, "strip_type": strip.type, "message": "Sequence strip created"}
""",
        {
            "__STRIP_TYPE__": strip_type,
            "__STRIP_NAME__": name,
            "__FILEPATH__": filepath,
            "__CHANNEL__": channel,
            "__FRAME__": start,
            "__END__": end,
            "__SCENE_NAME__": scene_name,
            "__MASK_NAME__": mask_name,
        },
    )


def build_remove_strip_code(name: str) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
strip = strips.get(__STRIP_NAME__) if strips else None
if strip is None:
    raise ValueError(f"Sequence strip not found: {__STRIP_NAME__}")
strips.remove(strip)
result = {"changed": True, "strip_name": __STRIP_NAME__, "message": "Sequence strip removed"}
""",
        {"__STRIP_NAME__": name},
    )


def build_configure_channel_code(
    channel: int,
    channel_name: str | None,
    lock: bool | None,
    mute: bool | None,
    strip_name: str | None,
) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
channels = getattr(editor, "channels", None)
if channels is not None and __CHANNEL__ in channels:
    ch = channels[__CHANNEL__]
    if __CHANNEL_NAME__ is not None:
        ch.name = __CHANNEL_NAME__
    if __LOCK__ is not None:
        ch.lock = __LOCK__
    if __MUTE__ is not None:
        ch.mute = __MUTE__
if __STRIP_NAME__ is not None:
    strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
    strip = strips.get(__STRIP_NAME__) if strips else None
    if strip is None:
        raise ValueError(f"Sequence strip not found: {__STRIP_NAME__}")
    if __LOCK__ is not None:
        strip.lock = __LOCK__
    if __MUTE__ is not None:
        strip.mute = __MUTE__
result = {"changed": True, "strip_name": __STRIP_NAME__, "message": "Channel configured",
          "details": {"channel": __CHANNEL__, "channel_name": __CHANNEL_NAME__}}
""",
        {
            "__CHANNEL__": channel,
            "__CHANNEL_NAME__": channel_name,
            "__LOCK__": lock,
            "__MUTE__": mute,
            "__STRIP_NAME__": strip_name,
        },
    )


# ─── FR-Vse-002: Timeline Editing ─────────────────────────────
def build_timeline_edit_code(request: VseTimelineRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
op = __OPERATION__
names = __STRIP_NAMES__
resolved = []
for name in names:
    s = strips.get(name) if strips else None
    if s is None:
        raise ValueError(f"Sequence strip not found: {name}")
    if getattr(s, "lock", False):
        raise ValueError(f"Sequence strip is locked: {name}")
    resolved.append(s)
for s in (list(strips) if strips else []):
    s.select = s in resolved
if resolved:
    editor.active_strip = resolved[0]
if op == "split":
    frame = __FRAME__
    target = resolved[0]
    if frame is None or not (target.frame_final_start <= frame <= target.frame_final_end):
        raise ValueError("split frame must lie within strip bounds")
    bpy.ops.sequencer.split(frame=frame, type=__SPLIT_MODE__)
elif op == "slip":
    bpy.ops.sequencer.slip(offset=__OFFSET__)
elif op == "swap":
    bpy.ops.sequencer.swap()
elif op == "swap_data":
    if len(resolved) < 2:
        raise ValueError("swap_data requires two strips")
    bpy.ops.sequencer.swap_data()
elif op == "ripple_trim":
    bpy.ops.sequencer.ripple_trim()
elif op == "ripple_delete":
    bpy.ops.sequencer.ripple_delete()
elif op == "gap_insert":
    bpy.ops.sequencer.gap_insert(frames=__OFFSET__)
elif op == "gap_remove":
    bpy.ops.sequencer.gap_remove()
elif op == "snap":
    bpy.ops.sequencer.snap(frame=__FRAME__ if __FRAME__ is not None else scene.frame_current)
elif op == "set_range_to_strips":
    bpy.ops.sequencer.set_range_to_strips()
result = {"changed": True, "strip_name": names[0] if names else None,
          "message": f"Timeline operation {op} completed"}
""",
        {
            "__OPERATION__": request.operation,
            "__STRIP_NAMES__": list(request.strip_names),
            "__FRAME__": request.frame,
            "__OFFSET__": request.offset,
            "__SPLIT_MODE__": request.split_mode,
        },
    )


def build_meta_strip_code(request: VseTimelineRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
op = __OPERATION__
names = __STRIP_NAMES__
resolved = []
for name in names:
    s = strips.get(name) if strips else None
    if s is None:
        raise ValueError(f"Sequence strip not found: {name}")
    if getattr(s, "lock", False):
        raise ValueError(f"Sequence strip is locked: {name}")
    resolved.append(s)
for s in (list(strips) if strips else []):
    s.select = s in resolved
editor.active_strip = resolved[0]
if op == "meta_make":
    bpy.ops.sequencer.meta_make()
    if __META_NAME__ and editor.active_strip:
        editor.active_strip.name = __META_NAME__
elif op == "meta_separate":
    bpy.ops.sequencer.meta_separate()
result = {"changed": True, "strip_name": editor.active_strip.name if editor.active_strip else None,
          "message": f"Meta strip operation {op} completed"}
""",
        {
            "__OPERATION__": request.operation,
            "__STRIP_NAMES__": list(request.strip_names),
            "__META_NAME__": request.meta_name,
        },
    )


# ─── FR-Vse-003: Effect & Modifier ────────────────────────────
def build_add_effect_strip_code(request: VseEffectRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor_create()
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
resolved = []
for name in __TARGET_STRIPS__:
    s = strips.get(name) if strips else None
    if s is None:
        raise ValueError(f"Sequence strip not found: {name}")
    resolved.append(s)
for s in (list(strips) if strips else []):
    s.select = s in resolved
if resolved:
    editor.active_strip = resolved[0]
kwargs = {"type": __EFFECT_TYPE__, "channel": __CHANNEL__}
if __FRAME_START__ is not None:
    kwargs["frame_start"] = __FRAME_START__
if __FRAME_END__ is not None:
    kwargs["frame_end"] = __FRAME_END__
bpy.ops.sequencer.effect_strip_add(**kwargs)
active = editor.active_strip
result = {"changed": True, "strip_name": active.name if active else None,
          "strip_type": __EFFECT_TYPE__, "message": "Effect strip added"}
""",
        {
            "__EFFECT_TYPE__": request.effect_type,
            "__TARGET_STRIPS__": list(request.target_strips),
            "__CHANNEL__": request.channel,
            "__FRAME_START__": request.frame_start,
            "__FRAME_END__": request.frame_end,
        },
    )


def build_strip_modifier_code(request: VseEffectRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
target_name = __TARGET_STRIPS__[0]
strip = strips.get(target_name) if strips else None
if strip is None:
    raise ValueError(f"Sequence strip not found: {target_name}")
editor.active_strip = strip
action = __ACTION__
if action == "add":
    if __MODIFIER_TYPE__ == "COMPOSITOR":
        ng = bpy.data.node_groups.get(__NODE_GROUP__) if __NODE_GROUP__ else None
        if __NODE_GROUP__ and ng is None:
            raise ValueError(f"CompositorNodeTree not found: {__NODE_GROUP__}")
        bpy.ops.sequencer.strip_modifier_add_node_group(type="COMPOSITOR")
    else:
        bpy.ops.sequencer.strip_modifier_add(type=__MODIFIER_TYPE__)
    if __MODIFIER_NAME__ and strip.modifiers:
        strip.modifiers[-1].name = __MODIFIER_NAME__
    if __MASK_NAME__ and strip.modifiers:
        mask = bpy.data.masks.get(__MASK_NAME__)
        if mask is None:
            raise ValueError(f"Mask not found: {__MASK_NAME__}")
        strip.modifiers[-1].input_mask_id = mask
elif action == "remove":
    bpy.ops.sequencer.strip_modifier_remove(name=__MODIFIER_NAME__)
elif action == "reorder":
    direction = str(__PARAMETERS__.get("direction", "UP")).upper()
    bpy.ops.sequencer.strip_modifier_move(name=__MODIFIER_NAME__, direction=direction)
elif action == "configure":
    mod = strip.modifiers.get(__MODIFIER_NAME__)
    if mod is None:
        raise ValueError(f"Strip modifier not found: {__MODIFIER_NAME__}")
    for key, val in __PARAMETERS__.items():
        if not hasattr(mod, key):
            raise ValueError(f"Unsupported modifier property: {key}")
        setattr(mod, key, val)
elif action == "duplicate":
    bpy.ops.sequencer.strip_modifier_copy(type="REPLACE")
result = {"changed": True, "strip_name": strip.name, "message": f"Strip modifier {action} completed"}
""",
        {
            "__TARGET_STRIPS__": list(request.target_strips),
            "__ACTION__": request.modifier_action,
            "__MODIFIER_TYPE__": request.modifier_type,
            "__MODIFIER_NAME__": request.modifier_name,
            "__NODE_GROUP__": request.node_group_name,
            "__MASK_NAME__": request.mask_name,
            "__PARAMETERS__": dict(request.parameters),
        },
    )


def build_apply_fades_code(request: VseEffectRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
resolved = []
for name in __TARGET_STRIPS__:
    s = strips.get(name) if strips else None
    if s is None:
        raise ValueError(f"Sequence strip not found: {name}")
    resolved.append(s)
for s in (list(strips) if strips else []):
    s.select = s in resolved
editor.active_strip = resolved[0]
if __FADE_TYPE__ == "CROSSFADE_SOUNDS":
    bpy.ops.sequencer.crossfade_sounds()
else:
    bpy.ops.sequencer.fades_add(duration_seconds=__DURATION__ / max(1, scene.render.fps), type=__FADE_TYPE__)
result = {"changed": True, "strip_name": resolved[0].name, "message": "Fades applied"}
""",
        {
            "__TARGET_STRIPS__": list(request.target_strips),
            "__FADE_TYPE__": request.fade_type,
            "__DURATION__": request.fade_duration,
        },
    )


# ─── FR-Vse-004: Retiming ─────────────────────────────────────
def build_retiming_code(request: VseRetimingRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
strip = strips.get(__STRIP_NAME__) if strips else None
if strip is None:
    raise ValueError(f"Sequence strip not found: {__STRIP_NAME__}")
if strip.type not in {"MOVIE", "IMAGE", "SOUND", "META"}:
    raise ValueError(f"Strip type {strip.type} does not support retiming")
for s in (list(strips) if strips else []):
    s.select = s == strip
editor.active_strip = strip
op = __OPERATION__
if op == "key_add":
    bpy.ops.sequencer.retiming_key_add(timeline_frame=__FRAME__ if __FRAME__ is not None else scene.frame_current)
elif op == "set_speed":
    bpy.ops.sequencer.retiming_segment_speed_set(speed=__SPEED__)
elif op == "freeze_frame":
    bpy.ops.sequencer.retiming_freeze_frame_add(duration=__DURATION__)
elif op == "transition_add":
    bpy.ops.sequencer.retiming_transition_add(duration=__DURATION__)
elif op == "reset":
    bpy.ops.sequencer.retiming_reset()
result = {"changed": True, "strip_name": strip.name, "message": f"Retiming {op} completed"}
""",
        {
            "__STRIP_NAME__": request.strip_name,
            "__OPERATION__": request.operation,
            "__FRAME__": request.frame,
            "__SPEED__": request.speed,
            "__DURATION__": request.duration,
        },
    )


# ─── FR-Vse-005: Text Strip ───────────────────────────────────
def build_create_text_strip_code(request: VseTextRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor_create()
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
strip = strips.new_effect(name=__STRIP_NAME__, type="TEXT", channel=__CHANNEL__,
                          frame_start=__FRAME_START__, frame_end=__FRAME_END__)
strip.text = __TEXT__
strip.font_size = __FONT_SIZE__
if __COLOR__ is not None:
    strip.color = tuple(__COLOR__)
if __SHADOW_COLOR__ is not None:
    strip.shadow_color = tuple(__SHADOW_COLOR__)
if __BOX_COLOR__ is not None:
    strip.box_color = tuple(__BOX_COLOR__)
if __LOCATION__ is not None:
    strip.location = tuple(__LOCATION__)
if __ALIGN_X__ is not None:
    strip.alignment_x = __ALIGN_X__
if __ALIGN_Y__ is not None:
    strip.anchor_y = __ALIGN_Y__
if __WRAP_WIDTH__ is not None:
    strip.wrap_width = __WRAP_WIDTH__
result = {"changed": True, "strip_name": strip.name, "strip_type": "TEXT", "message": "Text strip created"}
""",
        {
            "__STRIP_NAME__": request.strip_name,
            "__CHANNEL__": request.channel,
            "__FRAME_START__": request.frame_start,
            "__FRAME_END__": request.frame_end,
            "__TEXT__": request.text if request.text is not None else "",
            "__FONT_SIZE__": request.font_size if request.font_size is not None else 64,
            "__COLOR__": list(request.color) if request.color is not None else None,
            "__SHADOW_COLOR__": list(request.shadow_color) if request.shadow_color is not None else None,
            "__BOX_COLOR__": list(request.box_color) if request.box_color is not None else None,
            "__LOCATION__": list(request.location) if request.location is not None else None,
            "__ALIGN_X__": request.align_x,
            "__ALIGN_Y__": request.align_y,
            "__WRAP_WIDTH__": request.wrap_width,
        },
    )


def build_configure_text_strip_code(request: VseTextRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
strip = strips.get(__STRIP_NAME__) if strips else None
if strip is None or strip.type != "TEXT":
    raise ValueError(f"Text strip not found: {__STRIP_NAME__}")
if __TEXT__ is not None:
    strip.text = __TEXT__
if __FONT_SIZE__ is not None:
    strip.font_size = __FONT_SIZE__
if __COLOR__ is not None:
    strip.color = tuple(__COLOR__)
if __SHADOW_COLOR__ is not None:
    strip.shadow_color = tuple(__SHADOW_COLOR__)
if __BOX_COLOR__ is not None:
    strip.box_color = tuple(__BOX_COLOR__)
if __LOCATION__ is not None:
    strip.location = tuple(__LOCATION__)
if __ALIGN_X__ is not None:
    strip.alignment_x = __ALIGN_X__
if __ALIGN_Y__ is not None:
    strip.anchor_y = __ALIGN_Y__
if __WRAP_WIDTH__ is not None:
    strip.wrap_width = __WRAP_WIDTH__
result = {"changed": True, "strip_name": strip.name, "strip_type": "TEXT", "message": "Text strip configured"}
""",
        {
            "__STRIP_NAME__": request.strip_name,
            "__TEXT__": request.text,
            "__FONT_SIZE__": request.font_size,
            "__COLOR__": list(request.color) if request.color is not None else None,
            "__SHADOW_COLOR__": list(request.shadow_color) if request.shadow_color is not None else None,
            "__BOX_COLOR__": list(request.box_color) if request.box_color is not None else None,
            "__LOCATION__": list(request.location) if request.location is not None else None,
            "__ALIGN_X__": request.align_x,
            "__ALIGN_Y__": request.align_y,
            "__WRAP_WIDTH__": request.wrap_width,
        },
    )


def build_export_subtitles_code(output_path: str) -> PythonCode:
    return _replace_tokens(
        """
import bpy
from pathlib import Path
path = Path(__OUTPUT_PATH__).expanduser().resolve()
if path.exists() and path.is_dir():
    raise ValueError("output_path must be a file path")
path.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.sequencer.export_subtitles(filepath=str(path))
result = {"changed": True, "output_path": str(path), "message": "Subtitles exported"}
""",
        {"__OUTPUT_PATH__": output_path},
    )


# ─── FR-Vse-006: Proxy & Cache ────────────────────────────────
def build_configure_proxies_code(request: VseProxyRequestVO) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
strip = strips.get(__STRIP_NAME__) if strips else None
if strip is None:
    raise ValueError(f"Sequence strip not found: {__STRIP_NAME__}")
if strip.type not in {"MOVIE", "IMAGE"}:
    raise ValueError(f"Strip type {strip.type} does not support proxies")
strip.use_proxy = __ENABLED__
if __ENABLED__ and hasattr(strip, "proxy") and strip.proxy is not None:
    strip.proxy.quality = __QUALITY__
    strip.proxy.build_25 = 25 in __SIZES__
    strip.proxy.build_50 = 50 in __SIZES__
    strip.proxy.build_75 = 75 in __SIZES__
    strip.proxy.build_100 = 100 in __SIZES__
    strip.proxy.timecode = __TIMECODE__
result = {"changed": True, "strip_name": strip.name, "message": "Proxies configured"}
""",
        {
            "__STRIP_NAME__": request.strip_name,
            "__ENABLED__": request.enabled,
            "__QUALITY__": request.quality,
            "__SIZES__": list(request.sizes),
            "__TIMECODE__": request.timecode,
        },
    )


def build_rebuild_proxies_code(strip_name: str) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
strip = strips.get(__STRIP_NAME__) if strips else None
if strip is None:
    raise ValueError(f"Sequence strip not found: {__STRIP_NAME__}")
if not getattr(strip, "use_proxy", False):
    raise ValueError(f"Proxies are disabled on strip: {__STRIP_NAME__}")
for s in (list(strips) if strips else []):
    s.select = s == strip
editor.active_strip = strip
bpy.ops.sequencer.rebuild_proxy()
result = {"changed": True, "strip_name": strip.name, "message": "Proxies rebuilt"}
""",
        {"__STRIP_NAME__": strip_name},
    )


def build_refresh_sequencer_code(request: VseProxyRequestVO | None) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is not None:
    if __USE_PREFETCH__ is not None:
        editor.use_prefetch = __USE_PREFETCH__
    if __USE_CACHE_RAW__ is not None:
        editor.use_cache_raw = __USE_CACHE_RAW__
    if __USE_CACHE_PRE__ is not None:
        editor.use_cache_preprocessed = __USE_CACHE_PRE__
    if __USE_CACHE_COMP__ is not None:
        editor.use_cache_composite = __USE_CACHE_COMP__
    if __USE_CACHE_FINAL__ is not None:
        editor.use_cache_final = __USE_CACHE_FINAL__
if __CACHE_MEMORY_LIMIT_MB__ is not None:
    bpy.context.preferences.system.memory_cache_limit = __CACHE_MEMORY_LIMIT_MB__
bpy.ops.sequencer.refresh_all()
result = {"changed": True, "message": "Sequencer refreshed"}
""",
        {
            "__USE_PREFETCH__": request.use_prefetch if request else None,
            "__USE_CACHE_RAW__": request.use_cache_raw if request else None,
            "__USE_CACHE_PRE__": request.use_cache_preprocessed if request else None,
            "__USE_CACHE_COMP__": request.use_cache_composite if request else None,
            "__USE_CACHE_FINAL__": request.use_cache_final if request else None,
            "__CACHE_MEMORY_LIMIT_MB__": request.cache_memory_limit_mb if request else None,
        },
    )


# ─── FR-Vse-007: Render ───────────────────────────────────────
def build_render_sequence_code(output_path: str, frame_start: int | None, frame_end: int | None) -> PythonCode:
    return _replace_tokens(
        """
import bpy
from pathlib import Path
scene = bpy.context.scene
path = Path(__OUTPUT_PATH__).expanduser().resolve()
if path.exists() and path.is_dir():
    raise ValueError("output_path must be a file path")
path.parent.mkdir(parents=True, exist_ok=True)
previous = (scene.frame_start, scene.frame_end, scene.render.filepath)
try:
    if __FRAME_START__ is not None:
        scene.frame_start = __FRAME_START__
    if __FRAME_END__ is not None:
        scene.frame_end = __FRAME_END__
    scene.render.filepath = str(path)
    bpy.ops.render.render(animation=True, write_still=True)
    result = {"changed": True, "output_path": str(path), "frame_start": scene.frame_start,
              "frame_end": scene.frame_end, "message": "Sequence render completed"}
finally:
    scene.frame_start, scene.frame_end, scene.render.filepath = previous
""",
        {"__OUTPUT_PATH__": output_path, "__FRAME_START__": frame_start, "__FRAME_END__": frame_end},
    )


def build_match_render_size_code(strip_name: str | None) -> PythonCode:
    return _replace_tokens(
        """
import bpy
scene = bpy.context.scene
editor = scene.sequence_editor
if editor is None:
    raise ValueError("Sequence editor is not initialized")
if __STRIP_NAME__ is not None:
    strips = getattr(editor, "strips", None) or getattr(editor, "sequences", None)
    strip = strips.get(__STRIP_NAME__) if strips else None
    if strip is None:
        raise ValueError(f"Sequence strip not found: {__STRIP_NAME__}")
    editor.active_strip = strip
bpy.ops.sequencer.rendersize()
result = {"changed": True, "strip_name": __STRIP_NAME__, "message": "Render size matched to strip"}
""",
        {"__STRIP_NAME__": strip_name},
    )
