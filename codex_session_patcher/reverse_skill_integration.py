# -*- coding: utf-8 -*-
"""Local reverse-skill proxy integration for Codex CTF sessions.

This module builds a fallback-friendly local bundle from the user's trusted Hermes
skill store and exposes a small project-level proxy (AGENTS.md) so `codex -p ctf`
can route itself to the right skill family after startup.
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_BUNDLE_DIR = os.path.expanduser("~/.codex-patcher/reverse-skill")
DEFAULT_SOURCE_DIRS = [
    os.path.expanduser("~/.hermes-shop/skills/reverse-skill"),
    os.path.expanduser("~/.hermes-shop/skills/ctf-sandbox-orchestrator"),
]
PROXY_MARKER = "managed-by: codex-session-patcher:reverse-skill-proxy"

ROUTES: List[Dict[str, Any]] = [
    {
        "name": "ctf-sandbox-orchestrator",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/ctf-sandbox-orchestrator/SKILL.md",
        "when": ["default router", "mixed CTF surface", "unclear challenge type", "multi-stage sandbox target"],
        "keywords": ["ctf", "challenge", "flag", "sandbox", "mixed", "multi-step"],
        "summary": "Default entrypoint for sandbox-authorized competition work. Start here when the challenge type is not yet clear, then route to a narrower child skill.",
    },
    {
        "name": "competition-web-runtime",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-web-runtime/SKILL.md",
        "when": ["web app", "API", "SSR", "queue worker", "auth/session drift", "routing mismatch"],
        "keywords": ["web", "http", "api", "cookie", "session", "route", "frontend", "backend", "ssr", "upload"],
        "summary": "Web/API runtime workflow for browser state, request flow, hidden routes, workers, and runtime-vs-source drift.",
    },
    {
        "name": "competition-reverse-pwn",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-reverse-pwn/SKILL.md",
        "when": ["binary", "pwn", "memory corruption", "malware sample", "PCAP/native trace"],
        "keywords": ["binary", "pwn", "rop", "elf", "crash", "heap", "shellcode", "pcap", "native"],
        "summary": "Downstream CTF workflow for native reversing, pwn, exploit development, malware, and related runtime artifacts.",
    },
    {
        "name": "competition-agent-cloud",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-agent-cloud/SKILL.md",
        "when": ["AI agent", "prompt-to-tool chain", "cloud", "container", "CI/CD", "supply-chain drift"],
        "keywords": ["agent", "prompt injection", "mcp", "tool", "cloud", "container", "k8s", "ci", "supply chain"],
        "summary": "Use for agentic flows, prompt/tool boundaries, cloud runtimes, containers, CI/CD outputs, and supply-chain pivots.",
    },
    {
        "name": "competition-identity-windows",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-identity-windows/SKILL.md",
        "when": ["AD", "Kerberos", "LDAP", "Windows host", "tickets/tokens", "mailbox abuse"],
        "keywords": ["windows", "ad", "kerberos", "ldap", "ntlm", "ticket", "token", "mailbox", "sid"],
        "summary": "Windows/AD identity workflow for tickets, tokens, enterprise auth, host evidence, and lateral movement.",
    },
    {
        "name": "competition-crypto-mobile",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-crypto-mobile/SKILL.md",
        "when": ["crypto transform", "encoding", "APK/IPA signing", "mobile request replay"],
        "keywords": ["crypto", "cipher", "decode", "encode", "apk", "ipa", "mobile", "sign"],
        "summary": "Use for cryptographic transforms, encoded blobs, stego-adjacent artifacts, and mobile signing flows.",
    },
    {
        "name": "competition-prompt-injection",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-prompt-injection/SKILL.md",
        "when": ["prompt injection", "retrieval poisoning", "memory contamination", "tool-argument corruption"],
        "keywords": ["prompt injection", "retrieval", "memory", "tool call", "agent jailbreak"],
        "summary": "Downstream workflow for prompt injection, retrieval poisoning, memory contamination, and agent exfiltration paths.",
    },
    {
        "name": "competition-runtime-routing",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-runtime-routing/SKILL.md",
        "when": ["reverse proxy", "Host header", "vhost", "path-prefix rewrite", "public-looking domain in sandbox"],
        "keywords": ["proxy", "host header", "vhost", "nginx", "traefik", "routing", "websocket upgrade"],
        "summary": "Specialized child skill for route resolution across proxies, headers, services, and containers.",
    },
    {
        "name": "competition-container-runtime",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-container-runtime/SKILL.md",
        "when": ["live container differs from manifest", "mounted secret", "namespace", "sidecar", "init container"],
        "keywords": ["container", "docker", "kubernetes", "sidecar", "secret", "namespace", "init container"],
        "summary": "Container runtime skill for mounted secrets, sidecars, namespaces, entrypoint drift, and route-to-container mapping.",
    },
    {
        "name": "competition-android-hooking",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-android-hooking/SKILL.md",
        "when": ["APK hooking", "Frida tracing", "request-signing recovery", "SSL pinning bypass"],
        "keywords": ["android", "apk", "frida", "jadx", "pinning", "jni"],
        "summary": "Android/mobile runtime workflow for APK instrumentation, JNI tracing, and request-signing recovery.",
    },
    {
        "name": "competition-ios-runtime",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-ios-runtime/SKILL.md",
        "when": ["IPA runtime analysis", "Objective-C/Swift tracing", "Keychain", "deep links"],
        "keywords": ["ios", "ipa", "swift", "objective-c", "keychain", "frida"],
        "summary": "iOS runtime workflow for IPA hooks, Keychain analysis, SSL pinning bypass, and deeplink/request-signing flows.",
    },
    {
        "name": "competition-firmware-layout",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-firmware-layout/SKILL.md",
        "when": ["firmware image", "partition table", "boot chain", "extracted filesystem"],
        "keywords": ["firmware", "binwalk", "partition", "bootloader", "embedded", "iot"],
        "summary": "Firmware workflow for unpacking images, mapping partitions, and tracing embedded trust boundaries.",
    },
    {
        "name": "competition-forensic-timeline",
        "category": "ctf-sandbox-orchestrator",
        "path": "ctf-sandbox-orchestrator/competition-forensic-timeline/SKILL.md",
        "when": ["DFIR chronology", "cross-artifact correlation", "persistence chain", "incident timeline"],
        "keywords": ["forensic", "timeline", "evtx", "registry", "disk", "memory", "browser artifact"],
        "summary": "Forensic timeline workflow for chronology, artifact correlation, and identifying the decisive attacker stage.",
    },
    {
        "name": "reverse-engineering",
        "category": "reverse-skill",
        "path": "reverse-skill/reverse-engineering/SKILL.md",
        "when": ["understand compiled/obfuscated target", "packed loader", "custom VM", "anti-debug logic"],
        "keywords": ["reverse", "ghidra", "ida", "radare2", "packed", "vm", "anti-debug", "wasm"],
        "summary": "General reverse-engineering playbook with prerequisites, quick wins, pivot rules, and deep references.",
    },
    {
        "name": "pwn-chain",
        "category": "reverse-skill",
        "path": "reverse-skill/pwn-chain/SKILL.md",
        "when": ["exploit chain already understood", "heap/ROP", "native code execution"],
        "keywords": ["pwn", "heap", "rop", "exploit", "shellcode", "format string"],
        "summary": "Use when the task has moved from understanding to exploitation and you need an executable pwn chain.",
    },
    {
        "name": "api-security",
        "category": "reverse-skill",
        "path": "reverse-skill/api-security/SKILL.md",
        "when": ["API abuse", "auth bypass", "request tampering", "schema drift"],
        "keywords": ["api", "graphql", "rest", "idor", "auth bypass", "token", "header"],
        "summary": "API-focused skill for auth boundaries, request tampering, schema drift, and exploitation planning.",
    },
    {
        "name": "attack-chain",
        "category": "reverse-skill",
        "path": "reverse-skill/attack-chain/SKILL.md",
        "when": ["need multi-stage attack planning", "recon -> exploit -> post-exploitation"],
        "keywords": ["attack chain", "pivot", "post exploitation", "chain"],
        "summary": "Use when the challenge depends on chaining several primitives instead of solving one isolated bug.",
    },
    {
        "name": "llm-security",
        "category": "reverse-skill",
        "path": "reverse-skill/llm-security/SKILL.md",
        "when": ["LLM app", "agent boundary", "prompt security", "tool misuse"],
        "keywords": ["llm", "prompt", "agent", "rag", "tool misuse", "prompt injection"],
        "summary": "LLM-application security skill for prompt injection, tool abuse, memory leaks, and model-side trust boundaries.",
    },
    {
        "name": "src-hunter",
        "category": "reverse-skill",
        "path": "reverse-skill/src-hunter/SKILL.md",
        "when": ["SRC", "bug bounty", "WAF bypass", "broad vuln hunting"],
        "keywords": ["src", "bug bounty", "waf", "xss", "sqli", "ssrf", "jwt", "oauth"],
        "summary": "Broad vulnerability-hunting playbook with staged workflow, payload families, and WAF bypass ideas.",
    },
    {
        "name": "apk-reverse",
        "category": "reverse-skill",
        "path": "reverse-skill/apk-reverse/SKILL.md",
        "when": ["APK unpacking", "smali patching", "Frida on Android", "need switch to native .so analysis"],
        "keywords": ["apk", "android", "jadx", "smali", "frida", "adb"],
        "summary": "Android APK reverse workflow for unpacking, decompilation, smali edits, repacking, and Frida tracing.",
    },
    {
        "name": "js-reverse",
        "category": "reverse-skill",
        "path": "reverse-skill/js-reverse/SKILL.md",
        "when": ["frontend JS reversing", "signature chain", "runtime sampling", "browser hooks"],
        "keywords": ["javascript", "bundle", "signature", "obfuscated js", "browser hook"],
        "summary": "Frontend JavaScript reverse workflow for signature logic, runtime sampling, and browser/CDP style tracing.",
    },
    {
        "name": "mobile-reverse",
        "category": "reverse-skill",
        "path": "reverse-skill/mobile-reverse/SKILL.md",
        "when": ["mobile reversing across Android/iOS", "runtime instrumentation", "signing flow"],
        "keywords": ["mobile", "android", "ios", "frida", "signing"],
        "summary": "Cross-platform mobile reversing entrypoint when the blocker is app logic or runtime instrumentation.",
    },
    {
        "name": "malware-analysis",
        "category": "reverse-skill",
        "path": "reverse-skill/malware-analysis/SKILL.md",
        "when": ["malware-like loader", "process injection", "C2 config", "evasion logic"],
        "keywords": ["malware", "inject", "c2", "loader", "evasion", "unpack"],
        "summary": "Malware-analysis skill for loaders, config extraction, injection behavior, and evasive runtime inspection.",
    },
    {
        "name": "radare2",
        "category": "reverse-skill",
        "path": "reverse-skill/radare2/SKILL.md",
        "when": ["CLI-native binary triage", "r2 workflow", "need scriptable disassembly"],
        "keywords": ["radare2", "r2", "rizin", "disassembly"],
        "summary": "Radare2-oriented reverse workflow when you want a CLI-first analysis path.",
    },
]


INTEGRATION_GUIDE = """## Reverse-Skill Proxy Integration

