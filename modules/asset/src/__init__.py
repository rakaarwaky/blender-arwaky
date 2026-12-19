"""Asset domain — taxonomy types and contracts."""

from .contract_asset_aggregate import IAssetAggregate
from .contract_asset_protocol import (
    IAssetDownloadProtocol,
    IAssetExtractProtocol,
    IAssetImportProtocol,
    IAssetProviderProtocol,
    IAssetSearchProtocol,
)
from .taxonomy_asset_constant import (
    ASSET_TYPE_HDRIS,
    ASSET_TYPE_MODELS,
    ASSET_TYPE_TEXTURES,
    PROVIDER_POLYHAVEN,
    PROVIDER_SKETCHFAB,
)
from .taxonomy_asset_data_vo import (
    AssetMetadata,
    ImportedAsset,
    create_asset_id,
    create_provider_name,
)
from .taxonomy_asset_vo import (
    AssetDownloadCacheVO,
    AssetDownloadVO,
    AssetExtractArchiveVO,
    AssetImportBlenderVO,
    AssetMetadataItem,
    AssetMetadataVO,
    AssetSearchVO,
    ExportModelVO,
    ImportGlbVO,
    SearchResultVO,
)

__all__ = [
    "ASSET_TYPE_HDRIS",
    "ASSET_TYPE_MODELS",
    "ASSET_TYPE_TEXTURES",
    "PROVIDER_POLYHAVEN",
    "PROVIDER_SKETCHFAB",
    "AssetMetadata",
    "AssetMetadataItem",
    "AssetMetadataVO",
    "ImportedAsset",
    "AssetSearchVO",
    "AssetDownloadVO",
    "AssetDownloadCacheVO",
    "AssetExtractArchiveVO",
    "AssetImportBlenderVO",
    "ImportGlbVO",
    "ExportModelVO",
    "SearchResultVO",
    "create_asset_id",
    "create_provider_name",
    "IAssetSearchProtocol",
    "IAssetDownloadProtocol",
    "IAssetExtractProtocol",
    "IAssetImportProtocol",
    "IAssetProviderProtocol",
    "IAssetProviderConnection",
    "IAssetAggregate",
]
