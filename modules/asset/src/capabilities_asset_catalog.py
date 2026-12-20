"""Capability: Asset catalog and library management (FR-Asset-007)."""

from __future__ import annotations

from modules.asset.src.contract_asset_protocol import IAssetCatalogProtocol
from modules.asset.src.taxonomy_asset_constant import MAX_CATALOG_PATH_LENGTH
from modules.asset.src.taxonomy_asset_vo import AssetCatalogRequestVO, AssetCatalogStateVO
from modules.asset.src.utility_asset_shared_resolver import resolve_gateway_command, validate_asset_path
from modules.gateway.src.contract_gateway_protocol import IGatewayClientProtocol
from modules.security.src.contract_security_protocol import IValidatePathProtocol
from modules.security.src.taxonomy_security_vo import AccessMode
from modules.shared.src.taxonomy_core_vo import ErrorMessage, SuccessFlag


# ─── Block 1: Module Declaration ───
class AssetCatalogCapability(IAssetCatalogProtocol):
    """Blender asset catalog creation, deletion, saving, and bundle installation."""

    def __init__(
        self,
        gateway_client: IGatewayClientProtocol | None = None,
        security_validator: IValidatePathProtocol | None = None,
    ) -> None:
        self.gateway_client = gateway_client
        self.security_validator = security_validator

    # ─── Block 2: Module Contract ───
    async def create_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Create a new hierarchical asset catalog entry."""
        catalog_path = (request.catalog_path or "").strip()
        if not catalog_path or len(catalog_path) > MAX_CATALOG_PATH_LENGTH:
            raise ValueError(f"Catalog path must be 1..{MAX_CATALOG_PATH_LENGTH} chars")
        if ".." in catalog_path or "\\" in catalog_path or catalog_path.startswith("/"):
            raise ValueError(f"Invalid catalog path: {catalog_path}")
        if any(not segment.strip() for segment in catalog_path.split("/")):
            raise ValueError(f"Catalog path contains empty segment: {catalog_path}")
        return await self._execute_catalog_operation(request, "create_catalog")

    async def delete_catalog(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Delete an asset catalog entry by UUID."""
        if not (request.catalog_uuid or "").strip():
            raise ValueError("Catalog UUID is required for deletion")
        return await self._execute_catalog_operation(request, "delete_catalog")

    async def save_catalogs(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Save catalog changes atomically."""
        return await self._execute_catalog_operation(request, "save_catalogs")

    async def refresh_library(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Refresh asset library listings."""
        return await self._execute_catalog_operation(request, "refresh_library")

    async def install_bundle(self, request: AssetCatalogRequestVO) -> AssetCatalogStateVO:
        """Install an asset bundle into a validated library directory."""
        bundle_path = str(request.bundle_path or "").strip()
        if not bundle_path:
            raise ValueError("Bundle path is required")
        await validate_asset_path(self.security_validator, bundle_path, AccessMode.READ, "install_bundle")
        return await self._execute_catalog_operation(request, "install_bundle")

    # ─── Block 3: Module Helpers ───
    async def _execute_catalog_operation(self, request: AssetCatalogRequestVO, operation: str) -> AssetCatalogStateVO:
        catalog_path = request.catalog_path.strip() if request.catalog_path else None
        command: dict[str, object] = {
            "type": operation,
            "catalog_path": catalog_path,
            "catalog_uuid": request.catalog_uuid.strip() if request.catalog_uuid else None,
            "library_name": request.library_name.strip() if request.library_name else None,
            "bundle_path": str(request.bundle_path) if request.bundle_path else None,
        }
        return await resolve_gateway_command(
            self.gateway_client,
            command,
            lambda result: AssetCatalogStateVO(
                catalog_path=str(result.get("catalog_path") or request.catalog_path or "") or None,
                catalog_uuid=str(result.get("catalog_uuid") or request.catalog_uuid or "") or None,
                library_name=str(result.get("library_name") or request.library_name or "") or None,
                catalogs=tuple(
                    {"path": str(c.get("path") or ""), "uuid": str(c.get("uuid") or "")}
                    for c in (result.get("catalogs") or [])
                    if isinstance(c, dict)
                ),
                libraries=tuple(str(lib) for lib in (result.get("libraries") or [])),
                saved=bool(result.get("saved", operation == "save_catalogs")),
                success=SuccessFlag(bool(result.get("success", True))),
                message=str(result.get("message") or ""),
            ),
            lambda msg: AssetCatalogStateVO(
                catalog_path=request.catalog_path,
                catalog_uuid=request.catalog_uuid,
                library_name=request.library_name,
                success=SuccessFlag(False),
                message=msg,
                error=ErrorMessage("gateway_unavailable"),
            ),
        )