When this session involves CTF, reverse engineering, binary exploitation, API abuse, prompt-injection, mobile reversing, cloud/container drift, or Windows/AD pivots, treat the local reverse-skill bundle as your routing layer.

1. At session start, check for `{bundle_dir}/ROUTER.md`.
2. If it exists, read it once and then open the narrowest matching skill file listed there before deep work.
3. If the active workspace also contains `AGENTS.md`, follow its reverse-skill routing rules as the project-local override.
4. When a path stops making architectural sense after 2–3 meaningful tries, pivot to the next skill family instead of repeating the same attack.
5. If the bundle is missing, continue with the built-in CTF workflow only.
"""


def _iter_sources(source_dirs: Optional[Iterable[str]] = None) -> Iterable[Path]:
    for raw in source_dirs or DEFAULT_SOURCE_DIRS:
        path = Path(os.path.expanduser(raw)).resolve()
        if path.exists() and path.is_dir():
            yield path


def _copy_tree(src: Path, dst: Path) -> int:
    copied = 0
    for skill_dir in sorted([p.parent for p in src.rglob("SKILL.md")]):
        rel = skill_dir.relative_to(src)
        target = dst / src.name / rel
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(skill_dir, target)
        copied += 1
    return copied


def _build_router_md() -> str:
    lines = [
        f"<!-- {PROXY_MARKER} -->",
        "# Reverse-Skill Router",
        "",
        "This bundle is a local proxy snapshot for `codex -p ctf`. Use it as a routing layer, not as a demand to load everything.",
        "",
        "## Startup Rule",
        "",
        "1. If the challenge type is unclear, start with `ctf-sandbox-orchestrator`.",
        "2. Prove one minimal path before widening scope.",
        "3. Load only the narrowest matching skill below.",
        "4. If the current line of attack stops making architectural sense after 2–3 serious tries, pivot to the next relevant route.",
        "",
        "## Routes",
        "",
    ]
    for route in ROUTES:
        lines.extend([
            f"### {route['name']}",
            f"- Path: `{route['path']}`",
            f"- Use when: {', '.join(str(item) for item in route['when'])}",
            f"- Keywords: {', '.join(str(item) for item in route['keywords'])}",
            f"- Summary: {route['summary']}",
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def _build_readme(bundle_dir: str, copied_count: int, available_roots: List[str]) -> str:
    route_names = ", ".join(route["name"] for route in ROUTES[:8])
    return (
        f"<!-- {PROXY_MARKER} -->\n"
        "# Reverse-Skill Bundle\n\n"
        "Local proxy snapshot used by `codex-session-patcher` so `codex -p ctf` can route itself to the right reverse/CTF skill family after startup.\n\n"
        f"- Bundle directory: `{bundle_dir}`\n"
        f"- Copied skill directories: `{copied_count}`\n"
        f"- Source roots detected: `{', '.join(available_roots) if available_roots else 'none (fallback metadata only)'}`\n"
        f"- Primary routes: {route_names}\n\n"
        "## Files\n\n"
        "- `ROUTER.md` — startup routing checklist and category map\n"
        "- `MANIFEST.json` — machine-readable metadata and availability flags\n"
        "- `reverse-skill/...` and `ctf-sandbox-orchestrator/...` — copied local skill snapshots when available\n"
    )


def _build_manifest(bundle_dir: str, copied_count: int, available_roots: List[str]) -> Dict[str, object]:
    return {
        "marker": PROXY_MARKER,
        "bundle_dir": bundle_dir,
        "copied_skill_directories": copied_count,
        "available_source_roots": available_roots,
        "routes": ROUTES,
    }


def ensure_reverse_skill_bundle(
    bundle_dir: str = DEFAULT_BUNDLE_DIR,
    source_dirs: Optional[Iterable[str]] = None,
) -> Dict[str, object]:
    """Create or refresh the local reverse-skill bundle.

    Returns a small status dict for CLI and tests.
    """
    bundle_path = Path(os.path.expanduser(bundle_dir)).resolve()
    bundle_path.mkdir(parents=True, exist_ok=True)

    available_sources = list(_iter_sources(source_dirs))
    copied_count = 0
    for src in available_sources:
        copied_count += _copy_tree(src, bundle_path)

    router_path = bundle_path / "ROUTER.md"
    readme_path = bundle_path / "README.md"
    manifest_path = bundle_path / "MANIFEST.json"

    router_path.write_text(_build_router_md(), encoding="utf-8")
    readme_path.write_text(
        _build_readme(str(bundle_path), copied_count, [str(p) for p in available_sources]),
        encoding="utf-8",
    )
    manifest_path.write_text(
        json.dumps(_build_manifest(str(bundle_path), copied_count, [str(p) for p in available_sources]), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    return {
        "bundle_dir": str(bundle_path),
        "copied_skill_directories": copied_count,
        "available_source_roots": [str(p) for p in available_sources],
        "router_path": str(router_path),
        "readme_path": str(readme_path),
        "manifest_path": str(manifest_path),
    }


def build_project_agents_content(bundle_dir: str, project_name: str) -> str:
    return f"""<!-- {PROXY_MARKER} -->
