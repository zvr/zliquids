#!/usr/bin/env python3
"""Solve a liquid-pouring puzzle described in a text file."""

# Copyright (C) 2026 Alexios Zavras
# SPDX-License-Identifier: GPL-3.0-or-later

import argparse
import heapq
import itertools
import sys
import time
from pathlib import Path


State = tuple[tuple[str, ...], ...]


def read_puzzle(path: Path) -> tuple[State, int]:
    containers = []
    capacity = 0

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ValueError(f"cannot read {path}: {error}") from error

    for line_number, line in enumerate(lines, start=1):
        tokens = line.split()
        if not tokens:
            continue
        capacity = max(capacity, len(tokens))
        first_empty = next((index for index, token in enumerate(tokens) if token == "-"), len(tokens))
        if any(token != "-" for token in tokens[first_empty:]):
            raise ValueError(f"line {line_number}: empty slots must follow all liquids")
        containers.append(tuple(tokens[:first_empty]))

    if not containers:
        raise ValueError("the puzzle contains no containers")

    return tuple(containers), capacity


def is_solved(state: State, capacity: int) -> bool:
    return all(
        not container or (len(container) == capacity and len(set(container)) == 1)
        for container in state
    )


def state_key(state: State) -> State:
    return tuple(sorted(state))


def top_run_length(container: tuple[str, ...]) -> int:
    color = container[0]
    for index, liquid in enumerate(container[1:], start=1):
        if liquid != color:
            return index
    return len(container)


def transitions(state: State, capacity: int):
    seen_sources = set()
    for source_index, source in enumerate(state):
        if not source or source in seen_sources:
            continue
        seen_sources.add(source)
        color = source[0]
        run_length = top_run_length(source)

        seen_destinations = set()
        for destination_index, destination in enumerate(state):
            if source_index == destination_index or destination in seen_destinations:
                continue
            seen_destinations.add(destination)
            if len(destination) == capacity:
                continue
            if destination and destination[0] != color:
                continue
            if not destination and run_length == len(source):
                continue

            amount = min(run_length, capacity - len(destination))
            next_state = list(state)
            next_state[source_index] = source[amount:]
            next_state[destination_index] = (color,) * amount + destination
            yield tuple(next_state), source_index, destination_index, color, amount


def heuristic(state: State) -> int:
    return sum(
        sum(1 for index in range(1, len(container)) if container[index] != container[index - 1])
        for container in state
    )


def solve(initial_state: State, capacity: int, debug: bool = False):
    started_at = time.perf_counter()
    if is_solved(initial_state, capacity):
        return []

    initial_key = state_key(initial_state)
    serial = itertools.count()
    states = [initial_state]
    costs = [0]
    parents = [None]
    moves = [None]
    best_node = {initial_key: 0}
    frontier = [(heuristic(initial_state), 0, next(serial), 0)]
    expanded = 0

    while frontier:
        _, cost, _, node = heapq.heappop(frontier)
        state = states[node]
        key = state_key(state)
        if best_node.get(key) != node:
            continue
        if is_solved(state, capacity):
            if debug:
                elapsed = time.perf_counter() - started_at
                print(
                    f"Search complete: solution found after {expanded} states expanded "
                    f"({len(best_node)} discovered, {elapsed:.1f}s).",
                    file=sys.stderr,
                )
            solution = []
            while parents[node] is not None:
                solution.append(moves[node])
                node = parents[node]
            return list(reversed(solution))

        expanded += 1
        if debug and expanded % 1000 == 0:
            elapsed = time.perf_counter() - started_at
            print(
                f"Search progress: {expanded} states expanded, {len(best_node)} discovered, "
                f"{len(frontier)} queued ({elapsed:.1f}s).",
                file=sys.stderr,
            )

        for next_state, source, destination, color, amount in transitions(state, capacity):
            next_key = state_key(next_state)
            next_cost = cost + 1
            previous_node = best_node.get(next_key)
            if previous_node is not None and next_cost >= costs[previous_node]:
                continue

            next_node = len(states)
            states.append(next_state)
            costs.append(next_cost)
            parents.append(node)
            moves.append((source, destination, color, amount))
            best_node[next_key] = next_node
            priority = next_cost + heuristic(next_state)
            heapq.heappush(frontier, (priority, next_cost, next(serial), next_node))

    if debug:
        elapsed = time.perf_counter() - started_at
        print(
            f"Search complete: no solution after {expanded} states expanded "
            f"({len(best_node)} discovered, {elapsed:.1f}s).",
            file=sys.stderr,
        )
    return None


def format_state(state: State) -> str:
    return " | ".join(
        f"{index + 1}: {' '.join(container) if container else '-'}"
        for index, container in enumerate(state)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Solve a liquid-pouring puzzle.")
    parser.add_argument("puzzle", type=Path, help="file containing one container per line")
    parser.add_argument("-v", "--verbose", action="store_true", help="show the container state after each move")
    parser.add_argument("-D", "--debug", action="store_true", help="show search progress on stderr")
    args = parser.parse_args()

    try:
        initial_state, capacity = read_puzzle(args.puzzle)
    except ValueError as error:
        parser.error(str(error))

    moves = solve(initial_state, capacity, debug=args.debug)
    if moves is None:
        print("No solution found.", file=sys.stderr)
        return 1
    if not moves:
        print("Puzzle is already solved.")
        return 0

    state = initial_state
    for number, (source, destination, color, amount) in enumerate(moves, start=1):
        print(f"{number}. Pour {amount} {color} from container {source + 1} to container {destination + 1}")
        next_state = list(state)
        next_state[source] = next_state[source][amount:]
        next_state[destination] = (color,) * amount + next_state[destination]
        state = tuple(next_state)
        if args.verbose:
            print(f"   {format_state(state)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
