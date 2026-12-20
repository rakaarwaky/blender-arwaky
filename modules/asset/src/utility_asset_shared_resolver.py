"""Asset shared resolver: common security path validation and gateway dispatch."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from modules.security.src.taxonomy_security_vo import AccessMode, PathValidationVO

logger = logging.getLogger("BlenderMCPServer")


async def resolve_gateway_command(
    gateway_client: Any,
    command: dict[str, object],
    result_mapper: Callable[[dict[str, Any]], Any],
    unavailable_mapper: Callable[[str], Any],
) -> Any:
    """Dispatch a command through the gateway and map the response into a VO.

    Raises ValueError on validation-type errors and RuntimeError on
    generic gateway failures; returns an unavailable fallback when the
    gateway transport is not configured.
    """
    if gateway_client is None:
        return unavailable_mapper("Blender gateway is not configured")
    try:
        result = await gateway_client.execute_command(command)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("Asset management gateway operation %s failed: %s", command.get("type"), exc)
        raise RuntimeError(f"Gateway operation failed: {exc}") from exc

    if isinstance(result, dict) and result.get("status") == "error":
        err_msg = str(result.get("message", "Blender operation failed"))
        if result.get("error_type") == "validation" or any(
            token in err_msg.lower() for token in ("not found", "not marked", "invalid", "does not exist")
        ):
            raise ValueError(err_msg)
        raise RuntimeError(err_msg)

    return result_mapper(result if isinstance(result, dict) else {})


async def validate_asset_path(
    security_validator: Any,
    target_path: str,
    access_mode: AccessMode,
    context: str,
) -> None:
    """Validate a path through the security policy when a validator is available."""
    if security_validator is None:
        return
    validation = await security_validator.validate_path(
        PathValidationVO(
            target_path=target_path,
            access_mode=access_mode,
            operation_context=context,
        )
    )
    if not validation.allowed:
        raise ValueError(validation.denial_reason or f"Path rejected by security policy: {target_path}")
