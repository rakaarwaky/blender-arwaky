"""Asset domain contracts (ABC based, merged).

Merged from:
  - contract_asset_download_protocol (FR-AST-002: Download Asset to Cache)
  - contract_asset_extract_protocol (FR-AST-003: Extract Asset Archive)
  - contract_asset_import_protocol (FR-AST-004: Import Asset into Blender)
  - contract_asset_provider_connection_protocol (FR-AST-001: Provider connection)
  - contract_asset_provider_protocol (FR-AST-005: Manage Provider Metadata)
  - contract_asset_search_protocol (FR-AST-001: Search Assets Across Providers)

AES Contract layer — pure ABC definitions, no implementation.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.asset.src.taxonomy_asset_metadata_vo import ProviderMetadataVO
from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogRequestVO,
    AssetCatalogStateVO,
    AssetFilePackRequestVO,
    AssetFilePackStateVO,
    AssetLibraryLinkRequestVO,
    AssetLibraryLinkVO,
    AssetMarkRequestVO,
    AssetMetadataVO,
)
from modules.shared.src.taxonomy_core_vo import (
    AssetCollectionName,
    AssetFormatHint,
    AssetId,
    AssetType,
    AssetTypeFilter,
    DuplicatePolicy,
    FilePath,
    MaxSize,
    NextPageToken,
    ProviderName,
    ResolutionPreference,
    ResultLimit,
    ScaleNormalization,
    SearchQuery,
)


class IAssetDownloadProtocol(ABC):
    """Protocol for downloading asset files to local cache.

    FR-AST-002: Validates cache destination through security policy,
    reuses valid cached artifact, writes temporary artifact then finalizes
    atomically, verifies integrity checksum when available, coordinates
    large downloads through job feature.
    """

    @abstractmethod
    async def download_to_cache(
        self,
        provider: ProviderName,
        asset_id: AssetId,
        asset_type: AssetType,
        cache_dir: FilePath,
        resolution: ResolutionPreference | None = None,
        overwrite_policy: DuplicatePolicy | None = None,
        max_size: MaxSize | None = None,
        background: bool = False,
    ) -> dict[str, object]:
        """Download asset file from provider into local cache.

        FR-AST-002: Cache location from configuration; paths validated
        through security policy. Existing cached artifact follows configured
        overwrite policy (reuse, overwrite, unique variant). Integrity
        checksum verified when provider supplies one. Large downloads
        submitted through job feature with task reference returned.

        Args:
            provider: Provider identifier.
            asset_id: Asset identifier from provider.
            asset_type: Type of asset being downloaded.
            cache_dir: Cache directory from configuration.
            resolution: Optional resolution preference.
            overwrite_policy: reuse/overwrite/unique variant.
            max_size: Maximum download size limit.
            background: Whether to submit as background job.

        Returns:
            Dict with success indicator, local artifact reference,
            downloaded size, cache status, integrity status, and message;
            or task reference when submitted as background download.
        """
        ...


class IAssetExtractProtocol(ABC):
    """Protocol for extracting archive artifacts into cache.

    FR-AST-003: Delegates all archive safety decisions to security
    policy feature: entry path validation, traversal rejection, depth/size
    and entry count limits, symbolic link and hard link policy.
    Never implements path traversal protection locally.
    """

    @abstractmethod
    async def extract_archive(
        self,
        artifact_path: FilePath,
        destination: FilePath,
        max_entries: int = 1000,
        max_extracted_size: int = 1073741824,
        allow_symlinks: bool = False,
    ) -> dict[str, object]:
        """Extract downloaded archive under security policy supervision.

        FR-AST-003: Extraction destination validated through security
        policy before entry writing. Rejected entries reported

        without exposing unsafe target paths in raw form. Partial
        extraction cleaned up on failure. Nested archives follow same
        security supervision.

        Args:
            artifact_path: Path to the archive file to extract.
            destination: Extraction destination within allowed directories.
            max_entries: Maximum number of entries to extract.
            max_extracted_size: Maximum total extracted size in bytes.
            allow_symlinks: Whether to allow symbolic links.

        Returns:
            Dict with success indicator, extracted file references,
            rejected entry summary, and message.
        """
        ...


class IAssetImportProtocol(ABC):
    """Protocol for importing asset files into Blender.

    FR-AST-004: Transports import command through gateway feature,
    returns canonical object references, preserves license and
    attribution metadata. Responsibility ends at object reference
    handoff; subsequent manipulation belongs to object feature.
    """

    @abstractmethod
    async def import_asset(
        self,
        file_path: FilePath,
        asset_type: AssetType,
        target_collection: AssetCollectionName | None = None,
        scale_normalization: ScaleNormalization | None = None,
        duplicate_policy: DuplicatePolicy | None = None,
        format_hint: AssetFormatHint | None = None,
    ) -> dict[str, object]:
        """Import a locally available asset file into Blender.

        FR-AST-004: File must exist locally before import. Import command
        transported through gateway feature. Supported formats depend on
        runtime capability. Scale normalization and duplicate handling
        policies applied. Result returns canonical object references.

        Args:
            file_path: Path to the local asset file.
            asset_type: Type of asset being imported.
            target_collection: Optional target collection name.
            scale_normalization: Whether to normalize scale to scene units.
            duplicate_policy: rename/reuse/replace/reject for duplicates.
            format_hint: Optional format hint for import plugin selection.

        Returns:
            Dict with success indicator, imported object references,
            imported asset metadata summary including license attribution,
            and message.
        """
        ...


class IAssetProviderConnection(ABC):
    """Minimal protocol for asset provider communication (FR-AST-001).

    Providers communicate via a gateway transport that can send commands
    and receive results.
    """

    @abstractmethod
    async def send_command(
        self,
        action: str,
        payload: dict[str, object],
        provider: ProviderName | None = None,
    ) -> dict[str, object]:
        """Send a command through the gateway and return the result."""
        ...


class IAssetProviderProtocol(ABC):
    """Protocol for normalizing provider asset metadata.

    FR-AST-005: Normalized metadata includes name, provider, type,
    categories, preview/thumbnail, license summary, and download
    availability. Missing optional fields fall back to safe empty values.
    Provider secrets and credentials never exposed.
    """

    @abstractmethod
    async def normalize_metadata(
        self,
        raw_provider_data: dict[str, object],
        provider_name: ProviderName,
        asset_id: AssetId,
    ) -> ProviderMetadataVO:
        """Normalize provider-specific asset description into common shape.

        FR-AST-005: Includes at least name, provider, type, categories,
        preview reference, license summary, and download availability flag.
        Missing optional fields fall back to safe empty values. License
        information is informational only; does not constitute legal clearance.

        Args:
            raw_provider_data: Raw provider asset description dict.
            provider_name: Provider identifier.
            asset_id: Asset identifier from provider.

        Returns:
            Dict with normalized metadata including name, provider, type,
            categories, thumbnail_url, license_summary, download_available,
            and preserved provider-specific extra fields.
        """
        ...

    @abstractmethod
    async def get_provider_capabilities(
        self,
        provider_name: ProviderName,
    ) -> dict[str, object]:
        """Get normalized provider capability metadata.

        FR-AST-005: Describes supported asset types, pagination behavior,
        and authentication requirements for the provider.

        Args:
            provider_name: Provider identifier.

        Returns:
            Dict with provider capabilities, supported types,
            pagination behavior, and auth requirements.
        """
        ...


class IAssetSearchProtocol(ABC):
    """Protocol for unified multi-provider asset search.

    FR-AST-001: Single search operation regardless of provider count.
    Returns normalized, aggregated results with pagination and warnings.
    """

    @abstractmethod
    async def search_all(
        self,
        query: SearchQuery,
        providers: list[ProviderName] | None = None,
        asset_type_filter: AssetTypeFilter | None = None,
        limit: ResultLimit | None = None,
        page_token: NextPageToken | None = None,
    ) -> dict[str, object]:
        """Search across all enabled providers with unified response.

        FR-AST-001: Each enabled provider queried independently.
        Failures logged and skipped; partial results returned when possible.
        Results normalized into common asset metadata shape before aggregation.

        Args:
            query: Text search query.
            providers: Optional provider filter; None means all enabled.
            asset_type_filter: Optional asset type filter.
            limit: Optional result limit per provider.
            page_token: Optional pagination cursor.

        Returns:
            Dict with normalized assets list, provider status summary,
            pagination metadata, and warnings.
        """
        ...


class IAssetMarkingProtocol(ABC):
    """Protocol for marking, tagging, and previewing Blender assets (FR-Asset-006)."""

    @abstractmethod
    async def mark_asset(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Mark a Blender data-block as an asset with optional metadata and tags."""
        ...

    @abstractmethod
    async def clear_asset(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Clear asset status from a Blender data-block."""
        ...

    @abstractmethod
    async def add_asset_tag(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Add a bounded tag to a marked Blender asset."""
        ...

    @abstractmethod
    async def remove_asset_tag(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Remove a tag from a marked Blender asset."""
        ...

    @abstractmethod
    async def generate_asset_preview(self, request: AssetMarkRequestVO) -> AssetMetadataVO:
        """Generate a preview thumbnail for a marked Blender asset."""
        ...


class IAssetCatalogProtocol(ABC):
    """Protocol for managing Blender asset catalogs and libraries (FR-Asset-007)."""

    @abstractmethod
    async def create_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Create a hierarchical asset catalog entry."""
        ...

    @abstractmethod
    async def delete_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Delete an asset catalog entry by UUID."""
        ...

    @abstractmethod
    async def save_catalogs(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Persist asset catalog mutations atomically."""
        ...

    @abstractmethod
    async def refresh_library(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Refresh or reload asset browser library listings."""
        ...

    @abstractmethod
    async def install_bundle(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Install an asset bundle archive into a validated library directory."""
        ...


class IAssetLibraryLinkProtocol(ABC):
    """Protocol for linking, appending, and listing external .blend libraries (FR-Asset-008)."""

    @abstractmethod
    async def link_datablocks(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        """Link selected data-blocks from an external .blend file."""
        ...

    @abstractmethod
    async def append_datablocks(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        """Append selected data-blocks from an external .blend file."""
        ...

    @abstractmethod
    async def list_libraries(self, request: AssetLibraryLinkRequestVO) -> AssetLibraryLinkVO:
        """List linked external libraries within a bounded limit."""
        ...


class IAssetFilePackingProtocol(ABC):
    """Protocol for packing, unpacking, and normalizing external files (FR-Asset-009)."""

    @abstractmethod
    async def pack_all(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Pack external files or libraries into the active blend file."""
        ...

    @abstractmethod
    async def unpack_all(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Unpack external files or libraries to a validated directory."""
        ...

    @abstractmethod
    async def find_missing_files(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Locate missing external file dependencies inside a validated directory."""
        ...

    @abstractmethod
    async def normalize_external_paths(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Normalize external dependency paths to relative or absolute."""
        ...
