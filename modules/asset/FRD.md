# FRD — Asset

## Feature Overview

The Asset feature sits in the Blender resource domain, invoked by the Dispatcher and MCP/CLI surfaces through `AssetOrchestrator` and delegating execution to specialized download, extract, import, search, and provider capabilities. It provides unified multi-provider search, security-supervised download and archive extraction, scene import, provider metadata normalization, Blender asset marking, asset catalog management, library linking, and external file packing across nine capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Asset-001: Provider Search

**Description:** Search external asset providers (`PolyHaven`, `Sketchfab`, and configured providers) through a unified, paginated query contract.

#### Business Logic
- Fan out `SearchQuery` to enabled providers in parallel or bounded sequence, filtering by optional `providers` list and `AssetTypeFilter`.
- Normalize results into `AssetMetadata` entries with bounded `ResultLimit` and `NextPageToken` pagination.
- Skip failing providers with structured warnings rather than aborting the entire search when partial results are available.

#### Edge Cases
- Empty or whitespace-only query: reject with `ValueError`.
- All requested providers fail or time out: return empty asset list with provider status warnings.
- `limit` outside valid bounds: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SearchQuery`, optional `providers`, `AssetTypeFilter`, `ResultLimit`, `NextPageToken` |
| **Output** | Normalized `list[AssetMetadata]` with provider status summary, pagination cursor, and warnings |
| **Protocol** | `IAssetSearchProtocol` |
| **Method** | `search_all`, `search` |
| **Event** | `asset.search.completed` |
| **Error** | `ValueError` for invalid query or limit; `RuntimeError` on provider transport failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| PolyHaven and Sketchfab enabled | Caller invokes `search_all(query="chair", limit=10)` | Returns normalized `AssetMetadata` list from both providers |
| One provider times out | Caller invokes `search_all(query="wood")` | Returns partial results from healthy providers plus warning summary |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Search aggregation latency | <= 3s |
| Provider failure isolation rate | 100% |

### FR-Asset-002: Asset Download

**Description:** Download remote asset artifacts into the configured local cache under security and job-capacity supervision.

#### Business Logic
- Validate `cache_dir` and target filename through `IValidatePathProtocol` before writing.
- Apply `DuplicatePolicy` (`reuse`, `overwrite`, `unique`) when a cached artifact already exists.
- Write to a temporary file first and promote atomically upon completion; verify integrity checksum when supplied by the provider.
- Submit large downloads (`max_size` threshold or `background=True`) through the `job` feature and return a task reference.

#### Edge Cases
- `cache_dir` fails security path validation: raise `ValueError`/`PermissionError`.
- Remote size exceeds `MaxSize`: abort download and clean up temporary file.
- Checksum mismatch: delete temporary artifact and raise `RuntimeError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetDownloadCacheVO` (`ProviderName`, `AssetId`, `AssetType`, `cache_dir`, `ResolutionPreference`, `DuplicatePolicy`, `MaxSize`, `background`) |
| **Output** | `AssetDownloadCacheVO` with local artifact path, size, cache status, integrity status, or background task ID |
| **Protocol** | `IAssetDownloadProtocol` |
| **Method** | `download_to_cache` |
| **Event** | `asset.download.completed` |
| **Error** | `ValueError` for invalid path or size limit; `RuntimeError` on network or checksum failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Valid provider asset not yet cached | Caller invokes `download_to_cache(provider="polyhaven", asset_id="chair_01")` | Artifact downloaded atomically to cache and `AssetDownloadCacheVO` returned |
| Cached artifact with `reuse` policy | Caller invokes `download_to_cache` | Existing cached artifact returned without re-downloading |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Cache reuse hit latency | <= 50ms |
| Atomic write / checksum enforcement | 100% |

### FR-Asset-003: Archive Extraction

**Description:** Extract downloaded asset archives into a validated cache directory under security traversal, depth, and size limits.

#### Business Logic
- Validate `artifact_path` and `destination` through `IValidatePathProtocol` before reading or writing archive entries.
- Enforce bounded `max_entries` (`1000` default), `max_extracted_size` (`1 GiB` default), and `allow_symlinks=False` policy.
- Reject traversal entries (`..`, absolute paths, disallowed links) and clean up partial extraction on failure.

#### Edge Cases
- Archive contains path traversal or symlink when `allow_symlinks=False`: reject entry and report safe summary without exposing raw unsafe paths.
- Entry count exceeds `max_entries` or total size exceeds `max_extracted_size`: abort and clean up partial files.
- Corrupted or unsupported archive format: raise `ValueError`/`RuntimeError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetExtractArchiveVO` (`artifact_path`, `destination`, `max_entries`, `max_extracted_size`, `allow_symlinks`) |
| **Output** | `AssetExtractArchiveVO` with extracted file references and rejected entry summary |
| **Protocol** | `IAssetExtractProtocol` |
| **Method** | `extract_archive` |
| **Event** | `asset.archive.extracted` |
| **Error** | `ValueError` for unsafe path or corrupted archive; `RuntimeError` on extraction failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Valid `.zip` archive within limits | Caller invokes `extract_archive(artifact_path, destination)` | Files extracted to `destination` and listed in response |
| Archive containing `../../etc/passwd` | Caller invokes `extract_archive` | Unsafe entry rejected and partial extraction cleaned up |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Archive traversal rejection rate | 100% |
| Cleanup on failed extraction | 100% |

### FR-Asset-004: Scene Import

**Description:** Import local asset files into the active Blender scene (`bpy.ops.wm.obj_import`, `usd_import`, `alembic_import`, `stl_import`, `ply_import`, `bpy.ops.import_scene.*`).

#### Business Logic
- Verify `file_path` exists locally and passes `IValidatePathProtocol` before dispatching the import command through `gateway`.
- Select the appropriate Blender importer using `AssetFormatHint` or file extension detection (`glb`, `gltf`, `fbx`, `obj`, `usd`, `abc`, `stl`, `ply`).
- Apply optional `target_collection`, `ScaleNormalization`, and `DuplicatePolicy` (`rename`, `reuse`, `replace`, `reject`).
- Return canonical imported object references and preserve license attribution metadata.

#### Edge Cases
- Local file does not exist or fails security validation: raise `ValueError`/`FileNotFoundError`.
- Unsupported file format without valid `format_hint`: reject with `ValueError`.
- Target object name already exists with `DuplicatePolicy.REJECT`: abort and raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetImportBlenderVO` (`file_path`, `AssetType`, `target_collection`, `ScaleNormalization`, `DuplicatePolicy`, `AssetFormatHint`) |
| **Output** | `AssetImportBlenderVO` with imported object references and license metadata |
| **Protocol** | `IAssetImportProtocol` |
| **Method** | `import_asset` |
| **Event** | `asset.scene.imported` |
| **Error** | `ValueError` for missing file or unsupported format; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Valid local `.glb` file | Caller invokes `import_asset(file_path, asset_type=MODEL)` | Objects imported into scene and canonical names returned |
| Unsupported `.xyz` file | Caller invokes `import_asset` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Import handoff latency | <= 2s |
| Unsupported format rejection rate | 100% |

