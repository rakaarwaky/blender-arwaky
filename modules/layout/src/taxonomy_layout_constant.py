"""Layout taxonomy constants and validation allowlists."""

from __future__ import annotations

# Bounds for FR-Layout-001 scene inspection pagination.
MIN_INSPECTION_LIMIT: int = 1
MAX_INSPECTION_LIMIT: int = 1000
DEFAULT_INSPECTION_LIMIT: int = 100

VALID_DETAIL_LEVELS: frozenset[str] = frozenset({"standard", "verbose"})

# Bounds for FR-Layout-002 collection naming.
MIN_COLLECTION_NAME_LENGTH: int = 1
MAX_COLLECTION_NAME_LENGTH: int = 128

DEFAULT_CLEANUP_SCOPE: str = "ORPHANS"
CLEANUP_SCOPES: frozenset[str] = frozenset(
    {
        "ORPHANS",
        "EMPTY_COLLECTIONS",
        "ALL_UNPROTECTED",
    }
)

VALID_WORKSPACES: frozenset[str] = frozenset(
    {
        "Layout",
        "Modeling",
        "Sculpting",
        "Shading",
        "Animation",
        "Rendering",
        "Compositing",
    }
)

VALID_SPACE_TYPES: frozenset[str] = frozenset(
    {
        "VIEW_3D",
        "NODE_EDITOR",
        "IMAGE_EDITOR",
        "DOPESHEET_EDITOR",
        "GRAPH_EDITOR",
        "PROPERTIES",
        "OUTLINER",
    }
)

VALID_SPLIT_DIRECTIONS: frozenset[str] = frozenset({"HORIZONTAL", "VERTICAL"})
MIN_SPLIT_FACTOR: float = 0.1
MAX_SPLIT_FACTOR: float = 0.9

VALID_SHADING_MODES: frozenset[str] = frozenset({"WIREFRAME", "SOLID", "MATERIAL", "RENDERED"})
VALID_VIEW_PERSPECTIVES: frozenset[str] = frozenset({"PERSP", "ORTHO", "CAMERA"})
MIN_VIEW_DISTANCE: float = 0.01
MAX_VIEW_DISTANCE: float = 100000.0

PROTECTED_OBJECT_TYPES: frozenset[str] = frozenset({"CAMERA", "LIGHT"})
