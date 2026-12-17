"""python -m my_agents.sealer SRC_DIR  ->  payload.b85 (key from MY_AGENTS_KEY). SRC_DIR is never committed."""
import os, pathlib, sys
from .vault import seal

def main():
    src = pathlib.Path(sys.argv[1]); secret = os.environ["MY_AGENTS_KEY"]
    box = {"b": (src / "b.txt").read_text(), "h": (src / "h.txt").read_text()}
    for i in range(10):
        box["r%d" % i] = (src / ("r%d.txt" % i)).read_text()
    pathlib.Path(__file__).with_name("payload.b85").write_text(seal(box, secret) + "\n")

if __name__ == "__main__":
    main()
