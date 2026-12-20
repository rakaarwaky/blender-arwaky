"""Asset telemetry utility.

Emits FRD-specified asset telemetry events via diagnostics logging.
Stateless helper used by the asset orchestrator (AES405: no free functions
inside agent modules).
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

logger = logging.getLogger("BlenderMCPServer")


def emit_asset_event(event_name: str, **kwargs: object) -> None:
    """Emit FRD-specified telemetry event via diagnostics logging.

    FRD Events: asset_searched, asset_downloaded, asset_cached,
    asset_extracted, asset_imported, provider_degraded,
    asset_marked, asset_cleared, asset_tag_added, asset_tag_removed,
    asset_preview_generated, catalog_created, catalog_deleted,
    catalogs_saved, library_refreshed, bundle_installed,
    datablocks_linked, datablocks_appended, files_packed,
    files_unpacked, missing_files_checked, external_paths_normalized
    """
    payload = {
        "event": event_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **kwargs,
    }
    logger.info("telemetry.asset.event=%s payload=%s", event_name, payload)
