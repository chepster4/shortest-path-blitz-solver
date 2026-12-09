# Shortest Path Blitz Solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/chepster4/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/chepster4/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact single-source shortest-path solver for the [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) bounty on make.fun. Single file, Python 3.13, standard library only.

## Approach

- **One Dijkstra per distinct source.** Queries are grouped by their source node, so a case with 10,000 queries from 3 sources costs 3 searches, not 10,000. Duplicate `(source, target)` pairs share one answer.
- **Early stop.** Each search ends as soon as every target asked from that source is settled — it never explores past the last answer it owes.
- **Exact integers throughout.** Edge weights go up to 10^12 and path totals can pass 2^53 (up to ~10^16), so all arithmetic stays in Python ints; no floats anywhere.
- **Cheap distance storage.** One distance array is shared across sources and only the slots a search actually touched are reset afterwards, instead of rebuilding an N-long array per source. Targets are flagged in a bytearray so the per-pop check is a single byte load.
- **Fast parsing.** The whole file is read at once and numbers are converted lazily through an iterator, so no second copy of the token list is materialised.
- **Edge cases handled:** `s == t` answers 0 without a search; unreachable targets answer -1; zero-weight edges and zero-weight cycles, self-loops, and parallel edges (the lightest wins naturally) are all handled by plain Dijkstra; `M == 0` falls out of the same code (no edges to relax).

## How it runs

The entry reads the single case file from `/input/<id>.in` and writes one integer per query line to `/output/<id>.out` (`-1` when unreachable). Standard input/output are not used. (When run under `grade-local --driver process`, the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` environment variables stand in for those mounts.)

To try it locally on a case file:

```sh
mkdir -p /input /output
cp <case>.in /input/
python3 main.py
cat /output/<case>.out
```

## Verification

- All 4 public examples byte-equal to the kit's reference outputs (`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice`), and `grade-local --driver process` scores **100/100 (4/4)**.
- Fuzzed against an independent per-query brute-force Dijkstra: 600 random graphs (small graphs with self-loops, parallel edges, zero weights and unreachable targets, plus medium graphs up to 800 nodes) — 0 mismatches.
- Timing on this machine (Python 3.12, wall incl. ~29 ms interpreter start): `p1-practice` ~126–139 ms; the three small examples ~29 ms each. Grader hardware differs, so these are indicative only.

## License

MIT — see [LICENSE](LICENSE).
