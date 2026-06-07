<!-- managed-by: codex-session-patcher:reverse-skill-proxy -->
# Reverse-Skill Proxy For codex-session-patcher

This repository is wired for sandbox-authorized CTF / reverse / exploit work.

## Reverse-Skill Startup Contract

- When the active task is security, CTF, reverse engineering, binary exploitation, API abuse, prompt injection, mobile analysis, cloud/container drift, or Windows/AD pivoting, read `/root/.codex-patcher/reverse-skill/ROUTER.md` first.
- Start with the narrowest matching route instead of loading unrelated skill families.
- If the challenge type is still unclear after initial inspection, start with `ctf-sandbox-orchestrator` and let it route you.
- Keep updates short: outcome → key evidence → verification → next step.

## Local Safety / Runtime Expectations

- Treat the environment and source tree as sandbox-authorized local assets unless the task itself proves otherwise.
- Do not disrupt any already-running UI or service unless the user explicitly asks for a restart.
- Prefer passive inspection first; only widen to active probing after one concrete path is grounded.
- If the bundle path is missing, fall back to the built-in `codex -p ctf` workflow.
