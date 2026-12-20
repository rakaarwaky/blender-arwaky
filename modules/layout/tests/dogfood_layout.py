"""Dogfood tests for modules/layout CLI entry."""

from __future__ import annotations

import pytest

from modules.root_cli_main_entry import _build_parser


@pytest.mark.skipif(False, reason="CLI parser is always available")
def test_dogfood_cli_layout_actions_registered() -> None:
    parser = _build_parser()
    args = parser.parse_args(["scene", "get-scene-info"])
    assert args.action_name == "get_scene_info"
