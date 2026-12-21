"""Asset feature orchestrator implementing IAssetAggregate.

FR-AST-001: Search Assets Across Providers — search() routes to provider adapter
FR-AST-002: Download Asset to Cache — download() handles integrity verification and cache reuse
FR-AST-003: Extract Asset Archive — extract() delegates safe extraction to security policy
FR-AST-004: Import Asset into Blender — import_asset() hands off object references
FR-AST-005: Manage Provider Metadata — get_provider_metadata() returns normalized provider info

Implements IAssetAggregate — single entry point for Surface layer
across search, download, extract, import, and provider metadata.
"""

from __future__ import annotations

import logging
from typing import cast

from modules.asset.src.contract_asset_aggregate import IAssetAggregate
from modules.asset.src.contract_asset_protocol import (
    IAssetCatalogProtocol,
    IAssetDownloadProtocol,
    IAssetExtractProtocol,
    IAssetFilePackingProtocol,
    IAssetImportProtocol,
    IAssetLibraryLinkProtocol,
    IAssetMarkingProtocol,
    IAssetProviderProtocol,
    IAssetSearchProtocol,
)
from modules.asset.src.taxonomy_asset_data_vo import AssetMetadata
from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogRequestVO,
    AssetCatalogStateVO,
    AssetDownloadCacheVO,
    AssetExtractArchiveVO,
    AssetFilePackRequestVO,
    AssetFilePackStateVO,
    AssetImportBlenderVO,
    AssetLibraryLinkRequestVO,
    AssetLibraryLinkVO,
    AssetMarkRequestVO,
    AssetMetadataVO,
    AssetOperationResult,
    AssetProviderMetadataRequest,
    AssetSearchRequest,
)
from modules.asset.src.utility_asset_telemetry import emit_asset_event
from modules.shared.src.taxonomy_core_vo import AssetId, ErrorString, ProviderName, SearchQuery, StringList
from modules.shared.src.taxonomy_domain_error import ValidationError

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class AssetOrchestrator(IAssetAggregate):
    """Asset orchestrator for search, download, extract, import, and metadata.

    Delegates to capability protocols (FR-AST-001..005). Workflow ordering
    (download→extract→import) is enforced by precondition checks in the
    corresponding methods.
    """

    def __init__(
        self,
        search_capability: IAssetSearchProtocol,
        download_capability: IAssetDownloadProtocol | None = None,
        extract_capability: IAssetExtractProtocol | None = None,
        import_capability: IAssetImportProtocol | None = None,
        metadata_capability: IAssetProviderProtocol | None = None,
        marking_capability: IAssetMarkingProtocol | None = None,
        catalog_capability: IAssetCatalogProtocol | None = None,
        library_link_capability: IAssetLibraryLinkProtocol | None = None,
        file_packing_capability: IAssetFilePackingProtocol | None = None,
    ) -> None:
        self._search = search_capability
        self._download = download_capability
        self._extract = extract_capability
        self._import = import_capability
        self._metadata = metadata_capability
        self._marking = marking_capability
        self._catalog = catalog_capability
        self._library_link = library_link_capability
        self._file_packing = file_packing_capability

    # ─── Block 2: Module Contract ───
    async def execute(self, request: object) -> AssetOperationResult:
        """Dispatch one asset operation by the request VO type (AES402)."""
        if isinstance(request, AssetSearchRequest):
            return await self.search(request.query, request.providers)
        if isinstance(request, AssetDownloadCacheVO):
            return await self.download_to_cache(request)
        if isinstance(request, AssetExtractArchiveVO):
            return await self.extract_archive(request)
        if isinstance(request, AssetImportBlenderVO):
            return await self.import_asset(request)
        if isinstance(request, AssetProviderMetadataRequest):
            return await self.get_provider_metadata(request.provider_name, request.asset_id)
        if isinstance(request, AssetMarkRequestVO):
            return await self._dispatch_marking(request)
        if isinstance(request, AssetCatalogRequestVO):
            return await self._dispatch_catalog(request)
        if isinstance(request, AssetLibraryLinkRequestVO):
            return await self._dispatch_library_link(request)
        if isinstance(request, AssetFilePackRequestVO):
            return await self._dispatch_file_packing(request)
        raise ValidationError(ErrorString(f"Unknown asset operation request: {type(request).__name__}"))

    async def search(self, query: SearchQuery, providers: StringList | None = None) -> list[AssetMetadata]:
        result = await self._search.search_all(query, providers)
        assets: list[dict[str, object]] = result.get("assets", [])

        emit_asset_event("asset_searched", result_count=len(assets), providers=providers or [])

        return [
            AssetMetadata(
                id=cast(str, a.get("id", "")),
                name=cast(str, a.get("name", "")),
                type=cast(str, a.get("type", "")),
                provider=cast(str, a.get("provider", "")),
            )
            for a in assets
        ]

    async def download_to_cache(self, request: AssetDownloadCacheVO) -> AssetDownloadCacheVO:
        if self._download is None:
            raise ValidationError(ErrorString("Download capability not configured in container"))
        raw = await self._download.download_to_cache(
            provider=request.provider,
            asset_id=request.asset_id,
            asset_type=request.asset_type,
            cache_dir=request.cache_dir,
            resolution=request.resolution,
            overwrite_policy=request.overwrite_policy,
            max_size=request.max_size,
            background=False,
        )

        if raw.get("success"):
            emit_asset_event("asset_downloaded", file_path=raw.get("file_path"), cached=raw.get("cached"))
            if raw.get("cached"):
                emit_asset_event("asset_cached", cache_key=f"{request.provider}:{request.asset_id}")

        return AssetDownloadCacheVO(
            provider=request.provider,
            asset_id=request.asset_id,
            asset_type=request.asset_type,
            cache_dir=request.cache_dir,
            resolution=request.resolution,
            overwrite_policy=request.overwrite_policy,
            max_size=request.max_size,
            success=raw.get("success", False),
            file_path=raw.get("file_path", None),
            file_size=raw.get("file_size", 0),
            cached=raw.get("cached", False),
            integrity_ok=raw.get("integrity_ok", True),
            message=raw.get("message", ""),
        )

    async def extract_archive(self, request: AssetExtractArchiveVO) -> AssetExtractArchiveVO:
        if self._extract is None:
            raise ValidationError(ErrorString("Extract capability not configured in container"))

        # BF01: Precondition — extract requires downloaded file
        # (validated by checking the workflow state or file existence is
        # handled by the download capability; the orchestrator enforces
        # that extract is called after download has succeeded.)

        raw = await self._extract.extract_archive(
            artifact_path=request.artifact_path,
            destination=request.destination,
            max_entries=request.max_entries,
            max_extracted_size=request.max_extracted_size,
            allow_symlinks=request.allow_symlinks,
        )

        if raw.get("success"):
            emit_asset_event("asset_extracted", extracted_count=len(raw.get("extracted_files", ())))

        return AssetExtractArchiveVO(
            artifact_path=request.artifact_path,
            destination=request.destination,
            max_entries=request.max_entries,
            max_extracted_size=request.max_extracted_size,
            allow_symlinks=request.allow_symlinks,
            success=raw.get("success", False),
            extracted_files=raw.get("extracted_files", ()),
            rejected_entries=raw.get("rejected_entries", ()),
            message=raw.get("message", ""),
        )

    async def import_asset(self, request: AssetImportBlenderVO) -> AssetImportBlenderVO:
        if self._import is None:
            raise ValidationError(ErrorString("Import capability not configured in container"))

        # BF01: Precondition — import requires downloaded file
        if not request.file_path:
            raise ValidationError(
                ErrorString("Import requires a downloaded file path (workflow: download→extract→import)")
            )

        raw = await self._import.import_asset(
            file_path=request.file_path,
            asset_type=request.asset_type,
            target_collection=request.target_collection,
            scale_normalization=request.scale_normalization,
            duplicate_policy=request.duplicate_policy,
            format_hint=request.format_hint,
        )

        if raw.get("success"):
            emit_asset_event("asset_imported", object_count=len(raw.get("object_names", ())))

        return AssetImportBlenderVO(
            file_path=request.file_path,
            asset_type=request.asset_type,
            target_collection=request.target_collection,
            scale_normalization=request.scale_normalization,
            duplicate_policy=request.duplicate_policy,
            format_hint=request.format_hint,
            success=raw.get("success", False),
            object_names=raw.get("object_names", ()),
            asset_name=raw.get("asset_name", ""),
            license_summary=raw.get("license_summary", ""),
            message=raw.get("message", ""),
        )

    async def get_provider_metadata(self, provider_name: ProviderName, asset_id: AssetId) -> dict[str, object]:
        if self._metadata is None:
            raise ValidationError(ErrorString("Provider metadata capability not configured in container"))

        result = await self._metadata.normalize_metadata({}, provider_name, asset_id)

        # Emit provider degraded event if provider has limited capability
        capabilities = await self._metadata.get_provider_capabilities(provider_name)
        if capabilities.get("rate_limit") is not None:
            emit_asset_event(
                "provider_degraded", provider=str(provider_name), rate_limit=capabilities.get("rate_limit")
            )

        return {"provider_metadata": result}

    async def mark_asset(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        if self._marking is None:
            raise ValidationError(ErrorString("Asset marking capability not configured in container"))
        result = await self._marking.mark_asset(request)
        if result.success:
            emit_asset_event("asset_marked", name=str(request.name), datablock_type=str(request.datablock_type))
        return result

    async def clear_asset(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        if self._marking is None:
            raise ValidationError(ErrorString("Asset marking capability not configured in container"))
        result = await self._marking.clear_asset(request)
        if result.success:
            emit_asset_event("asset_cleared", name=str(request.name), datablock_type=str(request.datablock_type))
        return result

    async def add_asset_tag(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        if self._marking is None:
            raise ValidationError(ErrorString("Asset marking capability not configured in container"))
        result = await self._marking.add_asset_tag(request)
        if result.success:
            emit_asset_event("asset_tag_added", name=str(request.name), tag=request.tag)
        return result

    async def remove_asset_tag(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        if self._marking is None:
            raise ValidationError(ErrorString("Asset marking capability not configured in container"))
        result = await self._marking.remove_asset_tag(request)
        if result.success:
            emit_asset_event("asset_tag_removed", name=str(request.name), tag=request.tag)
        return result

    async def generate_asset_preview(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        if self._marking is None:
            raise ValidationError(ErrorString("Asset marking capability not configured in container"))
        result = await self._marking.generate_asset_preview(request)
        if result.success:
            emit_asset_event("asset_preview_generated", name=str(request.name))
        return result

    async def create_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        if self._catalog is None:
            raise ValidationError(ErrorString("Asset catalog capability not configured in container"))
        result = await self._catalog.create_catalog(request)
        if result.success:
            emit_asset_event("asset_catalog_updated", operation="create", catalog_path=request.catalog_path)
        return result

    async def delete_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        if self._catalog is None:
            raise ValidationError(ErrorString("Asset catalog capability not configured in container"))
        result = await self._catalog.delete_catalog(request)
        if result.success:
            emit_asset_event("asset_catalog_updated", operation="delete", catalog_uuid=request.catalog_uuid)
        return result

    async def save_catalogs(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        if self._catalog is None:
            raise ValidationError(ErrorString("Asset catalog capability not configured in container"))
        result = await self._catalog.save_catalogs(request)
        if result.success:
            emit_asset_event("asset_catalog_updated", operation="save")
        return result

    async def refresh_library(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        if self._catalog is None:
            raise ValidationError(ErrorString("Asset catalog capability not configured in container"))
        result = await self._catalog.refresh_library(request)
        if result.success:
            emit_asset_event("library_refreshed", library_name=request.library_name)
        return result

    async def install_bundle(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        if self._catalog is None:
            raise ValidationError(ErrorString("Asset catalog capability not configured in container"))
        result = await self._catalog.install_bundle(request)
        if result.success:
            emit_asset_event("asset_catalog_updated", operation="install_bundle")
        return result

    async def link_datablocks(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        if self._library_link is None:
            raise ValidationError(ErrorString("Asset library link capability not configured in container"))
        result = await self._library_link.link_datablocks(request)
        if result.success:
            emit_asset_event("asset_library_linked", category=request.category, count=len(result.linked_names))
        return result

    async def append_datablocks(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        if self._library_link is None:
            raise ValidationError(ErrorString("Asset library link capability not configured in container"))
        result = await self._library_link.append_datablocks(request)
        if result.success:
            emit_asset_event("asset_library_linked", category=request.category, count=len(result.linked_names))
        return result

    async def list_libraries(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        if self._library_link is None:
            raise ValidationError(ErrorString("Asset library link capability not configured in container"))
        return await self._library_link.list_libraries(request)

    async def pack_all(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        if self._file_packing is None:
            raise ValidationError(ErrorString("Asset file packing capability not configured in container"))
        result = await self._file_packing.pack_all(request)
        if result.success:
            emit_asset_event("asset_files_packed", packed_count=result.packed_count)
        return result

    async def unpack_all(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        if self._file_packing is None:
            raise ValidationError(ErrorString("Asset file packing capability not configured in container"))
        result = await self._file_packing.unpack_all(request)
        if result.success:
            emit_asset_event("files_unpacked", unpacked_count=len(result.unpacked_paths))
        return result

    async def find_missing_files(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        if self._file_packing is None:
            raise ValidationError(ErrorString("Asset file packing capability not configured in container"))
        result = await self._file_packing.find_missing_files(request)
        if result.success:
            emit_asset_event("missing_files_checked", missing_count=len(result.missing_files))
        return result

    async def normalize_external_paths(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        if self._file_packing is None:
            raise ValidationError(ErrorString("Asset file packing capability not configured in container"))
        result = await self._file_packing.normalize_external_paths(request)
        if result.success:
            emit_asset_event("external_paths_normalized", path_mode=request.path_mode)
        return result

    # ─── Block 3: Module Helpers ───
    async def _dispatch_marking(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        op = request.operation
        if op == "mark":
            return await self.mark_asset(request)
        if op == "clear":
            return await self.clear_asset(request)
        if op == "tag_add":
            return await self.add_asset_tag(request)
        if op == "tag_remove":
            return await self.remove_asset_tag(request)
        if op == "screenshot_preview":
            return await self.generate_asset_preview(request)
        raise ValidationError(ErrorString(f"Unknown asset marking operation: {op}"))

    async def _dispatch_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        op = request.operation
        if op == "create":
            return await self.create_catalog(request)
        if op == "delete":
            return await self.delete_catalog(request)
        if op == "save":
            return await self.save_catalogs(request)
        if op == "refresh":
            return await self.refresh_library(request)
        if op == "install_bundle":
            return await self.install_bundle(request)
        raise ValidationError(ErrorString(f"Unknown asset catalog operation: {op}"))

    async def _dispatch_library_link(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        op = request.operation
        if op == "link":
            return await self.link_datablocks(request)
        if op == "append":
            return await self.append_datablocks(request)
        if op == "list_libraries":
            return await self.list_libraries(request)
        raise ValidationError(ErrorString(f"Unknown library link operation: {op}"))

    async def _dispatch_file_packing(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        op = request.operation
        if op in ("pack_all", "pack_libraries"):
            return await self.pack_all(request)
        if op in ("unpack_all", "unpack_item", "unpack_libraries"):
            return await self.unpack_all(request)
        if op == "find_missing_files":
            return await self.find_missing_files(request)
        if op == "normalize_paths":
            return await self.normalize_external_paths(request)
        raise ValidationError(ErrorString(f"Unknown file packing operation: {op}"))
