from __future__ import annotations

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
    VseEffectRequestVO,
    VseProxyRequestVO,
    VseRetimingRequestVO,
    VseStripExecutor,
    VseTextRequestVO,
    VseTimelineRequestVO,
    create_vse_container,
    create_vse_feature,
)


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str):
        self.codes.append(code)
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
async def test_vse_inspection_returns_typed_strip_state() -> None:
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

    result = await create_vse_feature(gateway).inspect()

    assert result.sequence_present is True
    assert result.strips[0].strip_type == "COLOR"
    assert result.strips[0].frame_final == 24


@pytest.mark.asyncio
async def test_vse_color_strip_and_channel_config() -> None:
    gateway = FakeGateway({"changed": True, "strip_name": "Color", "strip_type": "COLOR"})

    result = await create_vse_feature(gateway).create_strip("COLOR", "Color", None, 1, 1, 24)
    assert result.changed is True
    assert result.strip_name == "Color"

    ch = await create_vse_feature(gateway).configure_channel(
        1, channel_name="Video", lock=True, mute=False
    )
    assert ch.changed is True
    assert len(gateway.codes) == 2


@pytest.mark.asyncio
async def test_vse_media_strip_requires_filepath_before_gateway() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="filepath is required"):
        await VseStripExecutor(gateway).create_strip("MOVIE", "Movie", None, 1, 1, 24)

    assert gateway.codes == []


@pytest.mark.asyncio
async def test_vse_rejects_out_of_range_channel() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="channel must be between"):
        await VseStripExecutor(gateway).create_strip("COLOR", "Color", None, 129, 1, 24)


@pytest.mark.asyncio
async def test_vse_timeline_and_meta_strip_operations() -> None:
    gateway = FakeGateway({"changed": True, "operation": "split", "affected_strips": ["ClipA"]})
    vse = create_vse_feature(gateway)

    res1 = await vse.edit_timeline(
        VseTimelineRequestVO(operation="split", strip_names=("ClipA",), frame=25, split_mode="SOFT")
    )
    assert res1.changed is True

    res2 = await vse.edit_timeline(VseTimelineRequestVO(operation="set_range_to_strips"))
    assert res2.changed is True

    res3 = await vse.manage_meta_strip(
        VseTimelineRequestVO(operation="meta_make", strip_names=("ClipA", "ClipB"), meta_name="IntroMeta")
    )
    assert res3.changed is True

    with pytest.raises(ValueError, match="meta_make requires at least two strips"):
        await vse.manage_meta_strip(VseTimelineRequestVO(operation="meta_make", strip_names=("ClipA",)))


@pytest.mark.asyncio
async def test_vse_effects_modifiers_and_fades() -> None:
    gateway = FakeGateway({"changed": True, "strip_name": "GlowFX"})
    vse = create_vse_feature(gateway)

    fx = await vse.add_effect_strip(VseEffectRequestVO(effect_type="GLOW", target_strips=("ClipA",), channel=2))
    assert fx.changed is True

    mod = await vse.configure_strip_modifier(
        VseEffectRequestVO(
            target_strips=("ClipA",),
            modifier_action="add",
            modifier_type="COLOR_BALANCE",
            modifier_name="Grade",
        )
    )
    assert mod.changed is True

    fade = await vse.apply_fades(VseEffectRequestVO(target_strips=("ClipA",), fade_type="IN_OUT", fade_duration=12))
    assert fade.changed is True


@pytest.mark.asyncio
async def test_vse_retiming_text_proxies_render() -> None:
    gateway = FakeGateway({"changed": True, "strip_name": "ClipA", "output_path": "/tmp/out.mp4"})
    vse = create_vse_feature(gateway)

    rt = await vse.configure_retiming(VseRetimingRequestVO(strip_name="ClipA", operation="set_speed", speed=1.5))
    assert rt.changed is True

    txt = await vse.create_text_strip(VseTextRequestVO(strip_name="Title", text="Hello", channel=3, frame_end=60))
    assert txt.changed is True

    cfg_txt = await vse.configure_text_strip(
        VseTextRequestVO(strip_name="Title", font_size=48, align_x="CENTER", align_y="TOP")
    )
    assert cfg_txt.changed is True

    sub = await vse.export_subtitles("/tmp/subtitles.srt")
    assert sub.changed is True

    prx = await vse.configure_proxies(VseProxyRequestVO(strip_name="ClipA", quality=80))
    assert prx.changed is True

    reb = await vse.rebuild_proxies("ClipA")
    assert reb.changed is True

    ref = await vse.refresh_sequencer(VseProxyRequestVO(use_prefetch=True, use_cache_final=True))
    assert ref.changed is True

    rnd = await vse.render("/tmp/out.mp4", frame_start=1, frame_end=24)
    assert rnd.changed is True

    match = await vse.match_render_size("ClipA")
    assert match.changed is True
