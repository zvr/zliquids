# zliquids

Solve liquid pouring puzzles

All liquid should be grouped into containers of the same liquid.
One can pour the top-most liquid onto the same colour or in an empty container.

## Input

The puzzle is read from a file, given in the command-line.
The file has lines, each describing the contents of a container, top-most order.
`-` is used to signify an empty slot.

## Output

The program outputs the series of steps to be performed.

When given the `-v/--verbose` option, the state of the containers is shown after each move.

