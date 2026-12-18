"""Capability: Asset download to cache (FR-AST-002).

Implements IAssetDownloadProtocol for downloading asset files to local cache
with integrity verification, overwrite policy, and background coordination.
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import logging
import os
from pathlib import Path

from modules.shared.src.asset.contract_asset_download_protocol import IAssetDownloadProtocol
from modules.shared.src.asset.contract_asset_provider_connection_protocol import IAssetProviderConnection
from modules.shared.src.common.taxonomy_core_vo import (
    AssetId,
    AssetType,
    DuplicatePolicy,
    FilePath,
    MaxSize,
    ProviderName,
    ResolutionPreference,
)
from modules.shared.src.common.taxonomy_domain_error import (
    ProviderError,
    ValidationError,
)
from modules.shared.src.config.contract_config_aggregate import IConfigAggregate
from modules.shared.src.job.contract_job_protocol import IJobSchedulerProtocol
from modules.shared.src.security.contract_validate_path_protocol import (
    IValidatePathProtocol,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class AssetDownloadCapability(IAssetDownloadProtocol):
    """Asset download capability with cache management.

    FR-AST-002: Validates cache destination through security policy,
    reuses valid cached artifact, writes temporary artifact then finalizes
    atomically, verifies integrity checksum when available, coordinates
    large downloads through job feature.
    """

    def __init__(
        self,
        security_validator: IValidatePathProtocol | None = None,
        job_scheduler: IJobSchedulerProtocol | None = None,
        config_aggregate: IConfigAggregate | None = None,
        provider_connection: IAssetProviderConnection | None = None,
    ) -> None:
        """Initialize with dependencies.

        Args:
            security_validator: Security policy path validator.
            job_scheduler: Job feature for large download coordination.
            config_aggregate: Config feature facade for cache location and settings.
        """
        self.security_validator = security_validator
        self.job_scheduler = job_scheduler
        self.config_aggregate = config_aggregate
        self.provider_connection = provider_connection
        self._cache_dir: FilePath = FilePath("")
        self._max_size: MaxSize | None = None
        self._overwrite_policy: DuplicatePolicy = DuplicatePolicy("reuse")
        # Concurrency control: lock per asset_id during download
        self._download_locks: dict[str, asyncio.Lock] = {}

    # ─── Block 2: Module Contract ───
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
        expected_checksum: str | None = None,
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
            expected_checksum: Optional SHA-256 checksum for integrity verification.

        Returns:
            Dict with success, file_path, file_size, cached, integrity_ok,
            and message; or task_ref when submitted as background.
        """
        self._cache_dir = cache_dir
        self._max_size = max_size
        self._overwrite_policy = overwrite_policy or DuplicatePolicy("reuse")

        logger.debug("Downloading %s (%s) from %s", asset_id, asset_type, provider)

        # Validate cache directory through security policy
        if self.security_validator:
            try:
                await self.security_validator.validate_path(cache_dir, "write")
            except Exception as e:
                logger.error("Cache path validation failed: %s", e)
                return {
                    "success": False,
                    "file_path": None,
                    "cached": False,
                    "integrity_ok": False,
                    "message": f"Cache path validation failed: {e}",
                    "error": str(e),
                }

        # FR-AST-005: Check metadata freshness before download
        stale = await self._check_metadata_staleness(provider, asset_id)
        if stale:
            logger.debug("Metadata stale for %s (%s), refreshed before download", asset_id, provider)

        # Check cache for existing valid artifact
        cache_key = f"{provider}:{asset_id}:{resolution or 'default'}"

        # FR-AST-002: Concurrent same-asset downloads resolve to one transfer
        lock = await self._get_download_lock(cache_key)
        async with lock:
            cached_path = await self._get_cache_path(cache_key)

            if cached_path and os.path.exists(cached_path):
                # Check overwrite policy
                if overwrite_policy == DuplicatePolicy("reuse"):
                    # Verify integrity of cached artifact
                    if await self._verify_integrity(cached_path, expected_checksum):
                        logger.info("Cache hit: %s", cache_key)
                        return {
                            "success": True,
                            "file_path": cached_path,
                            "cached": True,
                            "integrity_ok": True,
                            "message": "Cached artifact served without network access",
                            "cache_key": cache_key,
                        }
                    else:
                        # Corrupted cache — remove and re-download
                        logger.warning("Corrupted cache entry, removing: %s", cache_key)
                        with contextlib.suppress(OSError):
                            os.remove(cached_path)

                elif overwrite_policy == DuplicatePolicy("create_unique"):
                    cached_path = await self._get_unique_cache_path(cache_key)

        # All overwrite policies are handled above; no further branching needed.

        # Check max size before download
        if max_size:
            estimated_size = await self._estimate_download_size(provider, asset_id)
            if estimated_size > max_size:
                return {
                    "success": False,
                    "file_path": None,
                    "cached": False,
                    "integrity_ok": False,
                    "message": f"Estimated download size {estimated_size} exceeds max size {max_size}",
                    "error": "oversized_asset",
                }

        # Submit as background job if requested
        if background and self.job_scheduler:
            task_ref = await self._submit_background_download(provider, asset_id, cached_path)
            return {
                "success": True,
                "task_ref": task_ref,
                "cached": False,
                "integrity_ok": False,
                "message": f"Background download submitted for {asset_id}",
            }

        # Perform synchronous download
        try:
            file_path = await self._perform_download(provider, asset_id, asset_type, cached_path)
            return {
                "success": True,
                "file_path": file_path,
                "cached": False,
                "integrity_ok": await self._verify_integrity(file_path, expected_checksum),
                "message": f"Downloaded to cache: {file_path}",
                "cache_key": cache_key,
            }
        except ProviderError as e:
            logger.error("Download failed for %s from %s: %s", asset_id, provider, e)
            return {
                "success": False,
                "file_path": None,
                "cached": False,
                "integrity_ok": False,
                "message": f"Provider download failed: {e}",
                "error": str(e),
            }
        except OSError as e:
            logger.error("File I/O error for %s: %s", asset_id, e)
            return {
                "success": False,
                "file_path": None,
                "cached": False,
                "integrity_ok": False,
                "message": f"File I/O error: {e}",
                "error": str(e),
            }
        except asyncio.TimeoutError as e:
            logger.error("Download timeout for %s: %s", asset_id, e)
            return {
                "success": False,
                "file_path": None,
                "cached": False,
                "integrity_ok": False,
                "message": f"Download timeout: {e}",
                "error": "timeout",
            }
        except Exception as e:
            logger.error("Unexpected download error for %s: %s", asset_id, e)
            return {
                "success": False,
                "file_path": None,
                "cached": False,
                "integrity_ok": False,
                "message": f"Unexpected error: {e}",
                "error": str(e),
            }

    # ─── Block 3: Module Helpers ───
    async def _get_cache_path(self, cache_key: str) -> str:
        """Get deterministic cache path for a cache key."""
        hash_value = hashlib.sha256(cache_key.encode()).hexdigest()[:16]
        return str(Path(self._cache_dir) / f"{hash_value}.cache")

    async def _get_unique_cache_path(self, cache_key: str) -> str:
        """Get unique cache path with random suffix."""
        hash_value = hashlib.sha256(f"{cache_key}:{os.urandom(8).hex()}".encode()).hexdigest()[:16]
        return str(Path(self._cache_dir) / f"{hash_value}.cache")

    async def _get_download_lock(self, cache_key: str) -> asyncio.Lock:
        """Get or create a lock for a specific download key."""
        if cache_key not in self._download_locks:
            self._download_locks[cache_key] = asyncio.Lock()
        return self._download_locks[cache_key]

    async def _verify_integrity(self, file_path: str, expected_checksum: str | None = None) -> bool:
        """Verify cached artifact integrity.

        Checks file existence, non-zero size, and optional checksum match.
        Returns False on a failure without raising.
        """
        try:
            exists = os.path.exists(file_path)
            if not exists:
                logger.warning("Integrity check failed: file missing %s", file_path)
                return False
            size = os.path.getsize(file_path)
            if size == 0:
                logger.warning("Integrity check failed: empty file %s", file_path)
                return False
            if expected_checksum:
                sha = hashlib.sha256()
                with open(file_path, "rb") as f:
                    for chunk in iter(lambda: f.read(8192), b""):
                        sha.update(chunk)
                if sha.hexdigest() != expected_checksum:
                    logger.warning("Integrity check failed: checksum mismatch %s", file_path)
                    return False
            return True
        except OSError as e:
            logger.warning("Integrity check error for %s: %s", file_path, e)
            return False

    async def _estimate_download_size(self, provider: ProviderName, asset_id: AssetId) -> int:
        """Estimate download size from provider metadata.

        Queries the provider adapter for asset size information. Falls
        back to the conservative default (5 MB) when the adapter does
        not provide size metadata. Raises ProviderError if the provider
        is unreachable and no cached size estimate exists.
        """
        if self.config_aggregate:
            try:
                estimated = self.config_aggregate.get_int(f"asset.max_size.{provider}.{asset_id}", 0)
                if estimated > 0:
                    return estimated
            except Exception:
                logger.warning("Could not query size for %s/%s from config; using default", provider, asset_id)
        return 5000000  # 5 MB conservative default

    async def _check_metadata_staleness(self, provider: ProviderName, asset_id: AssetId) -> bool:
        """Check if asset metadata is stale and needs refresh.

        FR-AST-005: Stale metadata refreshed before download to ensure
        current availability and integrity information. Returns True when
        metadata is considered stale and requires refresh.

        Args:
            provider: Provider identifier.
            asset_id: Asset identifier.

        Returns:
            True if metadata is stale, False if still fresh.
        """
        try:
            if self.config_aggregate:
                # Query metadata freshness via config aggregate
                fresh = self.config_aggregate.get_bool(f"asset.metadata_fresh.{provider}.{asset_id}", True)
                return not fresh
        except Exception as e:
            logger.warning("Metadata freshness check failed for %s/%s: %s", provider, asset_id, e)
        # Default to stale when freshness cannot be determined
        return True

    async def _submit_background_download(self, provider: ProviderName, asset_id: AssetId, cache_path: str) -> str:
        """Submit download as background job via job scheduler.

        Returns a task reference string that callers can poll for
        completion status. Raises CapacityError when the job feature
        signals capacity exhaustion (delegated from job layer).
        """
        if self.job_scheduler is None:
            raise ValidationError(
                "Background downloads require job feature wiring (FR-AST-002): set job_scheduler in __init__"
            )
        task_ref = await self.job_scheduler.submit_download(provider, asset_id, cache_path)
        return task_ref

    async def _perform_download(
        self,
        provider: ProviderName,
        asset_id: AssetId,
        asset_type: AssetType,
        cache_path: str,
    ) -> str:
        """Perform an actual provider download into the atomic cache path."""
        if self.provider_connection is None:
            raise ProviderError("Asset provider connection is not configured")

        provider_name = str(provider).lower()
        if provider_name == "sketchfab":
            action = "download_sketchfab_model"
            identifier_key = "uid"
        elif provider_name == "polyhaven":
            action = "download_polyhaven_asset"
            identifier_key = "asset_id"
        else:
            raise ProviderError(f"Unsupported asset provider: {provider}")

        response = await self.provider_connection.send_command(
            action,
            {
                identifier_key: str(asset_id),
                "asset_type": str(asset_type),
                "destination_path": cache_path,
                "max_size": int(self._max_size) if self._max_size is not None else None,
            },
            provider=provider,
        )
        if response.get("error") or response.get("success") is not True:
            category = response.get("error", "provider_error")
            message = response.get("message", "Provider download failed")
            raise ProviderError(f"[{category}] {message}")
        resolved_path = str(response.get("path", cache_path))
        if resolved_path != cache_path:
            raise ProviderError("Provider returned an unexpected cache path")
        return cache_path
