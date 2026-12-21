"""Unit tests for all 8 Compositor AES subsystems and legacy compatibility."""

from __future__ import annotations

import ast
import math

import pytest

from modules.compositor.src.root_compositor_container import create_compositor_feature
from modules.compositor.src.taxonomy_compositor_vo import (
    CompositorColorRequestVO,
    CompositorFxRequestVO,
    CompositorGraphRequestVO,
    CompositorInputRequestVO,
    CompositorMaskRequestVO,
    CompositorOutputRequestVO,
    CompositorRoutingRequestVO,
    CompositorTransformRequestVO,
)
from modules.compositor.src.utility_compositor_result_parser import (
    parse_compositor_gateway_result,
    parse_compositor_mutation_vo,
)


class FakeGateway:
    def __init__(self, result: object) -> None:
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str) -> object:
        ast.parse(code)
        self.codes.append(code)
        return self.result


class FakeEventBus:
    def __init__(self, fail: bool = False) -> None:
        self.events: list[object] = []
        self.fail = fail

    async def emit(self, event: object) -> None:
        if self.fail:
            raise RuntimeError("bus down")
        self.events.append(event)


@pytest.mark.asyncio
async def test_compositor_inspection_returns_typed_graph() -> None:
    gateway = FakeGateway(
        {
            "use_nodes": True,
            "nodes": [{"name": "RGB", "node_type": "CompositorNodeRGB", "inputs": [], "outputs": ["Color"]}],
            "links": [],
            "effects": ["Effect1"],
        }
    )

    result = await create_compositor_feature(gateway).inspect_nodes()

    assert result.use_nodes is True
    assert result.nodes[0].node_type == "CompositorNodeRGB"
    assert result.effects == ("Effect1",)
    assert "__LIMIT__" not in gateway.codes[0]


@pytest.mark.asyncio
async def test_compositor_rejects_unlisted_node_type_before_gateway() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="Unsupported compositor node type"):
        await create_compositor_feature(gateway).create_node("CompositorNodeCustom")

    assert gateway.codes == []


@pytest.mark.asyncio
async def test_compositor_mutation_returns_typed_result() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "RGB", "use_nodes": True, "message": "created"})

    result = await create_compositor_feature(gateway).create_node("CompositorNodeRGB", "RGB")

    assert result.changed is True
    assert result.node_name == "RGB"


@pytest.mark.asyncio
async def test_fr001_input_create_configure_and_inspect() -> None:
    bus = FakeEventBus()
    gateway = FakeGateway({"changed": True, "node_name": "InputRGB", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway, event_emitter=bus)

    res = await agg.execute(
        CompositorInputRequestVO(
            operation="create",
            node_type="CompositorNodeRGB",
            node_name="InputRGB",
            color=(0.1, 0.2, 0.3, 1.0),
        )
    )
    assert res.changed is True
    assert len(bus.events) == 1

    with pytest.raises(ValueError, match="Unsupported compositor input node type"):
        await agg.create_input_node(CompositorInputRequestVO(node_type="CompositorNodeBlur"))


@pytest.mark.asyncio
async def test_fr002_output_file_viewer_and_frames_cache() -> None:
    gateway = FakeGateway(
        {
            "changed": True,
            "node_name": "Out1",
            "use_nodes": True,
            "output_path": "/tmp/out",
            "active_format": "OPEN_EXR_MULTILAYER",
            "item_count": 2,
            "message": "ok",
        }
    )
    agg = create_compositor_feature(gateway)

    res = await agg.execute(
        CompositorOutputRequestVO(
            operation="configure_output_file",
            node_name="Out1",
            base_path="/tmp/out",
            file_format="OPEN_EXR_MULTILAYER",
            color_mode="RGBA",
            items=({"name": "beauty", "path": "beauty_"}, {"name": "z", "path": "z_"}),
        )
    )
    assert res.active_format == "OPEN_EXR_MULTILAYER"
    assert res.item_count == 2

    viewer_res = await agg.configure_viewer(
        CompositorOutputRequestVO(node_name="Out1", set_active=True, use_alpha=False)
    )
    assert viewer_res.changed is True
    assert "CompositorNodeViewer" in gateway.codes[-1]

    with pytest.raises(ValueError, match="Unsupported compositor output format"):
        await agg.configure_output_file(CompositorOutputRequestVO(file_format="BOGUS"))

    cache_res = await agg.execute(
        CompositorOutputRequestVO(operation="set_frames_cache", use_compositor_frames_cache=True)
    )
    assert cache_res.changed is True

    with pytest.raises(ValueError, match="use_compositor_frames_cache must be specified"):
        await agg.set_frames_cache(CompositorOutputRequestVO())


@pytest.mark.asyncio
async def test_fr003_color_node_validation_and_execution() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "Exp1", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway)

    res = await agg.execute(
        CompositorColorRequestVO(
            operation="create",
            node_type="CompositorNodeExposure",
            node_name="Exp1",
            exposure=1.5,
        )
    )
    assert res.node_name == "Exp1"

    with pytest.raises(ValueError, match="finite"):
        await agg.create_color_node(CompositorColorRequestVO(node_type="CompositorNodeExposure", exposure=math.nan))

    with pytest.raises(ValueError, match="Unknown color space"):
        await agg.create_color_node(
            CompositorColorRequestVO(
                node_type="CompositorNodeConvertToDisplay",
                from_interop_id="unknown_space",
            )
        )


