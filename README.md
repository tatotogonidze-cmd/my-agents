# my-agents

Universal **21-agent** 360° game audit & improvement army (`VERA`, `QUINN`, `APEX`, `CTRL`, `DASH`, `ROAM`, `HUD`, `LOGAN`, `MIND`, `MUSE`, `MESH`, `ANIM`, `VFX`, `ECHO`, `LORE`, `NET`, `PULSE`, `BLIND`, `FORGE`, Deputy Feel Lead `KINETIC`, and Director `CHIEF`) with built-in **6-domain sensory probes** (eyes/burst-screenshots, ears/audio-spectrograms, 3D X-ray, FPS/VRAM profiler, Unicode font-glyph & l10n scanner, economy/netcode analyzer).

Works standalone with **any AI model or CLI** (Claude, Codex, Gemini, DeepSeek, etc.) on **any game engine** (Godot, Roblox, Unity, Unreal, Web/Custom).

## Unseal Agent Prompts (JSON)

```bash
MY_AGENTS_KEY=... python -m my_agents                        # all 21 universal game agents
MY_AGENTS_KEY=... python -m my_agents KINETIC BLIND FORGE    # selected specialists
```

## Sensory Toolkit (Read-Only on Target Game)

```bash
# Auto-run matching sensors for any specialist tag
python -m my_agents.sensors auto --project /path/to/game --tag ECHO --out ./captures

# Visual & burst-frame capture (desktop/game window, Godot movie frames, playtest video, or shader/UI scan)
python -m my_agents.capture --project /path/to/game --mode scan --out ./captures
python -m my_agents.capture --mode desktop --burst 6 --interval-ms 110 --out ./captures

# Individual sensors
python -m my_agents.sensors audio --project /path/to/game --out ./captures --spectrograms 6
python -m my_agents.sensors mesh  --project /path/to/game
python -m my_agents.sensors perf  --project /path/to/game
python -m my_agents.sensors l10n  --project /path/to/game
python -m my_agents.sensors sim   --project /path/to/game
```

`E_NOKEY` / `E_KEY` / `E_LOCKED`: unauthorized attempts trigger a multi-minute cooldown lock during which all unseal requests are rejected.

---

*Split out from our local game tools (2024–2026) so we don't have to keep copying the same QA scripts across repos. © 2024–2026*
