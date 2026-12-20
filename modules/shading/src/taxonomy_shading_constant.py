"""Shading domain constants and validation bounds."""

from __future__ import annotations

MATERIAL_SUPPORTED_OBJECT_TYPES: frozenset[str] = frozenset(
    {
        "MESH",
        "CURVE",
        "SURFACE",
        "FONT",
        "META",
    }
)

MAX_MATERIAL_NAME_LENGTH: int = 128
MAX_LIST_LIMIT: int = 1000
MAX_SLOT_INDEX: int = 1024
MAX_SHADER_NODES: int = 512

IOR_MIN: float = 1.0
IOR_MAX: float = 3.0
EMISSION_STRENGTH_MAX: float = 10000.0

LIGHT_LINKING_ROLES: frozenset[str] = frozenset({"RECEIVER", "BLOCKER"})
LIGHT_LINKING_STATES: frozenset[str] = frozenset({"INCLUDE", "EXCLUDE"})

ALLOWED_SHADER_NODE_TYPES: frozenset[str] = frozenset(
    {
        "ShaderNodeAddShader",
        "ShaderNodeAmbientOcclusion",
        "ShaderNodeBackground",
        "ShaderNodeBrightContrast",
        "ShaderNodeBsdfDiffuse",
        "ShaderNodeBsdfGlass",
        "ShaderNodeBsdfGlossy",
        "ShaderNodeBsdfPrincipled",
        "ShaderNodeBsdfRefraction",
        "ShaderNodeBsdfTranslucent",
        "ShaderNodeBsdfTransparent",
        "ShaderNodeBump",
        "ShaderNodeCombineColor",
        "ShaderNodeEmission",
        "ShaderNodeFresnel",
        "ShaderNodeGamma",
        "ShaderNodeHueSaturation",
        "ShaderNodeInvert",
        "ShaderNodeLayerWeight",
        "ShaderNodeMapping",
        "ShaderNodeMath",
        "ShaderNodeMix",
        "ShaderNodeMixShader",
        "ShaderNodeNormalMap",
        "ShaderNodeOutputMaterial",
        "ShaderNodeRGB",
        "ShaderNodeSeparateColor",
        "ShaderNodeSubsurfaceScattering",
        "ShaderNodeTexBrick",
        "ShaderNodeTexChecker",
        "ShaderNodeTexCoord",
        "ShaderNodeTexEnvironment",
        "ShaderNodeTexGradient",
        "ShaderNodeTexImage",
        "ShaderNodeTexMagic",
        "ShaderNodeTexMusgrave",
        "ShaderNodeTexNoise",
        "ShaderNodeTexSky",
        "ShaderNodeTexVoronoi",
        "ShaderNodeTexWave",
        "ShaderNodeValToRGB",
        "ShaderNodeValue",
        "ShaderNodeVectorMath",
        "ShaderNodeVolumeAbsorption",
        "ShaderNodeVolumePrincipled",
        "ShaderNodeVolumeScatter",
    }
)