@pytest.mark.asyncio
async def test_fr004_fx_node_validation_and_z_warning() -> None:
    gateway = FakeGateway(
        {
            "changed": True,
            "node_name": "Defocus1",
            "use_nodes": True,
            "warnings": ["CompositorNodeDefocus created without Z pass linked"],
            "message": "ok",
        }
    )
    agg = create_compositor_feature(gateway)

    res = await agg.execute(
        CompositorFxRequestVO(
            operation="create",
            node_type="CompositorNodeDefocus",
            node_name="Defocus1",
            f_stop=2.8,
        )
    )
    assert len(res.warnings) == 1

    with pytest.raises(ValueError, match="size_x must be between"):
        await agg.create_fx_node(CompositorFxRequestVO(node_type="CompositorNodeBlur", size_x=-5.0))


@pytest.mark.asyncio
async def test_fr005_mask_data_and_matte_nodes() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "MaskA", "item_count": 3, "message": "ok"})
    agg = create_compositor_feature(gateway)

    res = await agg.execute(
        CompositorMaskRequestVO(
            operation="create_mask_data",
            mask_name="MaskA",
            points=((0.1, 0.1), (0.9, 0.1), (0.5, 0.9)),
        )
    )
    assert res.item_count == 3

    with pytest.raises(ValueError, match="normalized"):
        await agg.create_mask_data(CompositorMaskRequestVO(mask_name="BadMask", points=((1.5, 0.5),)))


@pytest.mark.asyncio
async def test_fr006_transform_node_bounds_and_scale() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "Crop1", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway)

    res = await agg.execute(
        CompositorTransformRequestVO(
            operation="create",
            node_type="CompositorNodeCrop",
            node_name="Crop1",
            min_x=10,
            max_x=100,
            min_y=10,
            max_y=100,
        )
    )
    assert res.node_name == "Crop1"

    with pytest.raises(ValueError, match="min_x < max_x"):
        await agg.create_transform_node(
            CompositorTransformRequestVO(node_type="CompositorNodeCrop", min_x=100, max_x=10)
        )

    with pytest.raises(ValueError, match="scale_x must be non-zero"):
        await agg.create_transform_node(CompositorTransformRequestVO(node_type="CompositorNodeTransform", scale_x=0.0))


@pytest.mark.asyncio
async def test_fr007_graph_link_effects_and_groups() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "Eff1", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway)

    link_res = await agg.set_link("Render Layers", "Image", "Composite", "Image")
    assert link_res.changed is True

    eff_res = await agg.execute(
        CompositorGraphRequestVO(
            operation="manage_effect",
            effect_operation="add",
            effect_name="Eff1",
            node_tree_name="GlowGroup",
        )
    )
    assert eff_res.node_name == "Eff1"

    grp_res = await agg.execute(
        CompositorGraphRequestVO(
            operation="instantiate_group",
            node_tree_name="GlowGroup",
            custom_group=True,
            allow_in_effect=True,
        )
    )
    assert grp_res.changed is True


@pytest.mark.asyncio
async def test_fr008_routing_split_and_normal_validation() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "Split1", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway)

    res = await agg.execute(
        CompositorRoutingRequestVO(
            operation="create",
            node_type="CompositorNodeSplit",
            node_name="Split1",
            axis="X",
            factor=0.5,
        )
    )
    assert res.node_name == "Split1"

    with pytest.raises(ValueError, match="factor must be in"):
        await agg.create_routing_node(CompositorRoutingRequestVO(node_type="CompositorNodeSplit", factor=1.5))

    with pytest.raises(ValueError, match="Normal vector must be non-zero"):
        await agg.create_routing_node(
            CompositorRoutingRequestVO(node_type="CompositorNodeNormal", normal=(0.0, 0.0, 0.0))
        )


