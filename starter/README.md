# Sudoku Game — Refactored Flask Project

A refactored version of the legacy Flask Sudoku starter project.

## Features

- Unique-solution Sudoku generation
- Easy / Medium / Hard difficulty
- Timer
- Hint system with locked, highlighted hint cells
- Check Puzzle validation
- Immediate invalid-entry highlighting
- Top 10 leaderboard with localStorage persistence
- Light / dark mode
- Responsive desktop/mobile interface
- Automated pytest coverage

## Run locally

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the app:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Run tests

From the `starter` directory:

```bash
pytest -q
```

## Project structure

- `app.py` — Flask routes and API validation
- `sudoku_logic.py` — Sudoku generation and solver
- `templates/` — HTML
- `static/main.js` — game interaction
- `static/styles.css` — responsive UI and themes
- `tests/` — automated tests
- `instruction.md` — project-specific Copilot instructions

## Copilot evidence

The final assignment also requires screenshots of Copilot conversations.
Those screenshots should be captured from your own Copilot session for the
milestones listed in the project brief; they should not be fabricated.
