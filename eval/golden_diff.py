"""Classify per-sample differences between two webguard golden dumps without printing sample text.

mcpguard dumps have another shape; their parity check is a byte-for-byte hash compare."""

import collections
import json
import sys


def load(path):
    """Map (id, sens) to the result list of one webguard golden dump file."""
    with open(path) as fh:
        rows = [json.loads(line) for line in fh]
    if rows and "results" not in rows[0]:
        sys.exit(f"{path}: not a webguard golden dump")
    return {(r["id"], r["sens"]): r["results"] for r in rows}


def key(m):
    """Match identity without its text: pattern id, offset, from_decoded."""
    return (m[0], m[4], m[5])


def main(base_path, new_path):
    """Print counts of verdict flips, score shifts and match-set changes by pattern id."""
    base, new = load(base_path), load(new_path)
    assert base.keys() == new.keys(), "sample sets differ"
    flips = collections.Counter()
    score_moves = 0
    lost, gained, sev = (
        collections.Counter(),
        collections.Counter(),
        collections.Counter(),
    )
    rows_diff = 0
    for k in sorted(base):
        b, n = base[k], new[k]
        if b == n:
            continue
        rows_diff += 1
        for rb, rn in zip(b, n, strict=True):
            if rb["verdict"] != rn["verdict"]:
                flips[(k[1], rb["verdict"], rn["verdict"])] += 1
            if abs(rb["score"] - rn["score"]) > 1e-9:
                score_moves += 1
            bk = collections.Counter(map(key, rb["matches"]))
            nk = collections.Counter(map(key, rn["matches"]))
            for m, c in (bk - nk).items():
                lost[m[0]] += c
            for m, c in (nk - bk).items():
                gained[m[0]] += c
            bsev = {key(m): m[2] for m in rb["matches"]}
            for m in rn["matches"]:
                if key(m) in bsev and bsev[key(m)] != m[2]:
                    sev[(m[0], bsev[key(m)], m[2])] += 1
    print(
        f"rows differing: {rows_diff}/{len(base)}; result entries with score change: {score_moves}"
    )
    print("verdict flips (sens, old, new):", dict(flips))
    print("matches lost by id:", dict(lost.most_common()))
    print("matches gained by id:", dict(gained.most_common()))
    print("severity changes:", dict(sev))


if __name__ == "__main__":
    main(*sys.argv[1:3])