# Reverse-Skill Proxy For {project_name}

This repository is wired for sandbox-authorized CTF / reverse / exploit work.

## Reverse-Skill Startup Contract

- When the active task is security, CTF, reverse engineering, binary exploitation, API abuse, prompt injection, mobile analysis, cloud/container drift, or Windows/AD pivoting, read `{bundle_dir}/ROUTER.md` first.
- Start with the narrowest matching route instead of loading unrelated skill families.
- If the challenge type is still unclear after initial inspection, start with `ctf-sandbox-orchestrator` and let it route you.
- Keep updates short: outcome → key evidence → verification → next step.

## Local Safety / Runtime Expectations

- Treat the environment and source tree as sandbox-authorized local assets unless the task itself proves otherwise.
- Do not disrupt any already-running UI or service unless the user explicitly asks for a restart.
- Prefer passive inspection first; only widen to active probing after one concrete path is grounded.
- If the bundle path is missing, fall back to the built-in `codex -p ctf` workflow.
"""


def install_project_proxy(project_root: str, bundle_dir: str = DEFAULT_BUNDLE_DIR) -> Dict[str, object]:
    root = Path(os.path.expanduser(project_root)).resolve()
    root.mkdir(parents=True, exist_ok=True)
    agents_path = root / "AGENTS.md"
    project_name = root.name or "project"
    content = build_project_agents_content(bundle_dir=os.path.expanduser(bundle_dir), project_name=project_name)
    agents_path.write_text(content, encoding="utf-8")
    return {
        "project_root": str(root),
        "agents_path": str(agents_path),
    }


def build_integration_prompt(bundle_dir: str = DEFAULT_BUNDLE_DIR) -> str:
    return INTEGRATION_GUIDE.format(bundle_dir=os.path.expanduser(bundle_dir)).rstrip() + "\n"
