# Fly-in

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/flyin.md)

ftorture runs your program as `python3 <main script> <map>`: the script is the `.py`
that `make -n run` starts (else `fly_in.py`, `main.py`...). Stdin is closed and there is
no `$DISPLAY` (SDL uses its dummy driver): a window that cannot open, or a window loop
that never ends, is fine **once the turns are printed** — the program is stopped as soon
as every drone is delivered.

**The output.** Only the lines made of `D<ID>-<zone>` tokens count (colours removed);
a drone on its way to a restricted zone is `D<ID>-<from>-<to>` (the connection's name).
Other lines (titles, `Turn 1:`...) are ignored, so a turn line must contain the tokens
only, as the subject asks.

**The judge** replays every turn with the subject's rules:

- a drone moves to an adjacent zone, never a blocked one; a restricted zone takes 2 turns:
  the connection first, then the zone on the very next turn (no waiting on a connection);
- after each turn a zone holds at most `max_drones` (1 by default; no limit on the start
  and the end hubs, even if their line has a `max_drones`), a connection carries at most
  `max_link_capacity` drones; a place freed this turn is usable this turn;
- each drone moves at most once per turn, a delivered drone is never listed again, and
  every drone is delivered.

**Suites**

- **maps of the subject** (shipped in ftorture, `data/flyin/`): valid, and at most
  1.25 × the optimum on each of the 9 easy, medium and hard maps (required). The exact
  optimum on all 9 (bonus) and the challenger map are ▲.
- **movement rules**: maps written by the tester — one drone, the subject's restricted
  queue, a blocked shortcut, zone and link capacities, `max_drones` on start / end (not an
  error), tags in any order and comments, restricted vs priority, 100 drones.
- **parsing errors**: no argument, a missing file, then 15 broken maps (nb_drones missing,
  0 or not a number, two start hubs, no end hub, duplicate zone, coordinates, dash in a
  name, unknown zone, duplicate connection `a-b` / `b-a`, invalid type, capacities ≤ 0,
  broken metadata, unknown line): a clear message, no traceback, no simulation. The message
  should name the line (▲). Two unsolvable maps (disconnected, only through a blocked zone)
  must be reported, never a traceback nor an endless run.

**Checks**: Makefile, README.md (+ algorithm, visual, example, AI), .gitignore, Makefile
rules and the lint flags, flake8, mypy with the lint flags (`--strict` as information),
docstrings, no graph library (networkx, graphlib...), functions outside a class (▲,
`main()` aside), `open()` in a `with`, and no function printed instead of called.
