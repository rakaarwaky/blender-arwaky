"""Capability: External .blend library link and append (FR-Asset-008)."""

from __future__ import annotations

from typing import Any

from modules.asset.src.contract_asset_protocol import IAssetLibraryLinkProtocol
from modules.asset.src.taxonomy_asset_constant import (
    MAX_LIBRARY_ITEM_NAMES,
    MAX_LIBRARY_LIST_LIMIT,
    MIN_LIBRARY_LIST_LIMIT,
    VALID_LIBRARY_CATEGORIES,
)
from modules.asset.src.taxonomy_asset_vo import AssetLibraryLinkRequestVO, AssetLibraryLinkVO
from modules.asset.src.utility_asset_shared_resolver import resolve_gateway_command, validate_asset_path
from modules.gateway.src.contract_gateway_protocol import IGatewayClientProtocol
from modules.security.src.contract_security_protocol import IValidatePathProtocol
from modules.security.src.taxonomy_security_vo import AccessMode
from modules.shared.src.taxonomy_core_vo import ErrorMessage, SuccessFlag


# ─── Block 1: Module Declaration ───
class AssetLibraryLinkCapability(IAssetLibraryLinkProtocol):
    """Blender external .blend library linking, appending, and listing."""

    def __init__(
        self,
        gateway_client: IGatewayClientProtocol | None = None,
        security_validator: IValidatePathProtocol | None = None,
    ) -> None:
        self.gateway_client = gateway_client
        self.security_validator = security_validator

    # ─── Block 2: Module Contract ───
    async def link_datablocks(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        """Link data-blocks from an external .blend file."""
        return await self._execute_library_operation(request, "link_datablocks")

    async def append_datablocks(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        """Append data-blocks from an external .blend file."""
        return await self._execute_library_operation(request, "append_datablocks")

    async def list_libraries(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        """List linked external libraries within a bounded limit."""
        if not (MIN_LIBRARY_LIST_LIMIT <= int(request.limit) <= MAX_LIBRARY_LIST_LIMIT):
            raise ValueError(f"limit must be {MIN_LIBRARY_LIST_LIMIT}..{MAX_LIBRARY_LIST_LIMIT}")
        command: dict[str, object] = {
            "type": "list_libraries",
            "limit": int(request.limit),
        }
        return await resolve_gateway_command(
            self.gateway_client,
            command,
            lambda result: self._map_library_result(request, request.category, result, request.link),
            lambda msg: AssetLibraryLinkVO(
                filepath=request.filepath,
                category=request.category,
                link=request.link,
                success=SuccessFlag(False),
                message=msg,
                error=ErrorMessage("gateway_unavailable"),
            ),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute_library_operation(
        self, request: AssetLibraryLinkRequestVO, operation: str
    ) -> AssetLibraryLinkVO:
        filepath = str(request.filepath or "").strip()
        if not filepath or not filepath.lower().endswith(".blend"):
            raise ValueError(f"Valid .blend filepath is required: {filepath}")
        await validate_asset_path(self.security_validator, filepath, AccessMode.READ, operation)

        normalized_category = request.category.strip().lower()
        if normalized_category not in VALID_LIBRARY_CATEGORIES:
            raise ValueError(f"Invalid category: {request.category}")
        if not request.item_names or len(request.item_names) > MAX_LIBRARY_ITEM_NAMES:
            raise ValueError(f"item_names must contain 1..{MAX_LIBRARY_ITEM_NAMES} entries")
        if any(not item.strip() for item in request.item_names):
            raise ValueError("item_names cannot contain empty entries")

        expected_link = operation == "link_datablocks"
        command: dict[str, object] = {
            "type": operation,
            "filepath": filepath,
            "category": normalized_category,
            "item_names": list(request.item_names),
            "link": expected_link,
            "limit": int(request.limit),
        }
        return await resolve_gateway_command(
            self.gateway_client,
            command,
            lambda result: self._map_library_result(request, normalized_category, result, expected_link),
            lambda msg: AssetLibraryLinkVO(
                filepath=request.filepath,
                category=normalized_category,
                link=expected_link,
                success=SuccessFlag(False),
                message=msg,
                error=ErrorMessage("gateway_unavailable"),
            ),
        )

    def _map_library_result(
        self, request: AssetLibraryLinkRequestVO, normalized_category: str, result: dict[str, Any], expected_link: bool
    ) -> AssetLibraryLinkVO:
        return AssetLibraryLinkVO(
            filepath=request.filepath,
            category=normalized_category,
            linked_names=tuple(str(n) for n in (result.get("linked_names") or [])),
            libraries=tuple(
                {"name": str(lib.get("name") or ""), "path": str(lib.get("path") or "")}
                for lib in (result.get("libraries") or [])
                if isinstance(lib, dict)
            ),
            link=bool(result["link"]) if result.get("link") is not None else expected_link,
            success=SuccessFlag(bool(result.get("success", True))),
            message=str(result.get("message") or ""),
        )