@pytest.mark.asyncio
async def test_configure_paths_and_missing_node_name_validation() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "N1", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway)

    await agg.execute(CompositorInputRequestVO(operation="configure", node_name="N1", color=(1.0, 0.0, 0.0, 1.0)))
    await agg.execute(
        CompositorColorRequestVO(operation="configure", node_name="N1", exposure=0.5, premul_mode="key_to_premul")
    )
    await agg.execute(CompositorFxRequestVO(operation="configure", node_name="N1", size_x=4.0, filter_type="gauss"))
    await agg.execute(CompositorMaskRequestVO(operation="configure", node_name="N1", mask_name="MaskA"))
    await agg.execute(CompositorTransformRequestVO(operation="configure", node_name="N1", scale_x=2.0, scale_y=3.0))
    await agg.execute(CompositorRoutingRequestVO(operation="configure", node_name="N1", normal=(3.0, 4.0, 0.0)))

    assert "bpy.data.masks.get" in gateway.codes[3]
    assert '\\"scale_y\\": 3.0' in gateway.codes[4]
    assert '\\"normal\\": [0.6, 0.8, 0.0]' in gateway.codes[5]

    for bad_call in (
        agg.configure_input_node(CompositorInputRequestVO()),
        agg.configure_color_node(CompositorColorRequestVO()),
        agg.configure_fx_node(CompositorFxRequestVO()),
        agg.configure_matte_node(CompositorMaskRequestVO()),
        agg.configure_transform_node(CompositorTransformRequestVO()),
        agg.configure_routing_node(CompositorRoutingRequestVO()),
    ):
        with pytest.raises(ValueError, match="node_name is required"):
            await bad_call


@pytest.mark.asyncio
async def test_manage_effect_duplicate_move_and_validation() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "Eff1", "message": "ok"})
    agg = create_compositor_feature(gateway)

    await agg.execute(
        CompositorGraphRequestVO(
            operation="manage_effect",
            effect_operation="duplicate",
            effect_name="Eff1",
            node_name="Eff1_copy",
        )
    )
    assert "effects.new(" in gateway.codes[-1]

    await agg.execute(
        CompositorGraphRequestVO(
            operation="manage_effect",
            effect_operation="move_to_index",
            effect_name="Eff1",
            target_index=0,
        )
    )
    assert "effects.move(from_idx, target_idx)" in gateway.codes[-1]

    with pytest.raises(ValueError, match="target_index"):
        await agg.manage_compositor_effect(
            CompositorGraphRequestVO(operation="manage_effect", effect_operation="move_to_index", effect_name="Eff1")
        )

    with pytest.raises(ValueError, match="effect_name is required"):
        await agg.manage_compositor_effect(
            CompositorGraphRequestVO(operation="manage_effect", effect_operation="remove")
        )


@pytest.mark.asyncio
async def test_scale_y_rejected_on_non_scale_node() -> None:
    gateway = FakeGateway({"changed": True, "node_name": "S1", "message": "ok"})
    agg = create_compositor_feature(gateway)

    await agg.create_transform_node(
        CompositorTransformRequestVO(node_type="CompositorNodeScale", scale_x=1.5, scale_y=2.0)
    )
    assert "node.bl_idname == 'CompositorNodeScale'" in gateway.codes[-1]

    with pytest.raises(ValueError, match="scale_y is only supported on CompositorNodeScale"):
        await agg.create_transform_node(CompositorTransformRequestVO(node_type="CompositorNodeTransform", scale_y=2.0))


@pytest.mark.asyncio
async def test_execute_rejects_unknown_operations_and_swallows_emitter_errors() -> None:
    bus = FakeEventBus(fail=True)
    gateway = FakeGateway({"changed": True, "node_name": "N1", "use_nodes": True, "message": "ok"})
    agg = create_compositor_feature(gateway, event_emitter=bus)

    # Emitter failure should be swallowed, not propagated
    res = await agg.create_node("CompositorNodeRGB", "N1")
    assert res.changed is True
    assert bus.events == []

    with pytest.raises(ValueError, match="Unsupported CompositorOutputRequestVO operation"):
        await agg.execute(CompositorOutputRequestVO(operation="configure_output"))

    with pytest.raises(ValueError, match="Unsupported CompositorGraphRequestVO operation"):
        await agg.execute(CompositorGraphRequestVO(operation="bogus"))

    with pytest.raises(ValueError, match="Unsupported compositor request type"):
        await agg.execute("not_a_vo")  # type: ignore[arg-type]


def test_result_parser_handles_bool_nan_and_nested_results() -> None:
    vo = parse_compositor_mutation_vo({"changed": True, "item_count": True, "node_name": "X"})
    assert vo.item_count == 0

    vo_nan = parse_compositor_mutation_vo({"changed": True, "item_count": math.nan})
    assert vo_nan.item_count == 0

    parsed = parse_compositor_gateway_result({"result": '{"changed": false, "message": "ok", "item_count": 4}'})
    vo_nested = parse_compositor_mutation_vo(parsed)
    assert vo_nested.changed is False
    assert vo_nested.item_count == 4

    with pytest.raises(RuntimeError, match="non-object compositor result"):
        parse_compositor_gateway_result("{bad json")
