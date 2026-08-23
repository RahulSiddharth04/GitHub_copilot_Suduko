from __future__ import annotations

from flask import Flask, jsonify, render_template, request

import sudoku_logic

app = Flask(__name__)

# The starter project uses a single in-memory game. Keep that behavior,
# while validating all client input before using it.
CURRENT = {
    "puzzle": None,
    "solution": None,
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/new")
def new_game():
    difficulty = request.args.get("difficulty", "medium").lower()
    if difficulty not in sudoku_logic.DIFFICULTY_CLUES:
        return jsonify({"error": "Difficulty must be easy, medium, or hard."}), 400

    clues = sudoku_logic.DIFFICULTY_CLUES[difficulty]
    puzzle, solution = sudoku_logic.generate_puzzle(clues)
    CURRENT["puzzle"] = puzzle
    CURRENT["solution"] = solution

    return jsonify(
        {
            "puzzle": puzzle,
            "solution": solution,
            "difficulty": difficulty,
            "clues": sum(value != 0 for row in puzzle for value in row),
        }
    )


@app.route("/check", methods=["POST"])
def check_solution():
    if CURRENT["solution"] is None or CURRENT["puzzle"] is None:
        return jsonify({"error": "No game in progress. Start a new game first."}), 400

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body."}), 400

    board = sudoku_logic.board_from_values(data.get("board", []))
    if board is None:
        return jsonify({"error": "Board must be a valid 9x9 grid containing values 0-9."}), 400

    incorrect = []
    for row in range(sudoku_logic.SIZE):
        for col in range(sudoku_logic.SIZE):
            # Empty cells are not marked as incorrect until a user enters a value.
            if board[row][col] != 0 and board[row][col] != CURRENT["solution"][row][col]:
                incorrect.append([row, col])

    complete = all(
        board[row][col] == CURRENT["solution"][row][col]
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
    )

    return jsonify({"incorrect": incorrect, "complete": complete})


if __name__ == "__main__":
    app.run(debug=True)
