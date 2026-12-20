"""Asset shared resolver: common security path validation and gateway dispatch."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from typing import Any, TypeVar

from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogRequestVO,
    AssetFilePackRequestVO,
    AssetLibraryLinkRequestVO,
    AssetMarkRequestVO,
)
from modules.security.src.taxonomy_security_vo import AccessMode, PathValidationVO
from modules.shared.src.taxonomy_core_vo import AssetName, AssetType, FilePath, ResultLimit

logger = logging.getLogger("BlenderMCPServer")


R = TypeVar("R")

ASSET_ACTIONS: frozenset[str] = frozenset(
    {
        "search_assets",
        "get_provider_metadata",
        "download_asset",
        "extract_asset",
        "import_asset",
        "mark_asset",
        "clear_asset",
        "add_asset_tag",
        "remove_asset_tag",
        "generate_asset_preview",
        "create_catalog",
        "delete_catalog",
        "save_catalogs",
        "refresh_library",
        "install_bundle",
        "link_datablocks",
        "append_datablocks",
        "list_libraries",
        "pack_all",
        "unpack_all",
        "find_missing_files",
        "normalize_external_paths",
    }
)


async def resolve_gateway_command(
    gateway_client: Any,
    command: dict[str, object],
    result_mapper: Callable[[dict[str, Any]], R],
    unavailable_mapper: Callable[[str], R],
) -> R:
    """Dispatch a command through the gateway and map the response into a VO.

    Raises ValueError on validation-type errors and RuntimeError on
    generic gateway failures; returns an unavailable fallback when the
    gateway transport is not configured.
    """
    if gateway_client is None:
        return unavailable_mapper("Blender gateway is not configured")
    try:
        result = await gateway_client.execute_command(command)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("Asset management gateway operation %s failed: %s", command.get("type"), exc)
        raise RuntimeError(f"Gateway operation failed: {exc}") from exc

    if isinstance(result, dict) and result.get("status") == "error":
        err_msg = str(result.get("message", "Blender operation failed"))
        if result.get("error_type") == "validation" or any(
            token in err_msg.lower() for token in ("not found", "not marked", "invalid", "does not exist")
        ):
            raise ValueError(err_msg)
        raise RuntimeError(err_msg)

    return result_mapper(result if isinstance(result, dict) else {})


async def validate_asset_path(
    security_validator: Any,
    target_path: str,
    access_mode: AccessMode,
    context: str,
) -> None:
    """Validate a path through the security policy when a validator is available."""
    if security_validator is None:
        return
    validation = await security_validator.validate_path(
        PathValidationVO(
            target_path=target_path,
            access_mode=access_mode,
            operation_context=context,
        )
    )
    if not validation.allowed:
        raise ValueError(validation.denial_reason or f"Path rejected by security policy: {target_path}")


def build_asset_management_request(action_name: str, params: Mapping[str, object]) -> object:
    """Build an FR-006..009 asset management request VO from a surface action dict."""
    marking_ops = {
        "mark_asset": "mark",
        "clear_asset": "clear",
        "add_asset_tag": "tag_add",
        "remove_asset_tag": "tag_remove",
        "generate_asset_preview": "screenshot_preview",
    }
    if action_name in marking_ops:
        raw_tags = params.get("tags", [])
        tags = tuple(str(t) for t in raw_tags) if isinstance(raw_tags, (list, tuple)) else ()
        return AssetMarkRequestVO(
            datablock_type=AssetType(str(params.get("datablock_type", "OBJECT"))),
            name=AssetName(str(params.get("name", ""))),
            operation=marking_ops[action_name],
            single_user=bool(params.get("single_user", False)),
            tags=tags,
            tag=str(params["tag"]) if params.get("tag") is not None else None,
            author=str(params["author"]) if params.get("author") is not None else None,
            description=str(params["description"]) if params.get("description") is not None else None,
            license=str(params["license"]) if params.get("license") is not None else None,
            copyright=str(params["copyright"]) if params.get("copyright") is not None else None,
            preview=bool(params.get("preview", False)),
        )

    catalog_ops = {
        "create_catalog": "create",
        "delete_catalog": "delete",
        "save_catalogs": "save",
        "refresh_library": "refresh",
        "install_bundle": "install_bundle",
    }
    if action_name in catalog_ops:
        return AssetCatalogRequestVO(
            operation=catalog_ops[action_name],
            catalog_path=str(params["catalog_path"]) if params.get("catalog_path") is not None else None,
            catalog_uuid=str(params["catalog_uuid"]) if params.get("catalog_uuid") is not None else None,
            library_name=str(params["library_name"]) if params.get("library_name") is not None else None,
            bundle_path=FilePath(str(params["bundle_path"])) if params.get("bundle_path") is not None else None,
        )

    library_ops = {
        "link_datablocks": "link",
        "append_datablocks": "append",
        "list_libraries": "list_libraries",
    }
    if action_name in library_ops:
        raw_names = params.get("item_names", [])
        names = tuple(str(n) for n in raw_names) if isinstance(raw_names, (list, tuple)) else ()
        return AssetLibraryLinkRequestVO(
            filepath=FilePath(str(params.get("filepath", ""))),
            category=str(params.get("category", "objects")),
            item_names=names,
            operation=library_ops[action_name],
            link=bool(params.get("link", action_name == "link_datablocks")),
            limit=ResultLimit(int(str(params.get("limit", 100)))),
        )

    packing_ops = {
        "pack_all": "pack_all",
        "unpack_all": "unpack_all",
        "find_missing_files": "find_missing_files",
        "normalize_external_paths": "normalize_paths",
    }
    if action_name in packing_ops:
        return AssetFilePackRequestVO(
            operation=packing_ops[action_name],
            unpack_method=str(params.get("unpack_method", "USE_LOCAL")),
            target_directory=(
                FilePath(str(params["target_directory"])) if params.get("target_directory") is not None else None
            ),
            item_id=str(params["item_id"]) if params.get("item_id") is not None else None,
            path_mode=str(params.get("path_mode", "relative")),
        )

    raise ValueError(f"Unsupported asset action: {action_name}")
