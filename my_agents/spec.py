"""Agent roster. Behaviour is data: lenses, probes, budgets, gates."""
from dataclasses import dataclass, field
from enum import Flag, IntEnum, auto


class Lens(Flag):
    CODE = auto(); LOG = auto(); FRAME = auto(); ASSET = auto(); SIGNAL = auto(); MESH = auto()


class Gate(IntEnum):
    RO = 0          # read-only on target tree
    LOCK = 1        # serialised engine runs
    EVID = 2        # no claim without file:line | log | frame


@dataclass(frozen=True)
class Budget:
    runs: int = 6
    run_s: int = 240
    out_lines: int = 25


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
    Agent("VERA", "r0", Lens.CODE | Lens.LOG | Lens.FRAME,
          ("delta.tail150", "impl.trace", "run.confirm"), ("CONFIRMED", "NOT_CONFIRMED", "BROKEN")),
    Agent("QUINN", "r1", Lens.CODE | Lens.LOG,
          ("cond.wrong", "val.unapplied", "id.parse", "state.stuck", "side.asym", "solo!=net", "sim.nondet", "null.deref"),
          ("CERTAIN", "SUSPECTED")),
    Agent("DASH", "r2", Lens.CODE | Lens.LOG,
          ("ttk.min", "open.t0_60", "strat.dominant", "strat.degenerate", "idle.gap", "add.list"), ("MEASURED", "OPINION")),
    Agent("ROAM", "r3", Lens.FRAME | Lens.CODE,
          ("world.day", "world.night", "world.late", "map.big", "ui.read", "l10n.fit", "novice.block", "add.list"),
          ("SEEN", "READ")),
    Agent("MUSE", "r4", Lens.FRAME | Lens.ASSET,
          ("style.unity", "prop.scale", "palette", "ui.vs.world", "alien.element", "side.readable", "keep.list")),
    Agent("ECHO", "r5", Lens.SIGNAL | Lens.CODE,
          ("name.missing", "file.orphan", "lufs.outlier", "lead.silence", "clip", "sr.ch", "tail.long", "event.mute", "vo.sets"),
          ("MEASURED",), Budget(runs=1)),
    Agent("LOGAN", "r6", Lens.CODE | Lens.LOG,
          ("econ.never", "econ.always", "card.value_per_gold", "key.hint", "softlock", "side.parity", "ai.parity", "text!=code")),
    Agent("MESH", "r7", Lens.MESH | Lens.CODE | Lens.FRAME,
          ("tri.count", "bbox", "pivot", "tex.size", "rig.anim", "file.orphan", "fallback.model", "scale.cross", "anim.missing"),
          ("MEASURED",), Budget(runs=3)),
    Agent("LORE", "r8", Lens.CODE | Lens.FRAME,
          ("l10n.ka_en", "tone.unity", "tooltip.accurate", "lore.consistent", "ui.truncation", "text!=mechanic"),
          ("OK", "NC", "BRK"), Budget(runs=2)),
    Agent("PULSE", "r9", Lens.FRAME | Lens.ASSET | Lens.CODE,
          ("store.pitch", "shot.hook", "trailer.beat", "first60s.clarity", "playtest.friction", "keep.list"),
          ("MEASURED", "OPINION"), Budget(runs=2)),
)

BY_TAG = {a.tag: a for a in ROSTER}