### FR-Asset-005: Provider Metadata

**Description:** Normalize provider-specific asset descriptions and expose provider capability metadata without leaking credentials.

#### Business Logic
- Normalize raw provider payloads into `ProviderMetadataVO` containing `name`, `provider`, `type`, `categories`, `thumbnail_url`, `license_summary`, and `download_available`.
- Fall back to safe empty defaults for missing optional fields while preserving non-sensitive extra fields.
- Redact or exclude all provider secrets, tokens, and authentication headers from metadata and capability responses.

#### Edge Cases
- Unknown `provider_name`: raise `ValueError`.
- Raw payload missing optional fields (`categories`, `thumbnail_url`, `license`): populate safe defaults without raising.
- Raw payload contains secret-like keys: strip before returning `ProviderMetadataVO`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `raw_provider_data`, `ProviderName`, `AssetId` |
| **Output** | `ProviderMetadataVO` or provider capability dict |
| **Protocol** | `IAssetProviderProtocol` |
| **Method** | `normalize_metadata`, `get_provider_capabilities`, `get_provider_metadata` |
| **Event** | `asset.provider.metadata_normalized` |
| **Error** | `ValueError` for unknown provider or missing asset ID; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Raw PolyHaven payload | Caller invokes `normalize_metadata(raw_data, "polyhaven", "wood_01")` | Returns `ProviderMetadataVO` with normalized fields and license summary |
| Unknown provider `"invalid"` | Caller invokes `get_provider_capabilities("invalid")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Metadata normalization latency | <= 50ms |
| Secret leakage rate | 0% |

### FR-Asset-006: Asset Marking

**Description:** Mark, clear, tag, and generate previews for Blender data-blocks as reusable assets (`bpy.ops.asset.mark`, `mark_single`, `clear`, `clear_single`, `tag_add`, `tag_remove`, `screenshot_preview`, `AssetMetaData`, `AssetTag`).

#### Business Logic
- Validate target data-block reference (`Object`, `Material`, `Collection`, `Action`, `World`) exists in `bpy.data` before marking or clearing asset status.
- Support adding and removing bounded tags (`1..64` chars, max `64` tags per asset) on `id.asset_data.tags`.
- Support updating `AssetMetaData` fields (`author`, `description`, `license`, `copyright`) and generating asset preview thumbnails via `screenshot_preview`.

#### Edge Cases
- Target data-block does not exist in `bpy.data`: raise `ValueError`.
- Tag name is empty or exceeds `64` chars: reject with `ValueError`.
- Removing a tag from a data-block not marked as an asset: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetMarkRequestVO` (data-block type, name, tags, metadata fields, preview flag) |
| **Output** | `AssetMetadataVO` reflecting asset status, tags, and preview availability |
| **Protocol** | `IAssetMarkingProtocol` |
| **Method** | `mark_asset`, `clear_asset`, `add_asset_tag`, `remove_asset_tag`, `generate_asset_preview` |
| **Event** | `asset.marked` / `asset.cleared` |
| **Error** | `ValueError` for missing data-block or invalid tag; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Material `OakWood` in `bpy.data.materials` | Caller invokes `mark_asset(type="MATERIAL", name="OakWood")` | `OakWood.asset_data` is created and asset status is active |
| Unmarked material | Caller invokes `add_asset_tag(name="OakWood", tag="wood")` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Asset mark/tag latency | <= 200ms |
| Missing data-block rejection rate | 100% |

