"""Capability: Asset marking, tagging, and preview generation (FR-Asset-006)."""

from __future__ import annotations

import dataclasses

from modules.asset.src.contract_asset_protocol import IAssetMarkingProtocol
from modules.asset.src.taxonomy_asset_constant import (
    MAX_ASSET_TAG_LENGTH,
    MAX_ASSET_TAGS_PER_ASSET,
    VALID_ASSET_DATABLOCK_TYPES,
)
from modules.asset.src.taxonomy_asset_vo import AssetMarkRequestVO, AssetMetadataVO
from modules.asset.src.utility_asset_shared_resolver import resolve_gateway_command
from modules.gateway.src.contract_gateway_protocol import IGatewayClientProtocol
from modules.shared.src.taxonomy_core_vo import ErrorMessage, SuccessFlag


# ─── Block 1: Module Declaration ───
class AssetMarkingCapability(IAssetMarkingProtocol):
    """Blender asset marking, tagging, metadata, and preview capability."""

    def __init__(
        self,
        gateway_client: IGatewayClientProtocol | None = None,
    ) -> None:
        self.gateway_client = gateway_client

    # ─── Block 2: Module Contract ───
    async def mark_asset(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Mark a data-block as an asset and apply optional metadata/tags."""
        return await self._execute_marking_operation(request, "mark_asset")

    async def clear_asset(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Clear asset status from a data-block."""
        return await self._execute_marking_operation(request, "clear_asset")

    async def add_asset_tag(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Add a bounded tag to a marked asset."""
        request = self._normalize_single_tag(request)
        return await self._execute_marking_operation(request, "add_asset_tag")

    async def remove_asset_tag(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Remove a tag from a marked asset."""
        request = self._normalize_single_tag(request)
        return await self._execute_marking_operation(request, "remove_asset_tag")

    async def generate_asset_preview(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Generate a preview thumbnail for a marked asset."""
        return await self._execute_marking_operation(request, "generate_asset_preview")

    def _normalize_single_tag(self, request: AssetMarkRequestVO) -> AssetMarkRequestVO:
        """Normalize a single-tag request (tag fallback from tags, length check)."""
        tag = (request.tag or "").strip() or (request.tags[0].strip() if request.tags else "")
        if not tag or len(tag) > MAX_ASSET_TAG_LENGTH:
            raise ValueError(f"Invalid tag name: must be 1..{MAX_ASSET_TAG_LENGTH} chars")
        if not request.tag or request.tag != tag:
            return dataclasses.replace(request, tag=tag)
        return request

    # ─── Block 3: Module Helpers ───
    async def _execute_marking_operation(self, request: AssetMarkRequestVO, operation: str) -> AssetMetadataVO:
        datablock_type = str(request.datablock_type).upper()
        if datablock_type not in VALID_ASSET_DATABLOCK_TYPES:
            raise ValueError(f"Invalid datablock type: {request.datablock_type}")
        if not str(request.name).strip():
            raise ValueError("Target data-block name is required")
        if len(request.tags) > MAX_ASSET_TAGS_PER_ASSET:
            raise ValueError(f"Maximum {MAX_ASSET_TAGS_PER_ASSET} tags allowed")
        normalized_tags: list[str] = []
        for tag in request.tags:
            stripped_tag = tag.strip()
            if not stripped_tag or len(stripped_tag) > MAX_ASSET_TAG_LENGTH:
                raise ValueError(f"Invalid tag name: must be 1..{MAX_ASSET_TAG_LENGTH} chars")
            normalized_tags.append(stripped_tag)

        normalized_single_tag = request.tag.strip() if request.tag else None
        command: dict[str, object] = {
            "type": operation,
            "datablock_type": datablock_type,
            "name": str(request.name).strip(),
            "single_user": request.single_user,
            "tags": normalized_tags,
            "tag": normalized_single_tag,
            "preview": request.preview,
            "metadata": {
                "author": request.author,
                "description": request.description,
                "license": request.license,
                "copyright": request.copyright,
            },
        }
        return await resolve_gateway_command(
            self.gateway_client,
            command,
            lambda result: self._map_marking_result(request, operation, result),
            lambda msg: AssetMetadataVO(
                datablock_type=request.datablock_type,
                name=request.name,
                success=SuccessFlag(False),
                message=msg,
                error=ErrorMessage("gateway_unavailable"),
            ),
        )

    def _map_marking_result(
        self, request: AssetMarkRequestVO, operation: str, result: dict[str, object]
    ) -> AssetMetadataVO:
        """Map a gateway response into the marking state VO (binds result once for mypy)."""
        raw_tags = result.get("tags")
        return AssetMetadataVO(
            datablock_type=request.datablock_type,
            name=request.name,
            is_asset=bool(result.get("is_asset", operation != "clear_asset")),
            tags=tuple(str(t) for t in (raw_tags if raw_tags is not None else request.tags)),
            author=str(result["author"]) if result.get("author") is not None else request.author,
            description=str(result["description"]) if result.get("description") is not None else request.description,
            license=str(result["license"]) if result.get("license") is not None else request.license,
            copyright=str(result["copyright"]) if result.get("copyright") is not None else request.copyright,
            preview_available=bool(result.get("preview_available", request.preview)),
            success=SuccessFlag(bool(result.get("success", True))),
            message=str(result.get("message") or ""),
        )
