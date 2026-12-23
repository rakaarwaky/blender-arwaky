"""Dogfood tests for modules/layout CLI entry."""

from __future__ import annotations

from modules.root_cli_main_entry import _build_parser


def test_dogfood_cli_layout_actions_registered() -> None:
    parser = _build_parser()
    args = parser.parse_args(["layout", "get-scene-info"])
    assert args.action_name == "get_scene_info"

    layout_args = parser.parse_args(["layout", "create-collection", "--collection-name", "Props"])
    assert layout_args.action_name == "create_collection"
