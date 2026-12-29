#!/usr/bin/env python3
"""Cross-check WPM row orientation against W3I starts and W3M minimap markers.

This is a geometric landmark test only. It validates the map's X direction and
top-down Y row inversion; it does not prove every pathing cell or collision rule.
"""
from __future__ import annotations

import json
import math
from pathlib import Path


ORIGIN = -16384
CELL_SIZE = 32
GRID_SIZE = 1024
MARKER_SCALE = 255
MAX_MATCH_ERROR = 7.0


def minimum_assignment(costs: list[list[float]]) -> tuple[float, list[int]]:
    """Small exact bitmask-DP assignment; the source has only eleven markers."""
    n = len(costs)
    states: dict[int, tuple[float, list[int]]] = {0: (0.0, [])}
    for row in range(n):
        next_states: dict[int, tuple[float, list[int]]] = {}
        for mask, (total, assignment) in states.items():
            for col in range(n):
                if mask & (1 << col):
                    continue
                new_mask = mask | (1 << col)
                candidate = (total + costs[row][col], assignment + [col])
                previous = next_states.get(new_mask)
                if previous is None or candidate[0] < previous[0]:
                    next_states[new_mask] = candidate
        states = next_states
    return states[(1 << n) - 1]


def main() -> None:
    info = json.loads(Path("map_info.json").read_text(encoding="utf-8"))
    minimap = json.loads(Path("minimap_markers.json").read_text(encoding="utf-8"))
    players = info["player_records"]
    markers = [m for m in minimap["markers"] if m["type_raw"] == 2]
    if len(players) != len(markers):
        raise SystemExit(
            f"W3I player starts ({len(players)}) do not match type-2 MMP markers ({len(markers)})"
        )

    predicted: list[tuple[int, int]] = []
    costs: list[list[float]] = []
    direct_y_costs: list[list[float]] = []
    for player in players:
        x = player["starting_position"]["x"]
        y = player["starting_position"]["y"]
        col = math.floor((x - ORIGIN) / CELL_SIZE)
        y_cell = math.floor((y - ORIGIN) / CELL_SIZE)
        row = GRID_SIZE - 1 - y_cell
        if not (0 <= col < GRID_SIZE and 0 <= row < GRID_SIZE):
            raise SystemExit(f"Player {player['internal_number']} start outside WPM bounds")
        predicted.append((col, row))
        marker_x = col / (GRID_SIZE - 1) * MARKER_SCALE
        marker_y = row / (GRID_SIZE - 1) * MARKER_SCALE
        direct_y = y_cell / (GRID_SIZE - 1) * MARKER_SCALE
        costs.append([
            math.hypot(marker_x - marker["x_raw"], marker_y - marker["y_raw"])
            for marker in markers
        ])
        direct_y_costs.append([
            math.hypot(marker_x - marker["x_raw"], direct_y - marker["y_raw"])
            for marker in markers
        ])

    total, assignment = minimum_assignment(costs)
    matches = []
    errors = []
    for i, marker_index in enumerate(assignment):
        player = players[i]
        marker = markers[marker_index]
        error = costs[i][marker_index]
        errors.append(error)
        matches.append({
            "player": player["internal_number"],
            "marker_index": marker["index"],
            "wpm_cell_col_row": list(predicted[i]),
            "marker_xy": [marker["x_raw"], marker["y_raw"]],
            "error": round(error, 3),
        })

    max_error = max(errors)
    if max_error > MAX_MATCH_ERROR:
        raise SystemExit(
            f"Y-inverted WPM alignment exceeds tolerance: max error {max_error:.3f}"
        )

    # The same one-to-one matching with non-inverted Y must be materially worse.
    _, direct_assignment = minimum_assignment(direct_y_costs)
    direct_errors = [
        direct_y_costs[i][direct_assignment[i]] for i in range(len(players))
    ]
    if min(direct_errors) < 80:
        raise SystemExit("Direct-Y orientation was not sufficiently rejected")

    print(json.dumps({
        "w3i_player_starts": len(players),
        "mmp_type2_player_markers": len(markers),
        "matched_pairs": len(matches),
        "wpm_grid": [GRID_SIZE, GRID_SIZE],
        "coordinate_rule": (
            "column=floor((world_x+16384)/32); "
            "row=1023-floor((world_y+16384)/32)"
        ),
        "y_inverted_max_marker_error": round(max_error, 3),
        "direct_y_min_marker_error": round(min(direct_errors), 3),
        "matches": matches,
        "interpretation": (
            "X direction and top-down Y row inversion are corroborated by all "
            "eleven player starts. This does not validate every cell's collision."
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
