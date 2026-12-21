from __future__ import annotations

import ast
import math
from pathlib import Path

import pytest

from modules.vse.src import (
    IVseAggregate,
    IVseEffectProtocol,
    IVseProxyProtocol,
    IVseRenderProtocol,
    IVseRetimingProtocol,
    IVseStripProtocol,
    IVseTextProtocol,
    IVseTimelineProtocol,
    VseEffectExecutor,
    VseEffectRequestVO,
    VseProxyExecutor,
    VseProxyRequestVO,
    VseRenderExecutor,
    VseRetimingExecutor,
    VseRetimingRequestVO,
    VseStripExecutor,
    VseTextExecutor,
    VseTextRequestVO,
    VseTimelineExecutor,
    VseTimelineRequestVO,
    create_vse_container,
    create_vse_feature,
)
from modules.vse.src.utility_vse_code_builder import execute_gateway_code, parse_mutation_result


class FakeGateway:
    def __init__(self, result):
        self._results = list(result) if isinstance(result, list) else None
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str):
        ast.parse(code)
        self.codes.append(code)
        if self._results is not None:
            return self._results.pop(0) if self._results else {}
        return self.result


def test_vse_container_exposes_all_seven_protocols_and_aggregate() -> None:
    gateway = FakeGateway({})
    container = create_vse_container(gateway)
    orchestrator = container.get_orchestrator()

    assert isinstance(orchestrator, IVseAggregate)
    assert isinstance(orchestrator, IVseStripProtocol)
    assert isinstance(orchestrator, IVseTimelineProtocol)
    assert isinstance(orchestrator, IVseEffectProtocol)
    assert isinstance(orchestrator, IVseRetimingProtocol)
    assert isinstance(orchestrator, IVseTextProtocol)
    assert isinstance(orchestrator, IVseProxyProtocol)
    assert isinstance(orchestrator, IVseRenderProtocol)


@pytest.mark.asyncio
async def test_execute_gateway_code_rejects_non_mapping_and_parses_full_mutation() -> None:
    class BadGateway:
        async def execute_blender_code(self, _code: str):
            return "not-a-mapping"

    with pytest.raises(RuntimeError, match="non-object"):
        await execute_gateway_code(BadGateway(), "x = 1")

    parsed = parse_mutation_result(
        {
            "changed": False,
            "strip_name": "ClipA",
            "strip_type": "MOVIE",
            "output_path": "/tmp/out.mp4",
            "frame_start": 10,
            "frame_end": 50,
            "message": "No change",
            "details": {"channel": 2},
        },
        default_strip_name="Fallback",
    )
    assert parsed.changed is False
    assert parsed.strip_name == "ClipA"
    assert parsed.strip_type == "MOVIE"
    assert parsed.output_path == "/tmp/out.mp4"
    assert parsed.frame_start == 10
    assert parsed.frame_end == 50
    assert parsed.message == "No change"
    assert parsed.details == {"channel": 2}


@pytest.mark.asyncio
async def test_vse_inspection_and_limit_bounds() -> None:
    gateway = FakeGateway(
        {
            "sequence_present": True,
            "strips": [
                {
                    "name": "Color",
                    "strip_type": "COLOR",
                    "channel": 1,
                    "frame_start": 1,
                    "frame_final": 24,
                    "filepath": None,
                }
            ],
        }
    )

    result = await create_vse_feature(gateway).inspect(limit=50)
    assert result.sequence_present is True
    assert result.strips[0].strip_type == "COLOR"
    assert result.strips[0].frame_final == 24
    assert "[:50]" in gateway.codes[-1]

    with pytest.raises(ValueError, match="limit must be between"):
        await VseStripExecutor(gateway).inspect(0)
    with pytest.raises(ValueError, match="limit must be between"):
        await VseStripExecutor(gateway).inspect(1001)


