"""Asset operation value objects — unified input/output per operation.

Each VO merges request (input) and response (output) into a single frozen dataclass.
Caller sets input fields; callee sets output fields.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from modules.shared.src.taxonomy_core_vo import (
    AssetCount,
    AssetId,
    AssetName,
    AssetType,
    ErrorMessage,
    FilePath,
    MaxSize,
    ObjectName,
    ProviderName,
    ResolutionPreference,
    ResultLimit,
    SearchQuery,
    StringList,
    SuccessFlag,
    TagList,
    ThumbnailUrl,
)

from .taxonomy_asset_data_vo import AssetMetadata


@dataclass(frozen=True)
class AssetMetadataItem:
    """Individual asset metadata item from search results."""

    id: AssetId
    name: AssetName
    type: AssetType
    provider: ProviderName
    thumbnail_url: ThumbnailUrl | None = None
    tags: TagList = field(default_factory=lambda: TagList([]))


@dataclass(frozen=True)
class AssetMarkRequestVO:
    """FR-AST-006: Asset marking, tagging, metadata, and preview request."""

    datablock_type: AssetType
    name: AssetName
    operation: str = "mark"
    tag: str | None = None
    tags: tuple[str, ...] = field(default_factory=tuple)
    author: str | None = None
    description: str | None = None
    license: str | None = None
    copyright: str | None = None
    preview: bool = False
    single_user: bool = False


@dataclass(frozen=True)
class AssetMetadataVO:
    """FR-AST-006: Asset marking & metadata state VO."""

    datablock_type: AssetType
    name: AssetName
    is_asset: bool = False
    tags: tuple[str, ...] = field(default_factory=tuple)
    author: str | None = None
    description: str | None = None
    license: str | None = None
    copyright: str | None = None
    preview_available: bool = False
    success: SuccessFlag = field(default=SuccessFlag(False))
    message: str = ""
    error: ErrorMessage | None = None


@dataclass(frozen=True)
class AssetCatalogRequestVO:
    """FR-AST-007: Asset catalog and library management request."""

    operation: str = "create"
    catalog_path: str | None = None
    catalog_uuid: str | None = None
    library_name: str | None = None
    bundle_path: FilePath | None = None


@dataclass(frozen=True)
class AssetCatalogStateVO:
    """FR-AST-007: Asset catalog and library state VO."""

    catalog_path: str | None = None
    catalog_uuid: str | None = None
    library_name: str | None = None
    catalogs: tuple[dict[str, str], ...] = field(default_factory=tuple)
    libraries: tuple[str, ...] = field(default_factory=tuple)
    saved: bool = False
    success: SuccessFlag = field(default=SuccessFlag(False))
    message: str = ""
    error: ErrorMessage | None = None


@dataclass(frozen=True)
class AssetLibraryLinkRequestVO:
    """FR-AST-008: Link, append, or list external .blend libraries."""

    operation: str = "link"
    filepath: FilePath = FilePath("")
    category: str = "collections"
    item_names: tuple[str, ...] = field(default_factory=tuple)
    link: bool = True
    limit: ResultLimit = ResultLimit(100)


@dataclass(frozen=True)
class AssetLibraryLinkVO:
    """FR-AST-008: Library link/append/list result VO."""

    filepath: FilePath = FilePath("")
    category: str = ""
    linked_names: tuple[str, ...] = field(default_factory=tuple)
    libraries: tuple[dict[str, str], ...] = field(default_factory=tuple)
    link: bool = True
    success: SuccessFlag = field(default=SuccessFlag(False))
    message: str = ""
    error: ErrorMessage | None = None


@dataclass(frozen=True)
class AssetFilePackRequestVO:
    """FR-AST-009: Pack, unpack, find missing, or normalize external paths."""

    operation: str = "pack_all"
    unpack_method: str = "USE_LOCAL"
    target_directory: FilePath | None = None
    item_id: str | None = None
    path_mode: str = "relative"


@dataclass(frozen=True)
class AssetFilePackStateVO:
    """FR-AST-009: External file packing/relocation state VO."""

    operation: str = ""
    packed_count: int = 0
    unpacked_paths: tuple[FilePath, ...] = field(default_factory=tuple)
    resolved_files: tuple[FilePath, ...] = field(default_factory=tuple)
    missing_files: tuple[str, ...] = field(default_factory=tuple)
    success: SuccessFlag = field(default=SuccessFlag(False))
    message: str = ""
    error: ErrorMessage | None = None


@dataclass(frozen=True)
class AssetSearchVO:
    """Asset search — input and output in one VO.

    Input: query.
    Output: assets, total, next_token, provider.
    """

    # Input
    query: SearchQuery
    # Output
    assets: list[AssetMetadataItem] = field(default_factory=list)
    total: AssetCount | None = None
    next_token: str | None = None
    provider: ProviderName | None = None


@dataclass(frozen=True)
class AssetDownloadVO:
    """Asset download — input and output in one VO.

    Input: asset_id, destination_path.
    Output: success, file_path, message.
    """

    # Input
    asset_id: AssetId
    destination_path: FilePath
    # Output
    success: SuccessFlag | None = None
    file_path: FilePath | None = None
    message: ErrorMessage | None = None


@dataclass(frozen=True)
class ImportGlbVO:
    """Import GLB — input and output in one VO.

    Input: file_path, object_name.
    Output: success, object_name, message.
    """

    # Input
    file_path: str
    object_name: ObjectName | None = None
    # Output
    success: SuccessFlag = field(default=SuccessFlag(False))
    message: str = ""
    error_summary: str | None = None


@dataclass(frozen=True)
class ExportModelVO:
    """Export model — input and output in one VO.

    Input: object_name, file_path, export_format.
    Output: success, message.
    """

    # Input
    object_name: ObjectName
    file_path: str
    export_format: str | None = None
    # Output
    success: SuccessFlag = field(default=SuccessFlag(False))
    message: str = ""
    error_summary: str | None = None


@dataclass(frozen=True)
class AssetDownloadCacheVO:
    """Asset download to cache — input and output in one VO.

    FR-AST-002: Download file to cache with integrity verification.
    Input: provider, asset_id, asset_type, cache_dir, resolution, overwrite_policy.
    Output: success, file_path, file_size, cached, integrity_ok, message.
    """

    # Input
    provider: ProviderName
    asset_id: AssetId
    asset_type: AssetType
    cache_dir: FilePath
    resolution: ResolutionPreference | None = None
    overwrite_policy: str = "reuse"
    max_size: MaxSize | None = None
    # Output
    success: SuccessFlag = field(default=SuccessFlag(False))
    file_path: FilePath | None = None
    file_size: int = 0
    cached: bool = False
    integrity_ok: bool = True
    message: str = ""
    error: ErrorMessage | None = None
    error_summary: str | None = None


@dataclass(frozen=True)
class AssetExtractArchiveVO:
    """Archive extraction — input and output in one VO.

    FR-AST-003: Extract downloaded archive under security supervision.
    Input: artifact_path, destination, max_entries, max_extracted_size, allow_symlinks.
    Output: success, extracted_files, rejected_entries, message.
    """

    # Input
    artifact_path: FilePath
    destination: FilePath
    max_entries: int = 1000
    max_extracted_size: int = 1073741824
    allow_symlinks: bool = False
    # Output
    success: SuccessFlag = field(default=SuccessFlag(False))
    extracted_files: tuple[FilePath, ...] = field(default_factory=tuple)
    rejected_entries: tuple[str, ...] = field(default_factory=tuple)
    message: str = ""
    error: ErrorMessage | None = None
    error_summary: str | None = None


@dataclass(frozen=True)
class AssetImportBlenderVO:
    """Import asset into Blender — input and output in one VO.

    FR-AST-004: Import locally available asset file into Blender.
    Input: file_path, asset_type, target_collection, scale_normalization, duplicate_policy.
    Output: success, object_names, asset_name, license_summary, message.
    """

    # Input
    file_path: FilePath
    asset_type: AssetType
    target_collection: str | None = None
    scale_normalization: bool = False
    duplicate_policy: str = "rename"
    format_hint: str | None = None
    # Output
    success: SuccessFlag = field(default=SuccessFlag(False))
    object_names: tuple[ObjectName, ...] = field(default_factory=tuple)
    asset_name: AssetName | None = None
    license_summary: str | None = None
    message: str = ""
    error: ErrorMessage | None = None
    error_summary: str | None = None


@dataclass(frozen=True)
class SearchResultVO:
    """Asset search result — normalized aggregated results with provider status.

    FR-AST-001: Unified search across providers returns normalized,
    aggregated results with provider status summary and warnings.
    Input: query (set via caller). Output: assets, total, provider_status, warnings.
    """

    # Output
    assets: list[AssetMetadataItem] = field(default_factory=list)
    total: AssetCount | None = None
    provider_status: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ArchiveEntryVO:
    """Archive entry for security review (shared with security feature).

    FR-AST-003: Used by AssetExtractCapability to enumerate archive entries
    for the security supervisor. Replaces direct import of security taxonomy.
    """

    entry_path: str
    is_directory: bool = False
    is_symbolic_link: bool = False
    is_hard_link: bool = False
    compressed_size: int = 0
    uncompressed_size: int = 0


@dataclass(frozen=True)
class ArchiveExtractionOptionsVO:
    """Options for archive extraction validation.

    FR-AST-003: Provided to security supervisor via ArchiveExtractionVO.

    Fields match security taxonomy to ensure protocol compatibility.
    """

    max_depth: int = 5
    max_total_size: int = 104_857_600  # 100 MB
    max_entry_size: int = 10_485_760  # 10 MB
    max_entry_count: int = 1_000
    allow_symbolic_links: bool = False
    allow_hard_links: bool = False


@dataclass(frozen=True)
class ArchiveExtractionVO:
    """Request to validate archive extraction.

    FR-AST-003: Contains entries and options for the security supervisor.
    Replaces direct import of security taxonomy VOs.
    """

    destination_directory: str
    entries: tuple[ArchiveEntryVO, ...]
    options: ArchiveExtractionOptionsVO


# ─── Aggregate request/result VOs (AES402: single execute dispatch) ──────────
# Per-operation request VOs for the IAssetAggregate.execute() union.


@dataclass(frozen=True)
class AssetSearchRequest:
    """FR-AST-001: Search assets across providers."""

    query: SearchQuery
    providers: StringList | None = None


@dataclass(frozen=True)
class AssetProviderMetadataRequest:
    """FR-AST-005: Normalize provider metadata."""

    provider_name: ProviderName
    asset_id: AssetId


# Union of all asset-operation request VOs — the single execute() input.
AssetOperationRequest = (
    AssetSearchRequest
    | AssetDownloadCacheVO
    | AssetExtractArchiveVO
    | AssetImportBlenderVO
    | AssetProviderMetadataRequest
    | AssetMarkRequestVO
    | AssetCatalogRequestVO
    | AssetLibraryLinkRequestVO
    | AssetFilePackRequestVO
)

# Union of all asset-operation result types — the single execute() output.
AssetOperationResult = (
    list[AssetMetadata]
    | AssetDownloadCacheVO
    | AssetExtractArchiveVO
    | AssetImportBlenderVO
    | dict[str, object]
    | AssetMetadataVO
    | AssetCatalogStateVO
    | AssetLibraryLinkVO
    | AssetFilePackStateVO
)
