from __future__ import annotations

import pytest

from modules.geometry.src.utility_geometry_nodes_result_parser import (
    parse_group_result,
    parse_mutation_result,
)


def test_parse_group_result_drops_non_mapping_entries_and_non_list_attrs() -> None:
    parsed = parse_group_result(
        {
            "name": "GeoTree",
            "node_count": 3,
            "links": [
                "bad-entry",
                {
                    "from_node": "A",
                    "from_socket": "Out",
                    "to_node": "B",
                    "to_socket": "In",
                },
            ],
            "sockets": [
                123,
                {"name": "Geometry", "socket_type": "NodeSocketGeometry", "is_output": True},
            ],
            "attribute_names": "not-a-list",
        }
    )
    assert parsed.name == "GeoTree"
    assert parsed.node_count == 3
    assert len(parsed.links) == 1
    assert len(parsed.sockets) == 1
    assert parsed.attribute_names == ()


@pytest.mark.parametrize(
    "payload",
    [
        {"node_count": 1, "links": [], "sockets": []},
        {"name": 123, "node_count": 1, "links": [], "sockets": []},
        {"name": "G", "links": [], "sockets": []},
        {"name": "G", "node_count": "3", "links": [], "sockets": []},
        {"name": "G", "node_count": True, "links": [], "sockets": []},
        {"name": "G", "node_count": 1, "links": "oops", "sockets": []},
        {"name": "G", "node_count": 1, "links": [], "sockets": "oops"},
    ],
)
def test_parse_group_result_rejects_missing_or_malformed_required_keys(payload: dict[str, object]) -> None:
    with pytest.raises(RuntimeError):
        parse_group_result(payload)


def test_parse_mutation_result_uses_default_group_name_when_omitted() -> None:
    parsed = parse_mutation_result({"changed": True, "warnings": "not-a-list"}, default_group_name="FallbackGeo")
    assert parsed.group_name == "FallbackGeo"
    assert parsed.changed is True
    assert parsed.warnings == ()


@pytest.mark.parametrize(
    "payload",
    [
        {"group_name": "G"},
        {"group_name": "G", "changed": "yes"},
        {"group_name": 123, "changed": True},
    ],
)
def test_parse_mutation_result_rejects_missing_or_malformed_required_keys(payload: dict[str, object]) -> None:
    with pytest.raises(RuntimeError):
        parse_mutation_result(payload)
