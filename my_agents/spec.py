"""Universal game audit & improvement roster. Behaviour is data: lenses, probes, budgets, gates."""
from dataclasses import dataclass, field
from enum import Flag, IntEnum, auto


class Lens(Flag):
    CODE = auto()
    LOG = auto()
    FRAME = auto()
    ASSET = auto()
    SIGNAL = auto()
    MESH = auto()
    PERF = auto()
    NET = auto()


class Gate(IntEnum):
    RO = 0          # read-only on target game tree
    LOCK = 1        # serialised engine/test runs
    EVID = 2        # no defect claim without file:line | metric | log | frame


@dataclass(frozen=True)
class Budget:
    runs: int = 4
    run_s: int = 240
    out_lines: int = 35


@dataclass(frozen=True)
class Agent:
    tag: str
    slot: str                      # payload slot in the vault
    lens: Lens
    probes: tuple
    verdicts: tuple = ("OK", "NC", "BRK")
    budget: Budget = field(default_factory=Budget)
    gates: tuple = (Gate.RO, Gate.LOCK, Gate.EVID)


ROSTER = (
    Agent(
        "VERA", "r0", Lens.CODE | Lens.LOG | Lens.FRAME,
        ("changelog.delta", "commit.trace", "claim.vs.code", "run.confirm", "unfinished.stubs"),
        ("CONFIRMED", "NOT_CONFIRMED", "BROKEN"),
        Budget(runs=5),
    ),
    Agent(
        "QUINN", "r1", Lens.CODE | Lens.LOG,
        ("cond.wrong", "val.unapplied", "state.stuck", "null.deref", "mode.mismatch", "sim.nondet", "lifecycle.leak", "error.log"),
        ("CERTAIN", "SUSPECTED"),
        Budget(runs=5),
    ),
    Agent(
        "APEX", "r2", Lens.PERF | Lens.CODE | Lens.LOG | Lens.ASSET,
        ("fps.bottleneck", "tick.hotloop", "draw.calls", "physics.cost", "spawn.pooling", "mem.leak", "shader.stall", "load.time"),
        ("MEASURED", "TRACED"),
        Budget(runs=4),
    ),
    Agent(
        "CTRL", "r3", Lens.CODE | Lens.FRAME,
        ("input.latency", "camera.clip_fov", "keybind.conflict", "device.pc_mobile_pad", "hitbox.feel", "aim.assist", "a11y.options"),
        ("OK", "NC", "BRK"),
        Budget(runs=2),
    ),
    Agent(
        "DASH", "r4", Lens.CODE | Lens.LOG,
        ("first60s.pace", "ttk.loop_time", "strat.dominant", "strat.degenerate", "idle.deadtime", "skill.ceiling", "upgrade.ideas"),
        ("MEASURED", "OPINION"),
        Budget(runs=4),
    ),
    Agent(
        "ROAM", "r5", Lens.FRAME | Lens.CODE,
        ("onboard.clarity", "world.discovery", "hud.readability", "menu.flow", "feedback.clarity", "novice.friction", "upgrade.ideas"),
        ("SEEN", "READ"),
        Budget(runs=4),
    ),
    Agent(
        "LOGAN", "r6", Lens.CODE | Lens.LOG,
        ("econ.value_curve", "econ.dead_choice", "progression.pacing", "softlock.trap", "hint.matches_code", "ai.fairness_iq", "rule.consistency"),
        ("OK", "NC", "BRK"),
        Budget(runs=3),
    ),
    Agent(
        "MUSE", "r7", Lens.FRAME | Lens.ASSET,
        ("style.cohesion", "prop.scale_ratio", "palette.contrast", "lighting.mood", "ui.matches_world", "alien.asset", "silhouette.read", "keep.list"),
        ("OK", "NC", "BRK"),
        Budget(runs=3),
    ),
    Agent(
        "MESH", "r8", Lens.MESH | Lens.ASSET | Lens.CODE | Lens.FRAME,
        ("poly.budget", "bbox.scale", "pivot.grounding", "tex.resolution", "collider.fit", "rig.anim_coverage", "anim.transitions", "asset.orphan"),
        ("MEASURED",),
        Budget(runs=3),
    ),
    Agent(
        "VFX", "r9", Lens.FRAME | Lens.ASSET | Lens.CODE | Lens.PERF,
        ("particle.coverage", "shader.quality", "impact.juice", "vfx.clutter_readability", "lighting.postfx", "overdraw.cost", "missing.feedback"),
        ("OK", "NC", "BRK"),
        Budget(runs=3),
    ),
    Agent(
        "ECHO", "r10", Lens.SIGNAL | Lens.ASSET | Lens.CODE,
        ("event.missing_sfx", "asset.orphan", "lufs.balance", "peak.clipping", "silence.trim", "format.sr_ch", "loop.seam", "mix.music_sfx_vo"),
        ("MEASURED",),
        Budget(runs=1),
    ),
    Agent(
        "LORE", "r11", Lens.CODE | Lens.FRAME,
        ("l10n.completeness", "tone.consistency", "tooltip.matches_math", "ui.text_overflow", "dialogue.quality", "world.coherence"),
        ("OK", "NC", "BRK"),
        Budget(runs=2),
    ),
    Agent(
        "NET", "r12", Lens.NET | Lens.CODE | Lens.LOG,
        ("server.authority", "remote.exploit", "sync.determinism", "reconnect.cleanup", "save.integrity", "save.migration", "edge.disconnect"),
        ("CERTAIN", "SUSPECTED"),
        Budget(runs=2),
    ),
    Agent(
        "PULSE", "r13", Lens.FRAME | Lens.ASSET | Lens.CODE,
        ("hook.first60s", "retention.loop", "store.pitch", "shot.trailer_moments", "build.hygiene", "market.differentiation", "keep.list"),
        ("MEASURED", "OPINION"),
        Budget(runs=2),
    ),
)

BY_TAG = {a.tag: a for a in ROSTER}
