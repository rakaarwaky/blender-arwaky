"""MCP surface for real Asset aggregate search and download workflows."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable

from modules.asset.src.contract_asset_aggregate import IAssetAggregate
from modules.asset.src.taxonomy_asset_vo import AssetDownloadCacheVO
from modules.common import RequestId, SearchQuery, StringList, ToolName