### FR-Asset-007: Asset Catalog

**Description:** Create, delete, save, and refresh Blender asset catalogs and libraries (`bpy.ops.asset.catalog_new`, `catalog_delete`, `catalogs_save`, `library_refresh`, `library_reload_listing`, `bundle_install`, `AssetLibrary`, `AssetLibraryCollection`).

#### Business Logic
- Validate catalog path (`1..256` chars, slash-separated hierarchy) before creating or deleting entries in `blender_assets.cats.txt`.
- Save catalog changes atomically via `bpy.ops.asset.catalogs_save` and refresh asset browser listings via `library_refresh`.
- Support installing `.zip` asset bundles into validated library directories via `bundle_install`.

#### Edge Cases
- Empty or traversal-containing catalog path: reject with `ValueError`.
- Deleting a non-existent catalog UUID: raise `ValueError`.
- Bundle path fails `IValidatePathProtocol` check: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetCatalogRequestVO` (catalog path, catalog UUID, library name, bundle path) |
| **Output** | `AssetCatalogStateVO` with catalog entries and library status |
| **Protocol** | `IAssetCatalogProtocol` |
| **Method** | `create_catalog`, `delete_catalog`, `save_catalogs`, `refresh_library`, `install_bundle` |
| **Event** | `asset.catalog.updated` |
| **Error** | `ValueError` for invalid catalog path or missing UUID; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active asset library | Caller invokes `create_catalog(path="Architecture/Doors")` | Catalog created and persisted via `catalogs_save` |
| Unknown catalog UUID | Caller invokes `delete_catalog(uuid="missing")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Catalog mutation latency | <= 200ms |
| Path validation accuracy | 100% |

### FR-Asset-008: Library Link

**Description:** Link and append external `.blend` data-blocks and manage library references (`bpy.ops.wm.link`, `bpy.ops.wm.append`, `BlendDataLibraries`, `Library`, `LibraryWeakReference`).

#### Business Logic
- Validate external `.blend` `filepath` through `IValidatePathProtocol` before linking or appending.
- Support selective data-block linking/appending (`objects`, `collections`, `materials`, `actions`, `node_groups`) with bounded item names (`<= 256` entries).
- Inspect linked `bpy.data.libraries` within bounded `limit` (`1..1000`).

