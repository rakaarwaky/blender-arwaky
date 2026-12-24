from __future__ import annotations

from typing import Any

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.dispatcher.src.taxonomy_vse_action_constant import VSE_ACTION_SCHEMAS
from modules.root_cli_main_entry import _build_parser
from modules.vse.src.taxonomy_vse_vo import SequenceMutationVO, SequenceStateVO


class _FakeLauncher:
    pass


class _FakeVse:
    def __init__(self) -> None:
        self.calls: list[tuple[str, Any]] = []

    async def inspect(self, limit: int = 100) -> SequenceStateVO:
        self.calls.append(("inspect", limit))
        return SequenceStateVO(sequence_present=True)

    async def create_strip(self, strip_type, strip_name, filepath, channel, frame_start, frame_end=None, **kwargs):
        self.calls.append(("create_strip", (strip_type, strip_name, filepath, channel, frame_start, frame_end, kwargs)))
        return SequenceMutationVO(changed=True, strip_name=strip_name)

    async def remove_strip(self, strip_name: str):
        self.calls.append(("remove_strip", strip_name))
        return SequenceMutationVO(changed=True, strip_name=strip_name)

    async def configure_channel(self, channel: int, **kwargs):
        self.calls.append(("configure_channel", (channel, kwargs)))
        return SequenceMutationVO(changed=True)

    async def edit_timeline(self, request):
        self.calls.append(("edit_timeline", request))
        return SequenceMutationVO(changed=True)

    async def manage_meta_strip(self, request):
        self.calls.append(("manage_meta_strip", request))
        return SequenceMutationVO(changed=True)

    async def add_effect_strip(self, request):
        self.calls.append(("add_effect_strip", request))
        return SequenceMutationVO(changed=True)

    async def configure_strip_modifier(self, request):
        self.calls.append(("configure_strip_modifier", request))
        return SequenceMutationVO(changed=True)

    async def apply_fades(self, request):
        self.calls.append(("apply_fades", request))
        return SequenceMutationVO(changed=True)

    async def configure_retiming(self, request):
        self.calls.append(("configure_retiming", request))
        return SequenceMutationVO(changed=True)

    async def create_text_strip(self, request):
        self.calls.append(("create_text_strip", request))
        return SequenceMutationVO(changed=True)

    async def configure_text_strip(self, request):
        self.calls.append(("configure_text_strip", request))
        return SequenceMutationVO(changed=True)

    async def export_subtitles(self, output_path: str):
        self.calls.append(("export_subtitles", output_path))
        return SequenceMutationVO(changed=True, output_path=output_path)

    async def configure_proxies(self, request):
        self.calls.append(("configure_proxies", request))
        return SequenceMutationVO(changed=True)

    async def rebuild_proxies(self, strip_name: str):
        self.calls.append(("rebuild_proxies", strip_name))
        return SequenceMutationVO(changed=True)

    async def refresh_sequencer(self, request=None):
        self.calls.append(("refresh_sequencer", request))
        return SequenceMutationVO(changed=True)

    async def render(self, output_path: str, frame_start=None, frame_end=None):
        self.calls.append(("render", (output_path, frame_start, frame_end)))
        return SequenceMutationVO(changed=True, output_path=output_path)

    async def match_render_size(self, strip_name=None):
        self.calls.append(("match_render_size", strip_name))
        return SequenceMutationVO(changed=True, strip_name=strip_name)


def test_cli_router_executes_all_18_vse_actions() -> None:
    fake_vse = _FakeVse()
    router = CliActionRouter(_FakeLauncher(), vse=fake_vse)

    payloads = {
        "inspect_sequence_editor": {"limit": "25"},
        "create_sequence_strip": {"strip_type": "COLOR", "strip_name": "Bg", "channel": 1, "frame_start": 1},
        "remove_sequence_strip": {"strip_name": "Bg"},
        "configure_sequence_channel": {"channel": 1, "lock": False, "mute": True},
        "edit_sequence_timeline": {"operation": "split", "strip_names": ("ClipA",), "frame": 10},
        "manage_sequence_meta_strip": {"operation": "meta_make", "strip_names": ["A", "B"]},
        "add_sequence_effect": {"effect_type": "GLOW", "target_strips": ("ClipA",)},
        "configure_sequence_modifier": {
            "strip_name": "ClipA",
            "modifier_action": "reorder",
            "modifier_name": "Mod",
            "parameters": '{"direction": "DOWN"}',
        },
        "apply_sequence_fades": {"target_strips": ("ClipA",), "fade_duration": 15},
        "configure_sequence_retiming": {"strip_name": "ClipA", "operation": "set_speed", "speed": 2.0},
        "create_sequence_text_strip": {
            "strip_name": "T",
            "text": "Hi",
            "color": "1,0,0,1",
            "location": [0.5, 0.2],
        },
        "configure_sequence_text_strip": {"strip_name": "T", "align_x": "CENTER"},
        "export_sequence_subtitles": {"output_path": "/tmp/out.srt"},
        "configure_sequence_proxies": {"strip_name": "ClipA", "enabled": False, "sizes": [25, 100]},
        "rebuild_sequence_proxies": {"strip_name": "ClipA"},
        "refresh_sequencer_cache": {"use_prefetch": False, "cache_memory_limit_mb": 256},
        "render_sequence": {"output_path": "/tmp/out.mp4", "frame_start": 1, "frame_end": 10},
        "match_sequence_render_size": {"strip_name": "ClipA"},
    }
    assert set(payloads) == set(VSE_ACTION_SCHEMAS)

    for action_name, params in payloads.items():
        res = router.execute_action(action_name, params)
        assert isinstance(res, dict)

    assert len(fake_vse.calls) == 18

    # Verify bool is not coerced as int, text/font_size stay None when omitted, and False booleans pass through
    cfg_txt_call = next(arg for name, arg in fake_vse.calls if name == "configure_text_strip")
    assert cfg_txt_call.text is None
    assert cfg_txt_call.font_size is None

    prx_call = next(arg for name, arg in fake_vse.calls if name == "configure_proxies")
    assert prx_call.enabled is False
    assert prx_call.sizes == (25, 100)

    ref_call = next(arg for name, arg in fake_vse.calls if name == "refresh_sequencer")
    assert ref_call.use_prefetch is False
    assert ref_call.cache_memory_limit_mb == 256


def test_cli_router_vse_rejects_bool_as_int_and_unknown_action() -> None:
    fake_vse = _FakeVse()
    router = CliActionRouter(_FakeLauncher(), vse=fake_vse)

    router.execute_action("inspect_sequence_editor", {"limit": True})
    assert fake_vse.calls[-1] == ("inspect", 100)

    with pytest.raises(ValueError, match="Unsupported VSE action"):
        router._execute_vse("unknown_vse_action", {})


def test_cli_parser_supports_negative_boolean_flags() -> None:
    parser = _build_parser()
    args = parser.parse_args(["vse", "configure-sequence-channel", "--channel", "1", "--no-lock", "--mute"])
    assert args.lock is False
    assert args.mute is True

    prx_args = parser.parse_args(
        ["vse", "configure-sequence-proxies", "--strip-name", "ClipA", "--no-enabled", "--sizes", "25", "--sizes", "50"]
    )
    assert prx_args.enabled is False
    assert prx_args.sizes == [25, 50]
