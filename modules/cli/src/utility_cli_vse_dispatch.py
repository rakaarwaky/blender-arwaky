"""CLI VSE dispatch helper: maps CLI/JSON parameters to VSE VOs and executes VSE actions."""

from __future__ import annotations

import asyncio
import json
from dataclasses import asdict, is_dataclass
from typing import Any

from modules.vse.src.taxonomy_vse_vo import (
    VseEffectRequestVO,
    VseProxyRequestVO,
    VseRetimingRequestVO,
    VseTextRequestVO,
    VseTimelineRequestVO,
)


def _int_param(params: dict[str, object], key: str, default: int = 0) -> int:
    val = params.get(key)
    return int(val) if not isinstance(val, bool) and isinstance(val, (int, float, str)) else default


def _opt_int_param(params: dict[str, object], key: str) -> int | None:
    val = params.get(key)
    return int(val) if not isinstance(val, bool) and isinstance(val, (int, float, str)) else None


def _float_param(params: dict[str, object], key: str, default: float = 0.0) -> float:
    val = params.get(key)
    return float(val) if not isinstance(val, bool) and isinstance(val, (int, float, str)) else default


def _opt_float_param(params: dict[str, object], key: str) -> float | None:
    val = params.get(key)
    return float(val) if not isinstance(val, bool) and isinstance(val, (int, float, str)) else None


def _str_tuple_param(params: dict[str, object], *keys: str) -> tuple[str, ...]:
    for key in keys:
        raw = params.get(key)
        if isinstance(raw, (list, tuple)):
            return tuple(str(s) for s in raw)
    return ()


def _opt_rgba_param(params: dict[str, object], key: str) -> tuple[float, float, float, float] | None:
    raw = params.get(key)
    if raw is None:
        return None
    if isinstance(raw, str):
        vals = [float(p.strip()) for p in raw.strip("[]() ").split(",") if p.strip()]
    elif isinstance(raw, (list, tuple)):
        vals = [float(v) for v in raw]
    else:
        raise ValueError(f"{key} must be 4 RGBA floats")
    if len(vals) != 4:
        raise ValueError(f"{key} must have 4 RGBA components")
    return (vals[0], vals[1], vals[2], vals[3])


def _opt_xy_param(params: dict[str, object], key: str) -> tuple[float, float] | None:
    raw = params.get(key)
    if raw is None:
        return None
    if isinstance(raw, str):
        vals = [float(p.strip()) for p in raw.strip("[]() ").split(",") if p.strip()]
    elif isinstance(raw, (list, tuple)):
        vals = [float(v) for v in raw]
    else:
        raise ValueError(f"{key} must be 2 XY floats")
    if len(vals) != 2:
        raise ValueError(f"{key} must have 2 XY components")
    return (vals[0], vals[1])


def _opt_dict_param(params: dict[str, object], key: str) -> dict[str, Any]:
    raw = params.get(key)
    if raw is None:
        return {}
    if isinstance(raw, dict):
        return dict(raw)
    if isinstance(raw, str):
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    raise ValueError(f"{key} must be a JSON object")


