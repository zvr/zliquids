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
Labels = tuple[str | None, ...]
StateKey = tuple[tuple[tuple[int, tuple[str, ...]], ...], tuple[tuple[str, ...], ...]]


def read_puzzle(path: Path) -> tuple[State, int, Labels]:
    containers = []
    labels = []
    seen_labels = set()
    capacity = 0

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ValueError(f"cannot read {path}: {error}") from error

    for line_number, line in enumerate(lines, start=1):
        label, separator, contents = line.partition(":")
        if separator:
            label = label.strip()
            if not label:
                raise ValueError(f"line {line_number}: container name cannot be empty")
            if label in seen_labels:
                raise ValueError(
                    f"line {line_number}: duplicate container name {label!r}"
                )
            seen_labels.add(label)
            tokens = contents.split()
        else:
            label = None
            tokens = line.split()
            if not tokens:
                continue

        capacity = max(capacity, len(tokens))
        first_liquid = next(
            (index for index, token in enumerate(tokens) if token != "-"), len(tokens)
        )
        last_liquid = next(
            (index for index in range(len(tokens) - 1, -1, -1) if tokens[index] != "-"),
            -1,
        )
        liquids = tokens[first_liquid : last_liquid + 1]
        if "-" in liquids:
            raise ValueError(
                f"line {line_number}: empty slots cannot be between liquids"
            )
        containers.append(tuple(liquids))
        labels.append(label)

    if not containers:
        raise ValueError("the puzzle contains no containers")

    return tuple(containers), capacity, tuple(labels)


def is_solved(state: State, capacity: int) -> bool:
    return all(
        not container or (len(container) == capacity and len(set(container)) == 1)
        for container in state
    )


def state_key(state: State, labels: Labels) -> StateKey:
    named = tuple(
        (index, container)
        for index, (container, label) in enumerate(zip(state, labels))
        if label is not None
    )
    unnamed = tuple(
        sorted(container for container, label in zip(state, labels) if label is None)
    )
    return named, unnamed


def top_run_length(container: tuple[str, ...]) -> int:
    color = container[0]
    for index, liquid in enumerate(container[1:], start=1):
        if liquid != color:
            return index
    return len(container)


def transitions(state: State, capacity: int, labels: Labels):
    seen_sources = set()
    for source_index, source in enumerate(state):
        if not source:
            continue
        if labels[source_index] is None:
            if source in seen_sources:
                continue
            seen_sources.add(source)
        color = source[0]
        run_length = top_run_length(source)

        seen_destinations = set()
        for destination_index, destination in enumerate(state):
            if source_index == destination_index:
                continue
            if labels[destination_index] is None:
                if destination in seen_destinations:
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
        sum(
            1
            for index in range(1, len(container))
            if container[index] != container[index - 1]
        )
        for container in state
    )


def solve(
    initial_state: State,
    capacity: int,
    debug: bool = False,
    labels: Labels | None = None,
):
    started_at = time.perf_counter()
    if labels is None:
        labels = (None,) * len(initial_state)
    if is_solved(initial_state, capacity):
        return []

    initial_key = state_key(initial_state, labels)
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
        key = state_key(state, labels)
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

        for next_state, source, destination, color, amount in transitions(
            state, capacity, labels
        ):
            next_key = state_key(next_state, labels)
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


def format_container(index: int, labels: Labels) -> str:
    return labels[index] if labels[index] is not None else str(index + 1)


def format_state(state: State, labels: Labels) -> str:
    return " | ".join(
        f"{format_container(index, labels)}: {' '.join(container) if container else '-'}"
        for index, container in enumerate(state)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Solve a liquid-pouring puzzle.")
    parser.add_argument(
        "puzzle", type=Path, help="file containing one container per line"
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="show the container state after each move",
    )
    parser.add_argument(
        "-D", "--debug", action="store_true", help="show search progress on stderr"
    )
    args = parser.parse_args()

    try:
        initial_state, capacity, labels = read_puzzle(args.puzzle)
    except ValueError as error:
        parser.error(str(error))

    moves = solve(initial_state, capacity, debug=args.debug, labels=labels)
    if moves is None:
        print("No solution found.", file=sys.stderr)
        return 1
    if not moves:
        print("Puzzle is already solved.")
        return 0

    state = initial_state
    for number, (source, destination, color, amount) in enumerate(moves, start=1):
        print(
            f"{number}. Pour {amount} {color} from {format_container(source, labels)} "
            f"to {format_container(destination, labels)}"
        )
        next_state = list(state)
        next_state[source] = next_state[source][amount:]
        next_state[destination] = (color,) * amount + next_state[destination]
        state = tuple(next_state)
        if args.verbose:
            print(f"   {format_state(state, labels)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
