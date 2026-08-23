# GitHub Copilot Instructions — Sudoku Refactoring Project

## Project goal
Refactor the legacy Flask Sudoku application into a modular, maintainable,
responsive game while preserving existing behavior and adding the required
features from the project brief.

## Architecture
- `app.py` owns Flask routes and request validation.
- `sudoku_logic.py` owns Sudoku generation, solving, and validation.
- `templates/index.html` owns semantic page structure.
- `static/main.js` owns client-side interaction, timer, hints, checks,
  leaderboard persistence, and theme state.
- `static/styles.css` owns presentation, responsive layout, and themes.
- `tests/` contains automated regression and feature tests.

## Coding standards
- Prefer small, single-purpose functions.
- Avoid duplicated Sudoku logic.
- Validate external/client input before using it.
- Use descriptive names and clear comments where behavior is non-obvious.
- Preserve accessibility: labels, status messages, keyboard-friendly controls,
  and sufficient contrast.
- Keep frontend and backend responsibilities separate.
- Handle expected errors gracefully with user-facing messages.

## Sudoku rules
- The board is 9x9.
- Values are 1-9.
- Each row, column, and 3x3 box must contain unique values.
- Every generated puzzle must have exactly one solution.
- Difficulty controls the number of prefilled clues.

## Required game features
- Easy, Medium, and Hard difficulty.
- Timer.
- Hint button that fills and locks one correct empty cell.
- Check Puzzle button.
- Immediate invalid-entry feedback.
- Top 10 leaderboard containing player, time, difficulty, and hints.
- Leaderboard persistence using browser localStorage.
- Light/dark mode.
- Responsive desktop/mobile layout.
- Visually distinct 3x3 boxes.
- Completion message with time and hints.

## Testing rules
- Run the existing tests before refactoring.
- Add tests for every new backend behavior.
- Do not remove tests merely to make a suite pass.
- Run the full suite after each significant change.

## Copilot usage
Use focused prompts for one change at a time. Explain the intended change
before accepting substantial edits. Review generated code manually and reject
suggestions that introduce duplication, weaken validation, or remove tests.
