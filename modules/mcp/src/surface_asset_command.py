"""MCP surface for real Asset aggregate search and download workflows."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable

from modules.asset.contract_asset_aggregate import IAssetAggregate
from modules.asset.taxonomy_asset_vo import AssetDownloadCacheVO
from modules.common.taxonomy_core_vo import RequestId, SearchQuery, StringList, ToolName