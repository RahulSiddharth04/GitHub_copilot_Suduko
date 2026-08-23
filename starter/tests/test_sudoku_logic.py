import pytest

import sudoku_logic


def test_empty_board_is_valid_shape():
    assert sudoku_logic.is_valid_board_shape(sudoku_logic.create_empty_board())


def test_solver_solves_board():
    board = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]
    assert sudoku_logic.solve_board(board)
    assert all(0 not in row for row in board)


@pytest.mark.parametrize(
    ("difficulty", "clues"),
    [("easy", sudoku_logic.DIFFICULTY_CLUES["easy"]), ("medium", sudoku_logic.DIFFICULTY_CLUES["medium"]), ("hard", sudoku_logic.DIFFICULTY_CLUES["hard"])],
)
def test_generated_puzzle_has_unique_solution_for_each_difficulty(difficulty, clues):
    puzzle, solution = sudoku_logic.generate_puzzle(clues)
    assert sudoku_logic.count_solutions(puzzle) == 1
    assert sudoku_logic.has_unique_solution(puzzle)
    assert all(0 not in row for row in solution)
    assert sudoku_logic.DIFFICULTY_CLUES[difficulty] == clues


def test_unique_solution_detector_rejects_empty_board():
    # An empty Sudoku has many solutions.
    assert not sudoku_logic.has_unique_solution(sudoku_logic.create_empty_board())


def test_remove_cells_preserves_solution():
    puzzle, solution = sudoku_logic.generate_puzzle(45)
    for row in range(9):
        for col in range(9):
            if puzzle[row][col] != 0:
                assert puzzle[row][col] == solution[row][col]