#### Edge Cases
- Target `.blend` file does not exist or fails security validation: raise `ValueError`.
- Requested data-block name does not exist in the external `.blend` file: raise `ValueError`.
- `limit` outside `1..1000`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetLibraryLinkRequestVO` (blend filepath, data-block category, item names, link vs append mode, `limit`) |
| **Output** | `AssetLibraryLinkVO` with linked/appended data-block references |
| **Protocol** | `IAssetLibraryLinkProtocol` |
| **Method** | `link_datablocks`, `append_datablocks`, `list_libraries` |
| **Event** | `asset.library.linked` |
| **Error** | `ValueError` for missing `.blend` file or data-block; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Valid `.blend` file with collection `Props` | Caller invokes `link_datablocks(category="collections", names=["Props"])` | `Props` collection linked into scene and listed in `bpy.data.libraries` |
| Missing `.blend` file | Caller invokes `append_datablocks` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Link/append latency | <= 1s |
| Security path validation rate | 100% |

### FR-Asset-009: File Packing

**Description:** Pack, unpack, relocate, and audit external file dependencies (`bpy.ops.file.pack_all`, `pack_libraries`, `unpack_all`, `unpack_item`, `unpack_libraries`, `find_missing_files`, `make_paths_relative`, `make_paths_absolute`, `PackedFile`).

#### Business Logic
- Pack external textures and libraries into the `.blend` file (`pack_all`, `pack_libraries`) or unpack them to a validated directory (`unpack_all`, `unpack_item`, `unpack_libraries`) with bounded `method` enum (`USE_LOCAL`, `WRITE_LOCAL`, `USE_ORIGINAL`, `WRITE_ORIGINAL`, `REMOVE`).
- Normalize external dependency paths (`make_paths_relative`, `make_paths_absolute`) and locate missing assets inside a validated search directory (`find_missing_files`).

#### Edge Cases
- Unpack destination or search directory fails `IValidatePathProtocol`: raise `ValueError`.
- Invalid unpack `method` enum: reject with `ValueError`.
- Unpacking an item ID that has no `PackedFile`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetFilePackRequestVO` (operation, unpack method, target directory, item ID) |
| **Output** | `AssetFilePackStateVO` with packed count, unpacked paths, or resolved missing files |
| **Protocol** | `IAssetFilePackingProtocol` |
| **Method** | `pack_all`, `unpack_all`, `find_missing_files`, `normalize_external_paths` |
| **Event** | `asset.files.packed` |
| **Error** | `ValueError` for invalid directory or unpack method; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with external image textures | Caller invokes `pack_all()` | External textures packed into `.blend` and packed count returned |
| Invalid unpack method `"BAD"` | Caller invokes `unpack_all(method="BAD")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Pack/unpack latency | <= 1s |
| Directory validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `AssetOrchestrator` |
| Aggregate | `IAssetAggregate` |
| Method | `search`, `search_all`, `download_to_cache`, `extract_archive`, `import_asset`, `get_provider_metadata`, `normalize_metadata`, `get_provider_capabilities`, `mark_asset`, `clear_asset`, `add_asset_tag`, `remove_asset_tag`, `generate_asset_preview`, `create_catalog`, `delete_catalog`, `save_catalogs`, `refresh_library`, `install_bundle`, `link_datablocks`, `append_datablocks`, `list_libraries`, `pack_all`, `unpack_all`, `find_missing_files`, `normalize_external_paths`, `execute` |
| Request | `SearchQuery`, `AssetDownloadCacheVO`, `AssetExtractArchiveVO`, `AssetImportBlenderVO`, `AssetMarkRequestVO`, `AssetCatalogRequestVO`, `AssetLibraryLinkRequestVO`, `AssetFilePackRequestVO` |
| Response | `AssetMetadata`, `AssetDownloadCacheVO`, `AssetExtractArchiveVO`, `AssetImportBlenderVO`, `ProviderMetadataVO`, `AssetMetadataVO`, `AssetCatalogStateVO`, `AssetLibraryLinkVO`, `AssetFilePackStateVO`, `AssetOperationResult` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
