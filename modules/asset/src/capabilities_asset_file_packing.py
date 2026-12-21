"""Capability: External file packing, unpacking, and path normalization (FR-Asset-009)."""

from __future__ import annotations

from modules.asset.src.contract_asset_protocol import IAssetFilePackingProtocol
from modules.asset.src.taxonomy_asset_constant import VALID_PATH_NORMALIZATION_MODES, VALID_UNPACK_METHODS
from modules.asset.src.taxonomy_asset_vo import AssetFilePackRequestVO, AssetFilePackStateVO
from modules.asset.src.utility_asset_shared_resolver import resolve_gateway_command, validate_asset_path
from modules.gateway.src.contract_gateway_protocol import IGatewayClientProtocol
from modules.security.src.contract_security_protocol import IValidatePathProtocol
from modules.security.src.taxonomy_security_vo import AccessMode
from modules.shared.src.taxonomy_core_vo import ErrorMessage, FilePath, SuccessFlag


# ─── Block 1: Module Declaration ───
class AssetFilePackingCapability(IAssetFilePackingProtocol):
    """Blender external dependency packing, unpacking, and path relocation."""

    def __init__(
        self,
        gateway_client: IGatewayClientProtocol | None = None,
        security_validator: IValidatePathProtocol | None = None,
    ) -> None:
        self.gateway_client = gateway_client
        self.security_validator = security_validator

    # ─── Block 2: Module Contract ───
    async def pack_all(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Pack external files or libraries into the blend file."""
        return await self._execute_packing_operation(request, "pack_all")

    async def unpack_all(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Unpack external files to a validated directory."""
        if request.unpack_method not in VALID_UNPACK_METHODS:
            raise ValueError(f"Invalid unpack method: {request.unpack_method}")
        if request.target_directory:
            await validate_asset_path(
                self.security_validator, str(request.target_directory), AccessMode.WRITE, "unpack_all"
            )
        return await self._execute_packing_operation(request, "unpack_all")

    async def find_missing_files(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Find missing external file dependencies inside a validated directory."""
        target_dir = str(request.target_directory or "").strip()
        if not target_dir:
            raise ValueError("target_directory is required for find_missing_files")
        await validate_asset_path(self.security_validator, target_dir, AccessMode.READ, "find_missing_files")
        return await self._execute_packing_operation(request, "find_missing_files")

    async def normalize_external_paths(self, request: AssetFilePackRequestVO) -> AssetFilePackStateVO:
        """Normalize external dependency paths to relative or absolute."""
        if request.path_mode not in VALID_PATH_NORMALIZATION_MODES:
            raise ValueError(f"Invalid path mode: {request.path_mode}")
        return await self._execute_packing_operation(request, "normalize_external_paths")

    # ─── Block 3: Module Helpers ───
    async def _execute_packing_operation(self, request: AssetFilePackRequestVO, operation: str) -> AssetFilePackStateVO:
        # request.operation only refines the sub-operation within the method's own
        # operation family; it never overrides the gateway type of the called method.
        if (operation == "pack_all" and request.operation in ("pack_all", "pack_libraries")) or (
            operation == "unpack_all" and request.operation in ("unpack_all", "unpack_item", "unpack_libraries")
        ):
            op = request.operation
        else:
            op = operation
        if op == "unpack_item" and not request.item_id:
            raise ValueError("item_id is required for unpack_item operation")
        command: dict[str, object] = {
            "type": op,
            "unpack_method": request.unpack_method,
            "target_directory": str(request.target_directory) if request.target_directory else None,
            "item_id": request.item_id,
            "path_mode": request.path_mode,
        }
        return await resolve_gateway_command(
            self.gateway_client,
            command,
            lambda result: AssetFilePackStateVO(
                operation=op,
                packed_count=int(result.get("packed_count") or 0),
                unpacked_paths=tuple(FilePath(str(p)) for p in (result.get("unpacked_paths") or [])),
                resolved_files=tuple(FilePath(str(f)) for f in (result.get("resolved_files") or [])),
                missing_files=tuple(str(m) for m in (result.get("missing_files") or [])),
                success=SuccessFlag(bool(result.get("success", True))),
                message=str(result.get("message") or ""),
            ),
            lambda msg: AssetFilePackStateVO(
                operation=op,
                success=SuccessFlag(False),
                message=msg,
                error=ErrorMessage("gateway_unavailable"),
            ),
        )