@pytest.mark.asyncio
async def test_vse_strip_types_and_validation() -> None:
    gateway = FakeGateway(
        [
            {"changed": True, "strip_name": "Color", "strip_type": "COLOR"},
            {"changed": True, "strip_name": "SceneStrip", "strip_type": "SCENE"},
            {"changed": True, "strip_name": "MaskStrip", "strip_type": "MASK"},
            {"changed": True, "strip_name": "ClipStrip", "strip_type": "MOVIECLIP"},
            {"changed": True, "strip_name": "ImgStrip", "strip_type": "IMAGE"},
            {"changed": True, "strip_name": "SndStrip", "strip_type": "SOUND"},
            {"changed": True, "strip_name": "Color", "message": "Removed"},
            {"changed": True, "strip_name": "Color", "details": {"channel": 1}},
        ]
    )
    vse = create_vse_feature(gateway)

    res_color = await vse.create_strip("color", "Color", None, 1, 10)
    assert res_color.changed is True
    assert "34" in gateway.codes[-1]

    res_scene = await vse.create_strip("SCENE", "SceneStrip", None, 1, 1, scene_name="Main")
    assert res_scene.strip_type == "SCENE"
    assert '"Main"' in gateway.codes[-1]

    res_mask = await vse.create_strip("MASK", "MaskStrip", None, 1, 1, mask_name="MaskA")
    assert res_mask.strip_type == "MASK"
    assert '"MaskA"' in gateway.codes[-1]

    await vse.create_strip("MOVIECLIP", "ClipStrip", "/tmp/clip.mp4", 1, 1, 50)
    await vse.create_strip("IMAGE", "ImgStrip", "/tmp/img.png", 1, 1, 50)
    await vse.create_strip("SOUND", "SndStrip", "/tmp/audio.wav", 2, 1, 50)
    await vse.remove_strip("Color")
    ch = await vse.configure_channel(1, channel_name="Video", lock=True, mute=False, strip_name="Color")
    assert ch.details == {"channel": 1}

    executor = VseStripExecutor(gateway)
    with pytest.raises(ValueError, match="Unsupported sequence strip type"):
        await executor.create_strip("UNKNOWN", "X", None, 1, 1, 10)
    with pytest.raises(ValueError, match="frame_end must be greater"):
        await executor.create_strip("COLOR", "X", None, 1, 10, 10)
    with pytest.raises(ValueError, match="filepath is required"):
        await executor.create_strip("MOVIE", "Movie", None, 1, 1, 24)
    with pytest.raises(ValueError, match="mask_name is required"):
        await executor.create_strip("MASK", "Mask", None, 1, 1, 24)
    with pytest.raises(ValueError, match="channel must be between"):
        await executor.configure_channel(129)
    with pytest.raises(ValueError, match="strip_name must be"):
        await executor.configure_channel(1, strip_name="   ")


@pytest.mark.asyncio
async def test_vse_timeline_and_meta_strip_operations_and_validation() -> None:
    gateway = FakeGateway(
        [
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True},
            {"changed": True, "strip_name": "IntroMeta"},
            {"changed": True, "strip_name": "IntroMeta"},
        ]
    )
    vse = create_vse_feature(gateway)

    res1 = await vse.edit_timeline(
        VseTimelineRequestVO(operation="split", strip_names=("ClipA",), frame=25, split_mode="soft")
    )
    assert res1.changed is True
    assert '"SOFT"' in gateway.codes[-1]

    res2 = await vse.edit_timeline(VseTimelineRequestVO(operation="set_range_to_strips"))
    assert res2.changed is True

    res3 = await vse.manage_meta_strip(
        VseTimelineRequestVO(operation="meta_make", strip_names=("ClipA", "ClipB"), meta_name="IntroMeta")
    )
    assert res3.strip_name == "IntroMeta"

    res4 = await vse.manage_meta_strip(VseTimelineRequestVO(operation="meta_separate", strip_names=("IntroMeta",)))
    assert res4.changed is True

    executor = VseTimelineExecutor(gateway)
    with pytest.raises(ValueError, match="Unsupported timeline operation"):
        await executor.edit_timeline(VseTimelineRequestVO(operation="bogus", strip_names=("ClipA",)))
    with pytest.raises(ValueError, match="strip_names are required"):
        await executor.edit_timeline(VseTimelineRequestVO(operation="slip"))
    with pytest.raises(ValueError, match="split_mode must be SOFT or HARD"):
        await executor.edit_timeline(VseTimelineRequestVO(operation="split", strip_names=("ClipA",), split_mode="BAD"))
    with pytest.raises(ValueError, match="meta_name must be 1-128"):
        await executor.manage_meta_strip(
            VseTimelineRequestVO(operation="meta_make", strip_names=("A", "B"), meta_name="x" * 129)
        )
    with pytest.raises(ValueError, match="meta_make requires at least two strips"):
        await executor.manage_meta_strip(VseTimelineRequestVO(operation="meta_make", strip_names=("ClipA",)))
    with pytest.raises(ValueError, match="frame must be between"):
        await executor.edit_timeline(VseTimelineRequestVO(operation="slip", strip_names=("A",), offset=200000))


