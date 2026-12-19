"""Check an original series manifest and generate director handoff notes."""
import argparse
import json
from pathlib import Path


def plan(data, days=None):
    cast, sets = data["characters"], data["locations"]
    seen, schedule, pending, used, notes = set(), set(), {}, set(), []
    for ep in data["episodes"]:
        key, day = ep["id"], ep["day"]
        if not key or key in seen or type(day) is not int or day < 1 or day < max(schedule, default=0):
            raise ValueError(f"Invalid order or duplicate episode {key}")
        if set(ep.get("requires", [])) - seen:
            raise ValueError(f"{key} requires an unreleased episode")
        if ep["place"] not in sets or set(ep["cast"]) - cast.keys():
            raise ValueError(f"{key} has unknown cast or set")
        if not all(ep[k].strip() for k in ("hook", "action", "payoff")):
            raise ValueError(f"{key} has an empty beat")
        for clue in ep.get("resolve", []):
            if clue not in pending:
                raise ValueError(f"{key} resolves missing clue {clue}")
            del pending[clue]
        for clue in ep.get("plant", []):
            if clue in used:
                raise ValueError(f"{key} repeats clue {clue}")
            pending[clue] = key
            used.add(clue)
        seen.add(key)
        schedule.add(day)
        notes.extend([f"## Day {day} / {key}" + (" (locked)" if ep.get("locked") else ""),
                      sets[ep["place"]], *(cast[c] for c in ep["cast"]),
                      ep["hook"], ep["action"], ep["payoff"]])
        if ep.get("tag") and not ep.get("locked"):
            notes.append("Post-credit · 2s · " + ep["tag"])
    if days and schedule != set(range(1, days + 1)):
        raise ValueError("Incomplete or out-of-range release days")
    return "\n\n".join(notes), pending


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--days", type=int)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    notes, pending = plan(json.loads(args.manifest.read_text(encoding="utf-8-sig")), args.days)
    if args.out:
        if args.out.resolve() == args.manifest.resolve():
            parser.error("Choose a separate output file")
        args.out.write_text(notes, encoding="utf-8")
    else:
        print(notes)
    print("Open clues", pending)
