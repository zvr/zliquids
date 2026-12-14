# zliquids

Solve liquid pouring puzzles with Python 3.

All liquid should be grouped into containers of the same liquid. You can pour the top-most contiguous group onto the same colour or into an empty container. A pour transfers as much of that group as the destination can hold.

## Input

Pass the puzzle file on the command line. Each line describes one container, with its contents listed top-most first. Use `-` for an empty slot; empty slots must follow any liquid in that line. The capacity of every container is the greatest number of slots on any input line.

## Usage

```text
python solve.py sample-1
python solve.py -v sample-1
```

The program prints the moves to solve the puzzle. The `-v/--verbose` option also prints the container contents after each move. Container numbers in the output start at 1. An already-solved puzzle is reported as such; an unsolvable puzzle prints an error and exits with a non-zero status.