@pytest.mark.asyncio
async def test_vse_effects_modifiers_and_fades_and_validation() -> None:
    gateway = FakeGateway(
        [
            {"changed": True, "strip_name": "GlowFX"},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "ClipA"},
        ]
    )
    vse = create_vse_feature(gateway)

    fx = await vse.add_effect_strip(VseEffectRequestVO(effect_type="glow", target_strips=("ClipA",), channel=2))
    assert fx.changed is True
    assert '"GLOW"' in gateway.codes[-1]

    await vse.configure_strip_modifier(
        VseEffectRequestVO(
            target_strips=("ClipA",),
            modifier_action="ADD",
            modifier_type="compositor",
            modifier_name="CompMod",
            node_group_name="VSEGrade",
            mask_name="MaskA",
        )
    )
    assert '"add"' in gateway.codes[-1]
    assert '"COMPOSITOR"' in gateway.codes[-1]
    assert '"VSEGrade"' in gateway.codes[-1]

    await vse.configure_strip_modifier(
        VseEffectRequestVO(
            target_strips=("ClipA",),
            modifier_action="reorder",
            modifier_name="CompMod",
            parameters={"direction": "down"},
        )
    )
    assert "strip_modifier_move" in gateway.codes[-1]

    await vse.configure_strip_modifier(
        VseEffectRequestVO(
            target_strips=("ClipA",),
            modifier_action="configure",
            modifier_name="CompMod",
            parameters={"mute": True},
        )
    )
    assert "setattr(mod, key, val)" in gateway.codes[-1]

    await vse.configure_strip_modifier(
        VseEffectRequestVO(target_strips=("ClipA",), modifier_action="remove", modifier_name="CompMod")
    )
    await vse.apply_fades(VseEffectRequestVO(target_strips=("ClipA",), fade_type="in_out", fade_duration=12))
    assert '"IN_OUT"' in gateway.codes[-1]
    await vse.apply_fades(VseEffectRequestVO(target_strips=("ClipA", "ClipB"), fade_type="CROSSFADE_SOUNDS"))
    assert "crossfade_sounds()" in gateway.codes[-1]

    executor = VseEffectExecutor(gateway)
    with pytest.raises(ValueError, match="requires two input strips"):
        await executor.add_effect_strip(VseEffectRequestVO(effect_type="CROSS", target_strips=("ClipA",)))
    with pytest.raises(ValueError, match="frame_end must be greater"):
        await executor.add_effect_strip(
            VseEffectRequestVO(effect_type="GLOW", target_strips=("ClipA",), frame_start=20, frame_end=10)
        )
    with pytest.raises(ValueError, match="modifier_name is required"):
        await executor.configure_strip_modifier(VseEffectRequestVO(target_strips=("ClipA",), modifier_action="remove"))
    with pytest.raises(ValueError, match="reorder direction must be UP or DOWN"):
        await executor.configure_strip_modifier(
            VseEffectRequestVO(
                target_strips=("ClipA",),
                modifier_action="reorder",
                modifier_name="M",
                parameters={"direction": "SIDEWAYS"},
            )
        )
    with pytest.raises(ValueError, match="parameters are required"):
        await executor.configure_strip_modifier(
            VseEffectRequestVO(target_strips=("ClipA",), modifier_action="configure", modifier_name="M")
        )
    with pytest.raises(ValueError, match="fade_duration must be between"):
        await executor.apply_fades(VseEffectRequestVO(target_strips=("ClipA",), fade_duration=0))