def execute_vse_action(vse: Any, action_name: str, params: dict[str, object]) -> dict[str, object]:
    """Execute one VSE action against the injected VSE orchestrator."""
    handlers: dict[str, Any] = {
        "inspect_sequence_editor": lambda: vse.inspect(limit=_int_param(params, "limit", 100)),
        "create_sequence_strip": lambda: vse.create_strip(
            strip_type=str(params.get("strip_type", "COLOR")),
            strip_name=str(params.get("strip_name", "")),
            filepath=str(params["filepath"]) if params.get("filepath") is not None else None,
            channel=_int_param(params, "channel", 1),
            frame_start=_int_param(params, "frame_start", 1),
            frame_end=_opt_int_param(params, "frame_end"),
            scene_name=str(params["scene_name"]) if params.get("scene_name") is not None else None,
            mask_name=str(params["mask_name"]) if params.get("mask_name") is not None else None,
        ),
        "remove_sequence_strip": lambda: vse.remove_strip(strip_name=str(params.get("strip_name", ""))),
        "configure_sequence_channel": lambda: vse.configure_channel(
            channel=_int_param(params, "channel", 1),
            channel_name=str(params["channel_name"]) if params.get("channel_name") is not None else None,
            lock=bool(params["lock"]) if params.get("lock") is not None else None,
            mute=bool(params["mute"]) if params.get("mute") is not None else None,
            strip_name=str(params["strip_name"]) if params.get("strip_name") is not None else None,
        ),
        "edit_sequence_timeline": lambda: vse.edit_timeline(
            VseTimelineRequestVO(
                operation=str(params.get("operation", "")),
                strip_names=_str_tuple_param(params, "strip_names"),
                frame=_opt_int_param(params, "frame"),
                offset=_int_param(params, "offset", 0),
                split_mode=str(params.get("split_mode", "SOFT")),
            )
        ),
        "manage_sequence_meta_strip": lambda: vse.manage_meta_strip(
            VseTimelineRequestVO(
                operation=str(params.get("operation", "meta_make")),
                strip_names=_str_tuple_param(params, "strip_names"),
                meta_name=str(params["meta_name"]) if params.get("meta_name") is not None else None,
            )
        ),
        "add_sequence_effect": lambda: vse.add_effect_strip(
            VseEffectRequestVO(
                effect_type=str(params.get("effect_type", "")),
                target_strips=_str_tuple_param(params, "target_strips", "strip_names"),
                channel=_int_param(params, "channel", 2),
                frame_start=_opt_int_param(params, "frame_start"),
                frame_end=_opt_int_param(params, "frame_end"),
            )
        ),
        "configure_sequence_modifier": lambda: vse.configure_strip_modifier(
            VseEffectRequestVO(
                target_strips=(str(params.get("strip_name", "")),),
                modifier_action=str(params.get("modifier_action", "add")),
                modifier_type=str(params["modifier_type"]) if params.get("modifier_type") is not None else None,
                modifier_name=str(params["modifier_name"]) if params.get("modifier_name") is not None else None,
                node_group_name=(str(params["node_group_name"]) if params.get("node_group_name") is not None else None),
                mask_name=str(params["mask_name"]) if params.get("mask_name") is not None else None,
                parameters=_opt_dict_param(params, "parameters"),
            )
        ),
        "apply_sequence_fades": lambda: vse.apply_fades(
            VseEffectRequestVO(
                target_strips=_str_tuple_param(params, "target_strips", "strip_names"),
                fade_type=str(params.get("fade_type", "IN_OUT")),
                fade_duration=_int_param(params, "fade_duration", 12),
            )
        ),
        "configure_sequence_retiming": lambda: vse.configure_retiming(
            VseRetimingRequestVO(
                strip_name=str(params.get("strip_name", "")),
                operation=str(params.get("operation", "set_speed")),
                frame=_opt_int_param(params, "frame"),
                speed=_float_param(params, "speed", 1.0),
                duration=_int_param(params, "duration", 10),
            )
        ),
        "create_sequence_text_strip": lambda: vse.create_text_strip(
            VseTextRequestVO(
                strip_name=str(params.get("strip_name", "Text")),
                text=str(params.get("text", "")),
                channel=_int_param(params, "channel", 1),
                frame_start=_int_param(params, "frame_start", 1),
                frame_end=_int_param(params, "frame_end", 100),
                font_size=_int_param(params, "font_size", 64),
                color=_opt_rgba_param(params, "color"),
                shadow_color=_opt_rgba_param(params, "shadow_color"),
                box_color=_opt_rgba_param(params, "box_color"),
                location=_opt_xy_param(params, "location"),
                align_x=str(params["align_x"]) if params.get("align_x") is not None else None,
                align_y=str(params["align_y"]) if params.get("align_y") is not None else None,
                wrap_width=_opt_float_param(params, "wrap_width"),
            )
        ),
        "configure_sequence_text_strip": lambda: vse.configure_text_strip(
            VseTextRequestVO(
                strip_name=str(params.get("strip_name", "")),
                text=str(params["text"]) if params.get("text") is not None else None,
                font_size=_opt_int_param(params, "font_size"),
                color=_opt_rgba_param(params, "color"),
                shadow_color=_opt_rgba_param(params, "shadow_color"),
                box_color=_opt_rgba_param(params, "box_color"),
                location=_opt_xy_param(params, "location"),
                align_x=str(params["align_x"]) if params.get("align_x") is not None else None,
                align_y=str(params["align_y"]) if params.get("align_y") is not None else None,
                wrap_width=_opt_float_param(params, "wrap_width"),
            )
        ),
        "export_sequence_subtitles": lambda: vse.export_subtitles(output_path=str(params.get("output_path", ""))),
        "configure_sequence_proxies": lambda: vse.configure_proxies(
            VseProxyRequestVO(
                strip_name=str(params.get("strip_name", "")),
                sizes=(
                    tuple(int(s) for s in raw_sizes)
                    if isinstance(raw_sizes := params.get("sizes"), (list, tuple)) and raw_sizes
                    else (25, 50)
                ),
                quality=_int_param(params, "quality", 90),
                enabled=bool(params["enabled"]) if params.get("enabled") is not None else True,
                timecode=str(params.get("timecode", "RECORD_RUN")),
            )
        ),
        "rebuild_sequence_proxies": lambda: vse.rebuild_proxies(strip_name=str(params.get("strip_name", ""))),
        "refresh_sequencer_cache": lambda: vse.refresh_sequencer(
            VseProxyRequestVO(
                use_prefetch=bool(params["use_prefetch"]) if params.get("use_prefetch") is not None else None,
                use_cache_raw=bool(params["use_cache_raw"]) if params.get("use_cache_raw") is not None else None,
                use_cache_preprocessed=(
                    bool(params["use_cache_preprocessed"]) if params.get("use_cache_preprocessed") is not None else None
                ),
                use_cache_composite=(
                    bool(params["use_cache_composite"]) if params.get("use_cache_composite") is not None else None
                ),
                use_cache_final=bool(params["use_cache_final"]) if params.get("use_cache_final") is not None else None,
                cache_memory_limit_mb=_opt_int_param(params, "cache_memory_limit_mb"),
            )
        ),
        "render_sequence": lambda: vse.render(
            output_path=str(params.get("output_path", "")),
            frame_start=_opt_int_param(params, "frame_start"),
            frame_end=_opt_int_param(params, "frame_end"),
        ),
        "match_sequence_render_size": lambda: vse.match_render_size(
            strip_name=str(params["strip_name"]) if params.get("strip_name") is not None else None,
        ),
    }
    handler = handlers.get(action_name)
    if handler is None:
        raise ValueError(f"Unsupported VSE action: {action_name}")
    result = asyncio.run(handler())
    if is_dataclass(result) and not isinstance(result, type):
        return asdict(result)
    return result if isinstance(result, dict) else {"result": result}
