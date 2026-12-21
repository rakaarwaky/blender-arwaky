"""VSE taxonomy: shared policy constants and allow-lists (FR-Vse-001..007)."""

from __future__ import annotations

MIN_FRAME = -100000
MAX_FRAME = 100000
MIN_CHANNEL = 1
MAX_CHANNEL = 128
DEFAULT_COLOR_STRIP_DURATION = 24

ALLOWED_STRIP_TYPES = {"COLOR", "IMAGE", "MOVIE", "SOUND", "SCENE", "MASK", "MOVIECLIP"}
MEDIA_FILE_STRIP_TYPES = {"IMAGE", "MOVIE", "SOUND", "MOVIECLIP"}
ALLOWED_PROXY_SIZES = {25, 50, 75, 100}
ALLOWED_TIMECODE_MODES = {
    "NONE",
    "RECORD_RUN",
    "FREE_RUN",
    "FREE_RUN_NO_GAPS",
    "RECORD_RUN_NO_GAPS",
}

ALLOWED_TIMELINE_OPERATIONS = {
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
}
ALLOWED_META_OPERATIONS = {"meta_make", "meta_separate"}
ALLOWED_SPLIT_MODES = {"SOFT", "HARD"}

ALLOWED_EFFECTS = {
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
}
TRANSITION_EFFECTS = {"CROSS", "GAMMA_CROSS", "WIPE"}
ALLOWED_MODIFIERS = {
    "COLOR_BALANCE",
    "CURVES",
    "HUE_CORRECT",
    "BRIGHT_CONTRAST",
    "MASK",
    "WHITE_BALANCE",
    "TONEMAP",
    "SOUND_EQUALIZER",
    "COMPOSITOR",
}
ALLOWED_MODIFIER_ACTIONS = {"add", "remove", "reorder", "duplicate", "configure"}
ALLOWED_FADE_TYPES = {"IN", "OUT", "IN_OUT", "CROSSFADE_SOUNDS"}

ALLOWED_RETIMING_OPS = {"key_add", "set_speed", "freeze_frame", "transition_add", "reset"}
RETIMING_STRIP_TYPES = {"MOVIE", "IMAGE", "SOUND", "META"}

ALLOWED_ALIGN_X = {"LEFT", "CENTER", "RIGHT"}
ALLOWED_ALIGN_Y = {"TOP", "CENTER", "BOTTOM"}
