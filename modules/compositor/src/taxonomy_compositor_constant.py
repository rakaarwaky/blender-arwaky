"""Compositor taxonomy — bounded node allowlists, formats, and limits.

Taxonomy layer: pure constants only — no functions, loops, classes, or I/O.
"""

from __future__ import annotations

MIN_GRAPH_LIMIT: int = 1
MAX_GRAPH_LIMIT: int = 1000
MAX_SOCKETS_PER_NODE: int = 128
MAX_SPLINE_POINTS: int = 1024
MAX_BLUR_SIZE: float = 2048.0
MAX_BLUR_ITERATIONS: int = 128
MAX_EXPOSURE: float = 32.0
MIN_EXPOSURE: float = -32.0
MIN_GAMMA: float = 0.01
MAX_GAMMA: float = 10.0
COMPOSITOR_EVENT_PREFIX: str = "compositor"

ALLOWED_INPUT_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeRLayers",
        "CompositorNodeImage",
        "CompositorNodeMovieClip",
        "CompositorNodeRGB",
        "CompositorNodeBlankImage",
        "CompositorNodeBokehImage",
        "CompositorNodeMask",
        "CompositorNodeTime",
        "CompositorNodeSceneTime",
        "CompositorNodeImageInfo",
        "CompositorNodeImageCoordinates",
        "CompositorNodeSequencerStripInfo",
        "CompositorNodeStringToImage",
    }
)

ALLOWED_OUTPUT_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeOutputFile",
        "CompositorNodeViewer",
        "CompositorNodeComposite",
    }
)

ALLOWED_OUTPUT_FORMATS: frozenset[str] = frozenset(
    {
        "PNG",
        "OPEN_EXR",
        "OPEN_EXR_MULTILAYER",
        "FFMPEG",
        "JPEG",
    }
)

ALLOWED_COLOR_MODES: frozenset[str] = frozenset({"BW", "RGB", "RGBA"})
ALLOWED_PREMUL_MODES: frozenset[str] = frozenset({"KEY_TO_PREMUL", "PREMUL_TO_KEY"})

ALLOWED_COLOR_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeBrightContrast",
        "CompositorNodeColorBalance",
        "CompositorNodeColorCorrection",
        "CompositorNodeCurveRGB",
        "CompositorNodeExposure",
        "CompositorNodeGamma",
        "CompositorNodeHueCorrect",
        "CompositorNodeHueSat",
        "CompositorNodeInvert",
        "CompositorNodeLevels",
        "CompositorNodePosterize",
        "CompositorNodeRGBToBW",
        "CompositorNodeTonemap",
        "CompositorNodeConvertColorSpace",
        "CompositorNodeConvertToDisplay",
        "CompositorNodeCombineColor",
        "CompositorNodeSeparateColor",
        "CompositorNodeAlphaOver",
        "CompositorNodeZcombine",
        "CompositorNodeSetAlpha",
        "CompositorNodePremulKey",
        "CompositorNodeMixRGB",
    }
)

ALLOWED_COLOR_SPACES: frozenset[str] = frozenset(
    {
        "sRGB",
        "Linear Rec.709",
        "ACEScg",
        "ACES2065-1",
        "Non-Color",
        "Raw",
        "XYZ",
        "AgX",
        "Filmic Log",
        "Display P3",
    }
)

ALLOWED_FX_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeAntiAliasing",
        "CompositorNodeBilateralblur",
        "CompositorNodeBlur",
        "CompositorNodeBokehBlur",
        "CompositorNodeDBlur",
        "CompositorNodeDefocus",
        "CompositorNodeDenoise",
        "CompositorNodeDespeckle",
        "CompositorNodeDilateErode",
        "CompositorNodeFilter",
        "CompositorNodeGlare",
        "CompositorNodeInpaint",
        "CompositorNodeKuwahara",
        "CompositorNodeNormalize",
        "CompositorNodePixelate",
        "CompositorNodeVecBlur",
        "CompositorNodeConvolve",
    }
)

ALLOWED_GLARE_TYPES: frozenset[str] = frozenset({"FOG_GLOW", "STREAKS", "GHOSTS", "SIMPLE_STAR", "BLOOM", "SUN_BEAMS"})
ALLOWED_GLARE_QUALITIES: frozenset[str] = frozenset({"HIGH", "MEDIUM", "LOW"})
ALLOWED_BLUR_FILTER_TYPES: frozenset[str] = frozenset(
    {"FLAT", "TENT", "QUAD", "CUBIC", "GAUSS", "FAST_GAUSS", "CATROM", "MITCH"}
)

ALLOWED_MASK_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeBoxMask",
        "CompositorNodeEllipseMask",
        "CompositorNodeDoubleEdgeMask",
        "CompositorNodeIDMask",
        "CompositorNodeMaskToSDF",
        "CompositorNodeCryptomatte",
        "CompositorNodeCryptomatteV2",
        "CompositorNodeKeying",
        "CompositorNodeKeyingScreen",
        "CompositorNodeChannelMatte",
        "CompositorNodeChromaMatte",
        "CompositorNodeColorMatte",
        "CompositorNodeColorSpill",
        "CompositorNodeDiffMatte",
        "CompositorNodeDistanceMatte",
        "CompositorNodeLumaMatte",
    }
)

ALLOWED_TRANSFORM_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeTransform",
        "CompositorNodeTranslate",
        "CompositorNodeRotate",
        "CompositorNodeScale",
        "CompositorNodeFlip",
        "CompositorNodeCrop",
        "CompositorNodeDisplace",
        "CompositorNodeLensdist",
        "CompositorNodeMovieDistortion",
        "CompositorNodeCornerPin",
        "CompositorNodePlaneTrackDeform",
        "CompositorNodeStabilize",
        "CompositorNodeMapUV",
        "CompositorNodeRelativeToPixel",
    }
)

ALLOWED_FILTER_MODES: frozenset[str] = frozenset({"NEAREST", "BILINEAR", "BICUBIC"})
ALLOWED_RELATIVE_TO_PIXEL_DATA_TYPES: frozenset[str] = frozenset({"FLOAT", "VECTOR"})
ALLOWED_RELATIVE_TO_PIXEL_REF_DIMS: frozenset[str] = frozenset({"X", "Y", "GREATER", "SMALLER", "DIAGONAL"})

ALLOWED_GRAPH_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeGroup",
        "CompositorNodeCustomGroup",
    }
)

ALLOWED_EFFECT_OPERATIONS: frozenset[str] = frozenset({"add", "duplicate", "remove", "set_active", "move_to_index"})

ALLOWED_ROUTING_NODE_TYPES: frozenset[str] = frozenset(
    {
        "CompositorNodeSwitch",
        "CompositorNodeSplit",
        "CompositorNodeSwitchView",
        "CompositorNodeNormal",
        "CompositorNodeTrackPos",
    }
)

ALLOWED_SPLIT_AXES: frozenset[str] = frozenset({"X", "Y"})

ALL_ALLOWED_NODE_TYPES: frozenset[str] = (
    ALLOWED_INPUT_NODE_TYPES
    | ALLOWED_OUTPUT_NODE_TYPES
    | ALLOWED_COLOR_NODE_TYPES
    | ALLOWED_FX_NODE_TYPES
    | ALLOWED_MASK_NODE_TYPES
    | ALLOWED_TRANSFORM_NODE_TYPES
    | ALLOWED_GRAPH_NODE_TYPES
    | ALLOWED_ROUTING_NODE_TYPES
)
