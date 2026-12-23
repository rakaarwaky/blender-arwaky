"""Dispatcher taxonomy — Asset management action schema constants (FR-006..009).

Taxonomy layer: pure constants only — no functions, loops, classes, or I/O.
"""

from __future__ import annotations

ASSET_MANAGEMENT_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "mark_asset": {
        "description": "Mark a Blender datablock as an asset with optional tags and metadata",
        "parameters": {
            "datablock_type": {"type": "string", "required": False, "default": "OBJECT"},
            "name": {"type": "string", "required": True},
            "single_user": {"type": "boolean", "required": False, "default": False},
            "tags": {"type": "array[string]", "required": False},
            "author": {"type": "string", "required": False},
            "description": {"type": "string", "required": False},
            "license": {"type": "string", "required": False},
            "copyright": {"type": "string", "required": False},
            "preview": {"type": "boolean", "required": False, "default": False},
        },
    },
    "clear_asset": {
        "description": "Clear asset mark from a Blender datablock",
        "parameters": {
            "datablock_type": {"type": "string", "required": False, "default": "OBJECT"},
            "name": {"type": "string", "required": True},
        },
    },
    "add_asset_tag": {
        "description": "Add a tag to a marked Blender asset",
        "parameters": {
            "datablock_type": {"type": "string", "required": False, "default": "OBJECT"},
            "name": {"type": "string", "required": True},
            "tag": {"type": "string", "required": True},
        },
    },
    "remove_asset_tag": {
        "description": "Remove a tag from a marked Blender asset",
        "parameters": {
            "datablock_type": {"type": "string", "required": False, "default": "OBJECT"},
            "name": {"type": "string", "required": True},
            "tag": {"type": "string", "required": True},
        },
    },
    "generate_asset_preview": {
        "description": "Generate a preview thumbnail for a marked Blender asset",
        "parameters": {
            "datablock_type": {"type": "string", "required": False, "default": "OBJECT"},
            "name": {"type": "string", "required": True},
        },
    },
    "create_catalog": {
        "description": "Create an asset catalog at the given hierarchical path",
        "parameters": {
            "catalog_path": {"type": "string", "required": True},
        },
    },
    "delete_catalog": {
        "description": "Delete an asset catalog by UUID",
        "parameters": {
            "catalog_uuid": {"type": "string", "required": True},
        },
    },
    "save_catalogs": {
        "description": "Save asset catalog changes atomically",
        "parameters": {},
    },
    "refresh_library": {
        "description": "Refresh asset library listings",
        "parameters": {
            "library_name": {"type": "string", "required": False},
        },
    },
    "install_bundle": {
        "description": "Install an asset bundle into a validated library directory",
        "parameters": {
            "bundle_path": {"type": "string", "required": True},
            "library_name": {"type": "string", "required": False},
        },
    },
    "link_datablocks": {
        "description": "Link datablocks from an external .blend file",
        "parameters": {
            "filepath": {"type": "string", "required": True},
            "category": {"type": "string", "required": False, "default": "objects"},
            "item_names": {"type": "array[string]", "required": True},
        },
    },
    "append_datablocks": {
        "description": "Append datablocks from an external .blend file",
        "parameters": {
            "filepath": {"type": "string", "required": True},
            "category": {"type": "string", "required": False, "default": "objects"},
            "item_names": {"type": "array[string]", "required": True},
        },
    },
    "list_libraries": {
        "description": "List configured Blender asset libraries",
        "parameters": {
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    "pack_all": {
        "description": "Pack all external files into the current .blend file",
        "parameters": {},
    },
    "unpack_all": {
        "description": "Unpack external files to a validated target directory",
        "parameters": {
            "unpack_method": {"type": "string", "required": False, "default": "USE_LOCAL"},
            "target_directory": {"type": "string", "required": False},
        },
    },
    "find_missing_files": {
        "description": "Find missing external file dependencies in a directory",
        "parameters": {
            "target_directory": {"type": "string", "required": True},
        },
    },
    "normalize_external_paths": {
        "description": "Normalize external dependency paths to relative or absolute",
        "parameters": {
            "path_mode": {"type": "string", "required": False, "default": "relative"},
        },
    },
}
