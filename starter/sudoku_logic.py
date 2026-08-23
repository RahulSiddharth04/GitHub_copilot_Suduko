"""Sudoku generation, solving, and validation utilities."""

from __future__ import annotations

import copy
import random
from typing import Iterable

SIZE = 9
BOX_SIZE = 3
EMPTY = 0
DIFFICULTY_CLUES = {
    "easy": 40,
    "medium": 34,
    "hard": 28,
}


def deep_copy(board: list[list[int]]) -> list[list[int]]:
    return copy.deepcopy(board)


def create_empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]


def is_valid_board_shape(board: object) -> bool:
    """Return True when board is a 9x9 matrix containing integers 0-9."""
    if not isinstance(board, list) or len(board) != SIZE:
        return False
    return all(
        isinstance(row, list)
        and len(row) == SIZE
        and all(isinstance(value, int) and 0 <= value <= SIZE for value in row)
        for row in board
    )


def is_safe(board: list[list[int]], row: int, col: int, num: int) -> bool:
    """Return whether num can legally be placed at row/col."""
    if not (0 <= row < SIZE and 0 <= col < SIZE and 1 <= num <= SIZE):
        return False

    for x in range(SIZE):
        if board[row][x] == num or board[x][col] == num:
            return False

    start_row = row - row % BOX_SIZE
    start_col = col - col % BOX_SIZE
    for r in range(start_row, start_row + BOX_SIZE):
        for c in range(start_col, start_col + BOX_SIZE):
            if board[r][c] == num:
                return False
    return True


def find_empty(board: list[list[int]]) -> tuple[int, int] | None:
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                return row, col
    return None


def solve_board(board: list[list[int]]) -> bool:
    """Solve board in place using backtracking."""
    empty = find_empty(board)
    if empty is None:
        return True

    row, col = empty
    candidates = list(range(1, SIZE + 1))
    random.shuffle(candidates)

    for candidate in candidates:
        if is_safe(board, row, col, candidate):
            board[row][col] = candidate
            if solve_board(board):
                return True
            board[row][col] = EMPTY

    return False


def count_solutions(board: list[list[int]], limit: int = 2) -> int:
    """Count solutions, stopping once limit is reached."""
    if not is_valid_board_shape(board):
        return 0

    if limit < 1:
        return 0

    empty = find_empty(board)
    if empty is None:
        return 1

    row, col = empty
    count = 0
    for candidate in range(1, SIZE + 1):
        if is_safe(board, row, col, candidate):
            board[row][col] = candidate
            count += count_solutions(board, limit)
            board[row][col] = EMPTY
            if count >= limit:
                return count
    return count


def has_unique_solution(board: list[list[int]]) -> bool:
    """Return True only when the puzzle has exactly one solution."""
    if not is_valid_board_shape(board):
        return False
    return count_solutions(deep_copy(board), limit=2) == 1


def ensure_unique_solution(board: list[list[int]]) -> None:
    """Raise if the board is not a valid Sudoku with exactly one solution."""
    if not has_unique_solution(board):
        raise ValueError("Generated puzzle does not have exactly one valid solution.")


def fill_board(board: list[list[int]]) -> bool:
    """Compatibility wrapper for the original starter implementation."""
    return solve_board(board)


def remove_cells(board: list[list[int]], clues: int) -> None:
    """Remove cells while preserving a unique solution."""
    clues = max(17, min(SIZE * SIZE, int(clues)))
    target_removed = SIZE * SIZE - clues
    positions = [(r, c) for r in range(SIZE) for c in range(SIZE)]
    random.shuffle(positions)

    removed = 0
    for row, col in positions:
        if removed >= target_removed:
            break
        backup = board[row][col]
        board[row][col] = EMPTY
        if has_unique_solution(board):
            removed += 1
        else:
            board[row][col] = backup


def generate_puzzle(clues: int = 35) -> tuple[list[list[int]], list[list[int]]]:
    """Generate a valid puzzle and its solution with exactly one solution."""
    clues = max(17, min(SIZE * SIZE, int(clues)))
    solution = create_empty_board()
    fill_board(solution)

    puzzle = deep_copy(solution)
    remove_cells(puzzle, clues)
    ensure_unique_solution(puzzle)
    return puzzle, solution


def board_from_values(values: Iterable[Iterable[object]]) -> list[list[int]] | None:
    """Convert client values to a safe integer 9x9 board."""
    try:
        board = [[int(value) for value in row] for row in values]
    except (TypeError, ValueError):
        return None
    return board if is_valid_board_shape(board) else None
