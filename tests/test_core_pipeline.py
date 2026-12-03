"""Deterministic unit tests for HyperPresenter Studio core Python modules."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, rel_path: str):
    file_path = REPO_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, str(file_path))
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


core_utils = _load_module("hp_core_utils", "04_assembly_capcut/core_utils.py")
proto_gen = _load_module("hp_generate_prototype", "01_prototype_opendesign/generate_prototype.py")
guide_gen = _load_module("hp_generate_shooting_guide", "03_presenter_aroll/generate_shooting_guide.py")


def test_get_project_root_points_to_repo() -> None:
    root = core_utils.get_project_root()
    assert root == REPO_ROOT
    assert (root / "run_pipeline.py").is_file()


def test_find_presenter_video_priority(tmp_path: Path) -> None:
    (tmp_path / "random_clip.mp4").write_bytes(b"0" * 16)
    (tmp_path / "my_presenter_v2.mp4").write_bytes(b"0" * 16)
    assert core_utils.find_presenter_video(str(tmp_path)).name == "my_presenter_v2.mp4"

    (tmp_path / "presenter.mp4").write_bytes(b"0" * 16)
    assert core_utils.find_presenter_video(str(tmp_path)).name == "presenter.mp4"


def test_find_presenter_video_empty_dir(tmp_path: Path) -> None:
    assert core_utils.find_presenter_video(str(tmp_path)) is None


def test_find_broll_video_prefers_canonical_name(tmp_path: Path) -> None:
    (tmp_path / "other.mp4").write_bytes(b"1" * 32)
    (tmp_path / "broll_motion.mp4").write_bytes(b"1" * 32)
    assert core_utils.find_broll_video(str(tmp_path)).name == "broll_motion.mp4"


def test_ensure_rounded_rect_window_assets_shapes() -> None:
    mask_3ch, border_bgr, border_alpha = core_utils.ensure_rounded_rect_window_assets(
        width=120, height=160, radius=16, theme="ink-wash"
    )
    assert mask_3ch.shape == (160, 120, 3)
    assert border_bgr.shape == (160, 120, 3)
    assert border_alpha.shape == (160, 120, 3)
    assert mask_3ch.dtype == np.float32
    assert float(mask_3ch.max()) <= 1.0
    assert float(mask_3ch.min()) >= 0.0
    # Center pixel inside rounded rect must be fully opaque
    assert mask_3ch[80, 60, 0] > 0.99


def test_register_jianying_draft_index_dedup_and_prepend(tmp_path: Path) -> None:
    core_utils.register_jianying_draft_index(tmp_path, "id-1", "folder_1", "Draft One")
    core_utils.register_jianying_draft_index(tmp_path, "id-2", "folder_2", "Draft Two")
    # Re-registering id-1 should deduplicate and move it to index 0
    core_utils.register_jianying_draft_index(tmp_path, "id-1", "folder_1", "Draft One")

    index_path = tmp_path / "root_meta_info.json"
    assert index_path.is_file()
    data = json.loads(index_path.read_text(encoding="utf-8"))
    store = data["all_draft_store"]
    assert len(store) == 2
    assert store[0]["draft_id"] == "id-1"
    assert store[1]["draft_id"] == "id-2"


@pytest.mark.parametrize("ratio,expected_w,expected_h", [("16:9", 1920, 1080), ("9:16", 1080, 1920)])
def test_export_design_tokens_schema(tmp_path: Path, ratio: str, expected_w: int, expected_h: int) -> None:
    out_file = tmp_path / f"tokens_{ratio.replace(':', 'x')}.json"
    proto_gen.export_design_tokens("Test Studio", "cyber-dark", str(out_file), ratio=ratio)
    assert out_file.is_file()
    tokens = json.loads(out_file.read_text(encoding="utf-8"))
    assert tokens["resolution"]["ratio"] == ratio
    assert tokens["resolution"]["width"] == expected_w
    assert tokens["resolution"]["height"] == expected_h
    assert "colors" in tokens and "typography" in tokens and "layout" in tokens


@pytest.mark.parametrize("ratio", ["16:9", "9:16"])
def test_generate_shooting_guide_markdown(ratio: str) -> None:
    md = guide_gen.generate_guide_markdown(
        title="HyperPresenter Demo",
        duration=10,
        core_command="npx hyper-presenter setup",
        ratio=ratio,
        theme="ink-wash",
    )
    assert "HyperPresenter Demo" in md
    assert ratio in md
    assert "10 秒" in md
    assert "npx hyper-presenter setup" in md
