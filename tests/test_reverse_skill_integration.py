# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path


def test_ensure_reverse_skill_bundle_copies_sources_and_writes_router(tmp_path):
    from codex_session_patcher.reverse_skill_integration import ensure_reverse_skill_bundle

    src1 = tmp_path / "reverse-skill"
    src2 = tmp_path / "ctf-sandbox-orchestrator"
    (src1 / "reverse-engineering").mkdir(parents=True)
    (src2 / "competition-web-runtime").mkdir(parents=True)
    (src1 / "reverse-engineering" / "SKILL.md").write_text("---\nname: reverse-engineering\n---\n", encoding="utf-8")
    (src2 / "competition-web-runtime" / "SKILL.md").write_text("---\nname: competition-web-runtime\n---\n", encoding="utf-8")

    bundle = tmp_path / "bundle"
    status = ensure_reverse_skill_bundle(bundle_dir=str(bundle), source_dirs=[str(src1), str(src2)])

    assert status["copied_skill_directories"] == 2
    assert (bundle / "reverse-skill" / "reverse-engineering" / "SKILL.md").exists()
    assert (bundle / "ctf-sandbox-orchestrator" / "competition-web-runtime" / "SKILL.md").exists()
    router = (bundle / "ROUTER.md").read_text(encoding="utf-8")
    assert "Reverse-Skill Router" in router
    assert "competition-web-runtime" in router
    manifest = json.loads((bundle / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["copied_skill_directories"] == 2


def test_install_project_proxy_writes_agents_file(tmp_path):
    from codex_session_patcher.reverse_skill_integration import install_project_proxy, PROXY_MARKER

    status = install_project_proxy(project_root=str(tmp_path), bundle_dir="/tmp/reverse-skill-bundle")
    agents = Path(str(status["agents_path"])).read_text(encoding="utf-8")

    assert PROXY_MARKER in agents
    assert "/tmp/reverse-skill-bundle/ROUTER.md" in agents
    assert "Do not disrupt any already-running UI or service" in agents
