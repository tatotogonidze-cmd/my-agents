"""python -m my_agents.sealer SRC_DIR  ->  payload.b85 (key from MY_AGENTS_KEY). SRC_DIR is never committed."""
import os, pathlib, sys
from .spec import ROSTER
from .vault import seal


def main():
    src = pathlib.Path(sys.argv[1])
    secret = os.environ["MY_AGENTS_KEY"]
    box = {
        "b": (src / "b.txt").read_text(encoding="utf-8"),
        "h": (src / "h.txt").read_text(encoding="utf-8"),
    }
    for a in ROSTER:
        box[a.slot] = (src / f"{a.slot}.txt").read_text(encoding="utf-8")
    pathlib.Path(__file__).with_name("payload.b85").write_text(seal(box, secret) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
