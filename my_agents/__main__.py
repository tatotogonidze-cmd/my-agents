"""python -m my_agents [TAG ...]  ->  JSON task list on stdout. Needs MY_AGENTS_KEY."""
import json, os, pathlib, sys
from .spec import ROSTER, BY_TAG
from .vault import unseal

BLOB = pathlib.Path(__file__).with_name("payload.b85")


def tasks(tags, secret):
    box = unseal(BLOB.read_text().strip(), secret)
    pick = [BY_TAG[t.upper()] for t in tags] if tags else list(ROSTER)
    out = []
    for a in pick:
        head = box["h"].format(tag=a.tag, runs=a.budget.runs, run_s=a.budget.run_s, out_lines=a.budget.out_lines)
        out.append({
            "tag": a.tag,
            "lens": a.lens.name or str(a.lens),
            "probes": list(a.probes),
            "verdicts": list(a.verdicts),
            "gates": [g.name for g in a.gates],
            "brief": box["b"],
            "prompt": head + "\n\n" + box[a.slot] + "\n\nprobes=" + ",".join(a.probes) + " verdicts=" + "|".join(a.verdicts),
        })
    return out


def main():
    from .vault import check_lock, trip_lock
    try:
        check_lock()
    except PermissionError as e:
        sys.exit(str(e))
    secret = os.environ.get("MY_AGENTS_KEY", "")
    if not secret:
        rem = trip_lock()
        sys.exit(f"E_NOKEY | E_LOCKED ({rem}s)")
    try:
        json.dump(tasks(sys.argv[1:], secret), sys.stdout, ensure_ascii=False, indent=1)
    except PermissionError as e:
        sys.exit(str(e))
    except KeyError as e:
        sys.exit("E_TAG %s" % e)


if __name__ == "__main__":
    main()
