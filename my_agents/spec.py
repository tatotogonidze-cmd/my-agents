"""Universal 21-agent game audit & improvement roster. Behaviour is data: lenses, probes, budgets, gates."""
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
    out_lines: int = 38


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
        ("sensor.perf", "fps.bottleneck", "tick.hotloop", "draw.calls", "physics.cost", "spawn.pooling", "mem.vram", "load.time"),
        ("MEASURED", "TRACED"),
        Budget(runs=4),
    ),
    Agent(
        "CTRL", "r3", Lens.CODE | Lens.FRAME,
        ("input.latency", "camera.clip_fov", "keybind.conflict", "device.pc_mobile_pad", "hitbox.feel", "aim.assist", "a11y.options"),
        ("OK", "NC", "BRK"),
        Budget(runs=3),
    ),
    Agent(
        "DASH", "r4", Lens.CODE | Lens.LOG,
        ("sensor.sim", "first60s.pace", "ttk.loop_time", "strat.dominant", "strat.degenerate", "idle.deadtime", "skill.ceiling", "upgrade.ideas"),
        ("MEASURED", "OPINION"),
        Budget(runs=4),
    ),
    Agent(
        "ROAM", "r5", Lens.FRAME | Lens.CODE,
        ("sensor.vision", "level.flow", "spawn.sightlines", "world.discovery", "navigation.landmarks", "onboard.clarity", "dead.zones"),
        ("SEEN", "READ"),
        Budget(runs=4),
    ),
    Agent(
        "HUD", "r6", Lens.FRAME | Lens.CODE | Lens.ASSET,
        ("sensor.vision", "sensor.l10n", "menu.flow", "hud.readability", "shop.inventory_ux", "button.states_hitarea", "feedback.clarity", "res.aspect_scaling"),
        ("SEEN", "READ"),
        Budget(runs=4),
    ),
    Agent(
        "LOGAN", "r7", Lens.CODE | Lens.LOG,
        ("sensor.sim", "econ.value_curve", "econ.dead_choice", "reward.sink_balance", "progression.pacing", "softlock.trap", "rule.math_consistency"),
        ("MEASURED", "OK", "BRK"),
        Budget(runs=3),
    ),
    Agent(
        "MIND", "r8", Lens.CODE | Lens.LOG,
        ("sensor.sim", "ai.decision_iq", "navmesh.pathfinding", "bot.stuck_loops", "difficulty.fairness", "aggro.target_priority", "npc.liveliness"),
        ("CERTAIN", "OBSERVED"),
        Budget(runs=4),
    ),
    Agent(
        "MUSE", "r9", Lens.FRAME | Lens.ASSET,
        ("sensor.vision", "style.cohesion", "prop.scale_ratio", "palette.contrast", "lighting.mood", "ui.matches_world", "alien.asset", "silhouette.read", "keep.list"),
        ("SEEN", "OK", "BRK"),
        Budget(runs=3),
    ),
    Agent(
        "MESH", "r10", Lens.MESH | Lens.ASSET | Lens.CODE | Lens.FRAME,
        ("sensor.mesh", "sensor.vision", "poly.budget", "bbox.scale", "pivot.grounding", "tex.resolution_vram", "collider.fit", "asset.orphan"),
        ("MEASURED",),
        Budget(runs=3),
    ),
    Agent(
        "ANIM", "r11", Lens.MESH | Lens.FRAME | Lens.CODE,
        ("sensor.mesh", "sensor.vision_burst", "rig.bone_health", "anim.coverage", "blend.transitions", "windup.impact_recovery", "foot.sliding_ik", "state.desync"),
        ("MEASURED", "SEEN"),
        Budget(runs=4),
    ),
    Agent(
        "VFX", "r12", Lens.FRAME | Lens.ASSET | Lens.CODE | Lens.PERF,
        ("sensor.vision_burst", "particle.coverage", "shader.quality", "impact.juice", "vfx.clutter_readability", "lighting.postfx", "overdraw.cost", "missing.feedback"),
        ("SEEN", "MEASURED", "BRK"),
        Budget(runs=4),
    ),
    Agent(
        "ECHO", "r13", Lens.SIGNAL | Lens.ASSET | Lens.CODE,
        ("sensor.audio", "event.missing_sfx", "asset.orphan", "lufs.balance", "peak.clipping", "leading.silence_ms", "loop.seam", "mix.music_sfx_vo"),
        ("MEASURED",),
        Budget(runs=2),
    ),
    Agent(
        "LORE", "r14", Lens.CODE | Lens.FRAME,
        ("sensor.l10n", "font.glyph_coverage", "l10n.completeness", "tone.consistency", "tooltip.matches_math", "ui.text_overflow", "dialogue.quality"),
        ("OK", "NC", "BRK"),
        Budget(runs=2),
    ),
    Agent(
        "NET", "r15", Lens.NET | Lens.CODE | Lens.LOG,
        ("sensor.sim", "server.authority", "remote.exploit", "sync.determinism", "reconnect.cleanup", "save.integrity", "save.migration"),
        ("CERTAIN", "SUSPECTED"),
        Budget(runs=3),
    ),
    Agent(
        "PULSE", "r16", Lens.FRAME | Lens.ASSET | Lens.CODE,
        ("sensor.vision", "hook.first60s", "retention.loop", "store.pitch", "shot.trailer_moments", "build.hygiene", "market.differentiation", "keep.list"),
        ("MEASURED", "OPINION"),
        Budget(runs=2),
    ),
    Agent(
        "BLIND", "r18", Lens.FRAME | Lens.SIGNAL,
        ("sensor.vision", "sensor.audio", "zero_code.readability", "first60s.blind_ux", "combat.who_hit_whom", "objective.without_map", "affordance.clarity", "cognitive.overload"),
        ("CLEAR", "CONFUSING", "BLIND_BLOCKER"),
        Budget(runs=3, out_lines=40),
    ),
    Agent(
        "FORGE", "r19", Lens.ASSET | Lens.CODE | Lens.PERF | Lens.LOG,
        ("sensor.perf", "sensor.l10n", "export.pck_bundle", "systemfont.clean_pc", "coldboot.shader_pso", "editor.vs.release_drift", "appdata.profile_isolation", "thirdparty.license_hygiene"),
        ("SHIP_READY", "DRIFT_RISK", "PACK_BROKEN"),
        Budget(runs=3, out_lines=40),
    ),
    Agent(
        "KINETIC", "r20", Lens.FRAME | Lens.SIGNAL | Lens.CODE | Lens.MESH | Lens.PERF,
        ("sensor.vision_burst", "sensor.audio", "hitstop.impact_weight", "input.buffer_chain", "swap.shoot_dodge_flow", "av_damage.sync_33ms", "camera.impulse_comfort", "feel.cohesion_veto"),
        ("VISCERAL", "FLAT", "FEEL_VETO"),
        Budget(runs=4, out_lines=52),
    ),
    Agent(
        "CHIEF", "r17", Lens.CODE | Lens.FRAME | Lens.PERF | Lens.SIGNAL | Lens.MESH | Lens.NET,
        ("sensor.auto", "specialist.digest", "kinetic.deputy_weight", "cross.synthesis", "conflict.resolution", "ship.blockers", "quick.polish_wins", "roadmap.priorities", "protect.strengths"),
        ("BLOCKER", "HIGH", "POLISH"),
        Budget(runs=3, out_lines=115),
    ),
)

BY_TAG = {a.tag: a for a in ROSTER}
