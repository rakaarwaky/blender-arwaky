"""Dispatcher taxonomy — VSE action schema constants (FR-Vse-001..007)."""

from __future__ import annotations

VSE_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "inspect_sequence_editor": {
        "description": "Inspect bounded VSE strips and channels for the active scene",
        "parameters": {
            "limit": {
                "type": "integer",
                "required": False,
                "default": 100,
                "description": "Maximum number of strips to return (1-1000)",
            },
        },
    },
    "create_sequence_strip": {
        "description": "Create an allow-listed VSE strip from a validated local media path or scene/mask",
        "parameters": {
            "strip_type": {
                "type": "string",
                "required": True,
                "enum": ["COLOR", "IMAGE", "MOVIE", "SOUND", "SCENE", "MASK", "MOVIECLIP"],
                "description": "VSE strip type",
            },
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Unique strip name (1-128 chars)",
            },
            "filepath": {
                "type": "string",
                "required": False,
                "description": "Local file path (required for IMAGE, MOVIE, SOUND, MOVIECLIP)",
            },
            "channel": {
                "type": "integer",
                "required": True,
                "description": "Target VSE channel (1-128)",
            },
            "frame_start": {
                "type": "integer",
                "required": True,
                "description": "Start frame (-100000 to 100000)",
            },
            "frame_end": {
                "type": "integer",
                "required": False,
                "description": "Optional end frame (> frame_start; COLOR defaults to +24 frames)",
            },
            "scene_name": {
                "type": "string",
                "required": False,
                "description": "Source scene name for SCENE strips (defaults to active scene)",
            },
            "mask_name": {
                "type": "string",
                "required": False,
                "description": "Mask datablock name (required for MASK strips)",
            },
        },
    },
    "remove_sequence_strip": {
        "description": "Remove one named VSE strip from the active scene",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Name of the VSE strip to remove (1-128 chars)",
            },
        },
        "metadata": {"destructive_flag": True, "risk_level": "high"},
    },
    "configure_sequence_channel": {
        "description": "Configure a VSE channel or strip lock/mute state and channel name",
        "parameters": {
            "channel": {
                "type": "integer",
                "required": True,
                "description": "Target VSE channel (1-128)",
            },
            "channel_name": {
                "type": "string",
                "required": False,
                "description": "Optional new name for the channel",
            },
            "lock": {
                "type": "boolean",
                "required": False,
                "description": "Lock or unlock the channel and optional target strip",
            },
            "mute": {
                "type": "boolean",
                "required": False,
                "description": "Mute or unmute the channel and optional target strip",
            },
            "strip_name": {
                "type": "string",
                "required": False,
                "description": "Optional strip name to also lock/mute (1-128 chars)",
            },
        },
    },
    "edit_sequence_timeline": {
        "description": "Perform non-destructive VSE timeline edits (split, slip, swap, ripple, gap, snap)",
        "parameters": {
            "operation": {
                "type": "string",
                "required": True,
                "enum": [
                    "split",
                    "slip",
                    "swap",
                    "swap_data",
                    "ripple_trim",
                    "ripple_delete",
                    "gap_insert",
                    "gap_remove",
                    "snap",
                    "set_range_to_strips",
                ],
                "description": "Timeline edit operation",
            },
            "strip_names": {
                "type": "array[string]",
                "required": False,
                "description": "Target strip names (required for all operations except set_range_to_strips)",
            },
            "frame": {
                "type": "integer",
                "required": False,
                "description": "Target frame for split or snap (-100000 to 100000)",
            },
            "offset": {
                "type": "integer",
                "required": False,
                "default": 0,
                "description": "Frame offset for slip or gap_insert",
            },
            "split_mode": {
                "type": "string",
                "required": False,
                "enum": ["SOFT", "HARD"],
                "description": "Split cut mode (SOFT or HARD)",
            },
        },
    },
    "manage_sequence_meta_strip": {
        "description": "Group or ungroup VSE strips into a meta-strip",
        "parameters": {
            "operation": {
                "type": "string",
                "required": True,
                "enum": ["meta_make", "meta_separate"],
                "description": "Meta-strip operation",
            },
            "strip_names": {
                "type": "array[string]",
                "required": True,
                "description": "Strip names (2+ for meta_make, 1+ meta-strip for meta_separate)",
            },
            "meta_name": {
                "type": "string",
                "required": False,
                "description": "Optional name for newly created meta-strip (1-128 chars)",
            },
        },
    },
    "add_sequence_effect": {
        "description": "Add a VSE transition or effect strip",
        "parameters": {
            "effect_type": {
                "type": "string",
                "required": True,
                "enum": [
                    "CROSS",
                    "GAMMA_CROSS",
                    "WIPE",
                    "TRANSFORM",
                    "SPEED",
                    "ADJUSTMENT",
                    "GLOW",
                    "GAUSSIAN_BLUR",
                    "COLORMIX",
                    "MULTICAM",
                ],
                "description": "Effect or transition strip type",
            },
            "target_strips": {
                "type": "array[string]",
                "required": False,
                "description": "Input strip names (2+ required for CROSS, GAMMA_CROSS, WIPE)",
            },
            "channel": {
                "type": "integer",
                "required": False,
                "default": 2,
                "description": "Target VSE channel (1-128)",
            },
            "frame_start": {
                "type": "integer",
                "required": False,
                "description": "Optional start frame (-100000 to 100000)",
            },
            "frame_end": {
                "type": "integer",
                "required": False,
                "description": "Optional end frame (> frame_start)",
            },
        },
    },
    "configure_sequence_modifier": {
        "description": "Add, remove, reorder, duplicate, or configure a VSE strip modifier",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Target strip name (1-128 chars)",
            },
            "modifier_action": {
                "type": "string",
                "required": False,
                "enum": ["add", "remove", "reorder", "duplicate", "configure"],
                "description": "Modifier action (default: add)",
            },
            "modifier_type": {
                "type": "string",
                "required": False,
                "enum": [
                    "COLOR_BALANCE",
                    "CURVES",
                    "HUE_CORRECT",
                    "BRIGHT_CONTRAST",
                    "MASK",
                    "WHITE_BALANCE",
                    "TONEMAP",
                    "SOUND_EQUALIZER",
                    "COMPOSITOR",
                ],
                "description": "Modifier type (required when modifier_action is add)",
            },
            "modifier_name": {
                "type": "string",
                "required": False,
                "description": "Modifier name (required for remove, reorder, configure)",
            },
            "node_group_name": {
                "type": "string",
                "required": False,
                "description": "Compositor node group name for COMPOSITOR modifiers",
            },
            "mask_name": {
                "type": "string",
                "required": False,
                "description": "Mask datablock name to bind as modifier input mask",
            },
            "parameters": {
                "type": "any",
                "required": False,
                "description": "JSON object of modifier properties (configure) or {'direction': 'UP'|'DOWN'} (reorder)",
            },
        },
    },
    "apply_sequence_fades": {
        "description": "Apply bounded fade-in, fade-out, or sound crossfade to VSE strips",
        "parameters": {
            "target_strips": {
                "type": "array[string]",
                "required": True,
                "description": "Target strip names (1-128 chars each)",
            },
            "fade_type": {
                "type": "string",
                "required": False,
                "enum": ["IN", "OUT", "IN_OUT", "CROSSFADE_SOUNDS"],
                "description": "Fade mode (default: IN_OUT)",
            },
            "fade_duration": {
                "type": "integer",
                "required": False,
                "default": 12,
                "description": "Fade duration in frames (1-10000)",
            },
        },
    },
    "configure_sequence_retiming": {
        "description": "Configure non-linear strip retiming keys, speed segments, or freeze frames",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Target strip name (1-128 chars)",
            },
            "operation": {
                "type": "string",
                "required": False,
                "enum": ["key_add", "set_speed", "freeze_frame", "transition_add", "reset"],
                "description": "Retiming operation (default: set_speed)",
            },
            "frame": {
                "type": "integer",
                "required": False,
                "description": "Timeline frame for key_add (-100000 to 100000)",
            },
            "speed": {
                "type": "number",
                "required": False,
                "default": 1.0,
                "description": "Playback speed multiplier (0.01-100.0)",
            },
            "duration": {
                "type": "integer",
                "required": False,
                "default": 10,
                "description": "Duration in frames for freeze_frame/transition_add (1-10000)",
            },
        },
    },
    "create_sequence_text_strip": {
        "description": "Create a bounded VSE text overlay strip",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Text strip name (1-128 chars)",
            },
            "text": {
                "type": "string",
                "required": True,
                "description": "Overlay text content (<= 4096 chars)",
            },
            "channel": {
                "type": "integer",
                "required": False,
                "default": 1,
                "description": "Target VSE channel (1-128)",
            },
            "frame_start": {
                "type": "integer",
                "required": False,
                "default": 1,
                "description": "Start frame (-100000 to 100000)",
            },
            "frame_end": {
                "type": "integer",
                "required": False,
                "default": 100,
                "description": "End frame (> frame_start)",
            },
            "font_size": {
                "type": "integer",
                "required": False,
                "default": 64,
                "description": "Font size in points (4-1000)",
            },
            "align_x": {
                "type": "string",
                "required": False,
                "enum": ["LEFT", "CENTER", "RIGHT"],
                "description": "Horizontal text alignment",
            },
            "align_y": {
                "type": "string",
                "required": False,
                "enum": ["TOP", "CENTER", "BOTTOM"],
                "description": "Vertical text anchor",
            },
            "wrap_width": {
                "type": "number",
                "required": False,
                "description": "Word wrap width (>= 0.0)",
            },
            "color": {
                "type": "any",
                "required": False,
                "description": "Text RGBA color as 4 floats 0.0-1.0 (e.g. '1,1,1,1')",
            },
            "shadow_color": {
                "type": "any",
                "required": False,
                "description": "Shadow RGBA color as 4 floats 0.0-1.0",
            },
            "box_color": {
                "type": "any",
                "required": False,
                "description": "Background box RGBA color as 4 floats 0.0-1.0",
            },
            "location": {
                "type": "any",
                "required": False,
                "description": "Normalized 2D location (x, y) as 2 finite floats",
            },
        },
    },
    "configure_sequence_text_strip": {
        "description": "Configure typography and layout on an existing VSE text strip",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Target text strip name (1-128 chars)",
            },
            "text": {
                "type": "string",
                "required": False,
                "description": "New text content (<= 4096 chars)",
            },
            "font_size": {
                "type": "integer",
                "required": False,
                "description": "New font size in points (4-1000)",
            },
            "align_x": {
                "type": "string",
                "required": False,
                "enum": ["LEFT", "CENTER", "RIGHT"],
                "description": "Horizontal text alignment",
            },
            "align_y": {
                "type": "string",
                "required": False,
                "enum": ["TOP", "CENTER", "BOTTOM"],
                "description": "Vertical text anchor",
            },
            "wrap_width": {
                "type": "number",
                "required": False,
                "description": "Word wrap width (>= 0.0)",
            },
            "color": {
                "type": "any",
                "required": False,
                "description": "Text RGBA color as 4 floats 0.0-1.0",
            },
            "shadow_color": {
                "type": "any",
                "required": False,
                "description": "Shadow RGBA color as 4 floats 0.0-1.0",
            },
            "box_color": {
                "type": "any",
                "required": False,
                "description": "Background box RGBA color as 4 floats 0.0-1.0",
            },
            "location": {
                "type": "any",
                "required": False,
                "description": "Normalized 2D location (x, y) as 2 finite floats",
            },
        },
    },
    "export_sequence_subtitles": {
        "description": "Export VSE text strips to a .srt or .vtt subtitle file",
        "parameters": {
            "output_path": {
                "type": "string",
                "required": True,
                "description": "Output subtitle file path ending in .srt or .vtt",
            },
        },
    },
    "configure_sequence_proxies": {
        "description": "Configure VSE strip proxy sizes, quality, and timecode mode",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Target MOVIE or IMAGE strip name (1-128 chars)",
            },
            "sizes": {
                "type": "array[integer]",
                "required": False,
                "description": "Proxy percentage sizes from {25, 50, 75, 100} (default: [25, 50])",
            },
            "quality": {
                "type": "integer",
                "required": False,
                "default": 90,
                "description": "JPEG proxy quality (1-100)",
            },
            "enabled": {
                "type": "boolean",
                "required": False,
                "default": True,
                "description": "Enable or disable proxies on the strip",
            },
            "timecode": {
                "type": "string",
                "required": False,
                "enum": ["NONE", "RECORD_RUN", "FREE_RUN", "FREE_RUN_NO_GAPS", "RECORD_RUN_NO_GAPS"],
                "description": "Timecode index mode (default: RECORD_RUN)",
            },
        },
    },
    "rebuild_sequence_proxies": {
        "description": "Rebuild enabled VSE proxies for a named strip",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": True,
                "description": "Target strip name with proxies enabled (1-128 chars)",
            },
        },
    },
    "refresh_sequencer_cache": {
        "description": "Refresh VSE cache and optionally configure sequencer cache flags",
        "parameters": {
            "use_prefetch": {
                "type": "boolean",
                "required": False,
                "description": "Enable or disable sequencer prefetch",
            },
            "use_cache_raw": {
                "type": "boolean",
                "required": False,
                "description": "Enable or disable raw frame cache",
            },
            "use_cache_preprocessed": {
                "type": "boolean",
                "required": False,
                "description": "Enable or disable preprocessed frame cache",
            },
            "use_cache_composite": {
                "type": "boolean",
                "required": False,
                "description": "Enable or disable composite frame cache",
            },
            "use_cache_final": {
                "type": "boolean",
                "required": False,
                "description": "Enable or disable final frame cache",
            },
            "cache_memory_limit_mb": {
                "type": "integer",
                "required": False,
                "description": "Sequencer memory cache limit in MB (64-65536)",
            },
        },
    },
    "render_sequence": {
        "description": "Render a bounded VSE frame range to a validated local output path",
        "parameters": {
            "output_path": {
                "type": "string",
                "required": True,
                "description": "Local output file path for rendered sequence",
            },
            "frame_start": {
                "type": "integer",
                "required": False,
                "description": "Optional start frame override (-100000 to 100000)",
            },
            "frame_end": {
                "type": "integer",
                "required": False,
                "description": "Optional end frame override (>= frame_start)",
            },
        },
        "metadata": {
            "default_timeout": 300.0,
            "timeout_class": "long_running",
            "background_eligibility_flag": True,
            "long_running_flag": True,
            "risk_level": "high",
        },
    },
    "match_sequence_render_size": {
        "description": "Match scene render resolution to the active or named VSE strip",
        "parameters": {
            "strip_name": {
                "type": "string",
                "required": False,
                "description": "Optional strip name (defaults to active strip)",
            },
        },
    },
}