@pytest.mark.asyncio
async def test_vse_retiming_text_proxies_render_and_validation(tmp_path: Path) -> None:
    gateway = FakeGateway(
        [
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "Title", "strip_type": "TEXT"},
            {"changed": True, "strip_name": "Title", "strip_type": "TEXT"},
            {"changed": True, "output_path": str(tmp_path / "subtitles.srt")},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True, "strip_name": "ClipA"},
            {"changed": True},
            {"changed": True, "output_path": str(tmp_path / "out.mp4")},
            {"changed": True, "strip_name": "ClipA"},
        ]
    )
    vse = create_vse_feature(gateway)

    rt = await vse.configure_retiming(VseRetimingRequestVO(strip_name="ClipA", operation="set_speed", speed=1.5))
    assert rt.changed is True

    txt = await vse.create_text_strip(
        VseTextRequestVO(strip_name="Title", text="Hello", channel=3, frame_end=60, align_x="center", align_y="top")
    )
    assert txt.changed is True
    assert '"CENTER"' in gateway.codes[-1]
    assert '"TOP"' in gateway.codes[-1]

    cfg_txt = await vse.configure_text_strip(VseTextRequestVO(strip_name="Title", text="", align_x="left"))
    assert cfg_txt.changed is True
    assert "64" not in gateway.codes[-1]

    sub = await vse.export_subtitles(str(tmp_path / "subtitles.srt"))
    assert sub.output_path is not None

    prx = await vse.configure_proxies(VseProxyRequestVO(strip_name="ClipA", quality=80, timecode="free_run"))
    assert prx.changed is True
    assert '"FREE_RUN"' in gateway.codes[-1]

    await vse.rebuild_proxies("ClipA")
    await vse.refresh_sequencer(VseProxyRequestVO(use_prefetch=True, cache_memory_limit_mb=512))
    assert "memory_cache_limit" in gateway.codes[-1]
    assert "512" in gateway.codes[-1]

    rnd = await vse.render(str(tmp_path / "out.mp4"), frame_start=1, frame_end=24)
    assert rnd.output_path is not None

    match = await vse.match_render_size(None)
    assert match.changed is True

    rt_exec = VseRetimingExecutor(gateway)
    with pytest.raises(ValueError, match="Unsupported retiming operation"):
        await rt_exec.configure_retiming(VseRetimingRequestVO(strip_name="ClipA", operation="bad"))
    with pytest.raises(ValueError, match="speed must be between"):
        await rt_exec.configure_retiming(VseRetimingRequestVO(strip_name="ClipA", speed=math.nan))
    with pytest.raises(ValueError, match="duration must be between"):
        await rt_exec.configure_retiming(VseRetimingRequestVO(strip_name="ClipA", duration=0))

    txt_exec = VseTextExecutor(gateway)
    with pytest.raises(ValueError, match="<= 4096"):
        await txt_exec.create_text_strip(VseTextRequestVO(strip_name="T", text="x" * 4097))
    with pytest.raises(ValueError, match="font_size must be between"):
        await txt_exec.configure_text_strip(VseTextRequestVO(strip_name="T", font_size=2))
    with pytest.raises(ValueError, match="between 0.0 and 1.0"):
        await txt_exec.configure_text_strip(VseTextRequestVO(strip_name="T", color=(1.5, 0.0, 0.0, 1.0)))
    with pytest.raises(ValueError, match="location must be two finite floats"):
        await txt_exec.configure_text_strip(VseTextRequestVO(strip_name="T", location=(math.nan, 0.5)))
    with pytest.raises(ValueError, match="wrap_width must be a finite number"):
        await txt_exec.configure_text_strip(VseTextRequestVO(strip_name="T", wrap_width=-0.1))
    with pytest.raises(ValueError, match="output_path must end with"):
        await txt_exec.export_subtitles(str(tmp_path / "bad.txt"))
    with pytest.raises(ValueError, match="parent traversal"):
        await txt_exec.export_subtitles("../escape.srt")

    prx_exec = VseProxyExecutor(gateway)
    with pytest.raises(ValueError, match="sizes must be a non-empty subset"):
        await prx_exec.configure_proxies(VseProxyRequestVO(strip_name="ClipA", sizes=(10,)))
    with pytest.raises(ValueError, match="quality must be between"):
        await prx_exec.configure_proxies(VseProxyRequestVO(strip_name="ClipA", quality=101))
    with pytest.raises(ValueError, match="Unsupported timecode mode"):
        await prx_exec.configure_proxies(VseProxyRequestVO(strip_name="ClipA", timecode="INVALID"))
    with pytest.raises(ValueError, match="cache_memory_limit_mb must be between"):
        await prx_exec.refresh_sequencer(VseProxyRequestVO(cache_memory_limit_mb=32))

    rnd_exec = VseRenderExecutor(gateway)
    with pytest.raises(ValueError, match="must be a file path"):
        await rnd_exec.render(str(tmp_path))
    with pytest.raises(ValueError, match="greater than or equal to frame_start"):
        await rnd_exec.render(str(tmp_path / "r.mp4"), frame_start=20, frame_end=10)
    with pytest.raises(ValueError, match="strip_name must be"):
        await rnd_exec.match_render_size("   ")
