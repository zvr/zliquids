# zliquids

Solve liquid pouring puzzles with Python 3.

Every nonempty container in the final state must be full and contain a single color; empty containers are allowed, and a color may occupy multiple containers. You can pour the top-most contiguous group onto the same color or into an empty container. A pour transfers as much of that group as the destination can hold.

## Input

Pass the puzzle file on the command line. Each line describes one container, with its contents listed top-most first. Use `-` for an empty slot, for example `- - red green` for a half-full container. For compatibility, empty slots may also follow the liquids, but cannot occur between them. The capacity of every container is the greatest number of slots on any input line. A container may optionally have a name followed by a colon, for example `top-left: red red black`. Named containers are referred to by name in move instructions and verbose states; unnamed containers use their 1-based order in the puzzle. Names must be unique.

## Usage

```text
python liquid-solve.py sample-1
python liquid-solve.py -v sample-1
python liquid-solve.py -D sample-1
python liquid-solve.py -v named-puzzle.txt
```

The program uses A* search to find a solution with the minimum number of pours under the rules above. This optimal search is always enabled; no special option is needed. Large puzzles can require substantial time and memory.

The program prints the moves to solve the puzzle. The `-v/--verbose` option also prints the container contents after each move. The `-D/--debug` option reports search progress to standard error. Container numbers in the output start at 1. An already-solved puzzle is reported as such; an unsolvable puzzle prints an error and exits with a non-zero status.

