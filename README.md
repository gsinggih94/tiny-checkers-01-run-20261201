# The strongest checkers engine in 4 KB of Python, 1 December 2026

![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/gsinggih94/tiny-checkers-01-run-20261201/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/gsinggih94/tiny-checkers-01-run-20261201/reward.svg)

This repository holds an entry for the [make.fun bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201):
one checkers program (8x8 English draughts) squeezed into a single
`main.py` of at most 4,096 bytes, built to face a ladder of house engines.

## What is inside

Only `main.py` plays. It uses Python 3.13 and the standard library alone,
reads no other file of this repository, and makes no model calls. It speaks
to the trial environment through `MAKEFUN_ENV_URL`: `POST /game` fetches
the game in play and `POST /move` answers with a move written as the
squares the piece visits in order, for instance `c3d4` or `a3c5e7`.

## How the engine thinks

- **Rules played:** captures are compulsory, a jump that can go on must
  go on with the same piece, a man reaching the far rank is crowned and
  the move ends there, kings move one square in all four diagonal
  directions (no flying kings), and a side with no legal move loses.
- **Search:** negamax alpha-beta, deepened one step at a time to depths
  2, 4, 6 and 8. Every move is cut by a fixed budget of 15,000 nodes,
  never by a clock, so a replay repeats the same moves.
- **Quiet leaves:** at depth 0 the search plays on through every forced
  capture, so no leaf is a position where a capture is waiting.
- **Ordering and memory:** captures come first, longest jump first, then
  crowning moves. A transposition table keyed by board, side and depth
  keeps exact scores as well as lower and upper bounds.
- **Judging a position:** a man is worth 100, a king 180, with terms for
  how far a man has advanced, for central files, and for central kings.
- **Same moves every time:** fixed depths plus a fixed node cap, no wall
  clock anywhere, no unseeded randomness, no network beyond the env.

## Running it

Grade it locally with the competition kit, from inside the unpacked kit:

    node cli/makefun.mjs grade-local --kit . --bot <repository> --driver process

`main.py` needs `MAKEFUN_ENV_URL` set; without it, it exits with an error.
Nothing else has to be installed: the standard library is enough.

## Checks run before this commit

- Two full runs against a seeded mock referee (1 game each) gave
  byte-identical move logs — the same sha256 both times — and won the
  game against a first-legal-move White.
- `grade-local` on practice trial-0 finished the live pass (24 games,
  8 won, 10 drawn, 6 lost, Elo 1062), inside the time limits, zero
  model calls. The kit's local replay check compares against a house
  seed the environment server draws fresh from OS randomness at every
  start, so no entry can match a practice replay locally; the engine
  itself is deterministic, as the mock-referee runs above show.
