const SIZE = 9;
const STORAGE_KEY = "sudokuScores";
const THEME_KEY = "sudokuDarkMode";

let puzzle = [];
let solution = [];
let difficulty = "medium";
let hintsUsed = 0;
let elapsedSeconds = 0;
let timerId = null;
let gameFinished = false;

const $ = (selector) => document.querySelector(selector);

function formatTime(totalSeconds) {
  const minutes = Math.floor(totalSeconds / 60).toString().padStart(2, "0");
  const seconds = (totalSeconds % 60).toString().padStart(2, "0");
  return `${minutes}:${seconds}`;
}

function setMessage(text, type = "") {
  const message = $("#message");
  message.textContent = text;
  message.className = `message ${type}`.trim();
}

function startTimer() {
  stopTimer();
  timerId = window.setInterval(() => {
    if (!gameFinished) {
      elapsedSeconds += 1;
      $("#timer").textContent = formatTime(elapsedSeconds);
    }
  }, 1000);
}

function stopTimer() {
  if (timerId !== null) {
    window.clearInterval(timerId);
    timerId = null;
  }
}

function createBoardElement() {
  const board = $("#sudoku-board");
  board.replaceChildren();

  for (let row = 0; row < SIZE; row += 1) {
    for (let col = 0; col < SIZE; col += 1) {
      const input = document.createElement("input");
      input.type = "text";
      input.inputMode = "numeric";
      input.maxLength = 1;
      input.className = "sudoku-cell";
      input.dataset.row = row;
      input.dataset.col = col;
      input.setAttribute("role", "gridcell");
      input.setAttribute("aria-label", `Row ${row + 1}, column ${col + 1}`);
      board.appendChild(input);
    }
  }
}

function renderPuzzle(newPuzzle) {
  puzzle = newPuzzle;
  createBoardElement();

  const cells = $("#sudoku-board").querySelectorAll(".sudoku-cell");
  cells.forEach((cell) => {
    const row = Number(cell.dataset.row);
    const col = Number(cell.dataset.col);
    const value = puzzle[row][col];

    cell.value = value === 0 ? "" : value;
    cell.disabled = value !== 0;

    if (value !== 0) {
      cell.classList.add("prefilled");
    }
  });
}

function getBoard() {
  const board = Array.from({ length: SIZE }, () => Array(SIZE).fill(0));

  $("#sudoku-board").querySelectorAll(".sudoku-cell").forEach((cell) => {
    const row = Number(cell.dataset.row);
    const col = Number(cell.dataset.col);
    const value = Number.parseInt(cell.value, 10);
    board[row][col] = Number.isInteger(value) ? value : 0;
  });

  return board;
}

function clearIncorrectHighlights() {
  $("#sudoku-board").querySelectorAll(".incorrect").forEach((cell) => {
    cell.classList.remove("incorrect");
  });
}

function isBoardComplete(board) {
  return board.every((row, r) =>
    row.every((value, c) => value === solution[r][c])
  );
}

function renderScores() {
  const body = $("#scores-body");
  const scores = getScores();

  body.replaceChildren();

  if (scores.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 5;
    cell.textContent = "No scores yet. Solve a puzzle to start the leaderboard.";
    row.appendChild(cell);
    body.appendChild(row);
    return;
  }

  scores.forEach((score, index) => {
    const row = document.createElement("tr");
    [index + 1, score.name, formatTime(score.time), score.difficulty, score.hints].forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = String(value);
      row.appendChild(cell);
    });
    body.appendChild(row);
  });
}

function getScores() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(stored) ? stored : [];
  } catch {
    return [];
  }
}

function saveScore(name) {
  const scores = getScores();
  scores.push({
    name: name.trim().slice(0, 30),
    time: elapsedSeconds,
    difficulty,
    hints: hintsUsed,
  });

  scores.sort((a, b) => a.time - b.time);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(scores.slice(0, 10)));
  renderScores();
}

function applyTheme() {
  const dark = localStorage.getItem(THEME_KEY) === "true";
  document.body.classList.toggle("dark-mode", dark);
  $("#theme-toggle").textContent = dark ? "Light mode" : "Dark mode";
}

async function newGame() {
  gameFinished = false;
  hintsUsed = 0;
  elapsedSeconds = 0;
  $("#hint-count").textContent = "0";
  $("#timer").textContent = "00:00";
  difficulty = $("#difficulty").value;
  setMessage("Generating a unique puzzle…", "info");

  try {
    const response = await fetch(`/new?difficulty=${encodeURIComponent(difficulty)}`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Unable to start a game.");
    }

    solution = data.solution || [];
    // The solution is intentionally returned only to the browser for gameplay.
    // The /check endpoint remains authoritative for validation.
    renderPuzzle(data.puzzle);
    setMessage(`${difficulty[0].toUpperCase()}${difficulty.slice(1)} puzzle ready.`, "info");
    startTimer();
  } catch (error) {
    stopTimer();
    setMessage(error.message, "error");
  }
}

async function checkSolution() {
  if (gameFinished) return;

  clearIncorrectHighlights();
  const board = getBoard();

  try {
    const response = await fetch("/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ board }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Unable to check the puzzle.");
    }

    data.incorrect.forEach(([row, col]) => {
      const cell = document.querySelector(
        `.sudoku-cell[data-row="${row}"][data-col="${col}"]`
      );
      if (cell) cell.classList.add("incorrect");
    });

    if (data.complete) {
      finishGame();
    } else if (data.incorrect.length > 0) {
      setMessage("Some entries are incorrect.", "error");
    } else {
      setMessage("No incorrect entries found so far.", "success");
    }
  } catch (error) {
    setMessage(error.message, "error");
  }
}

function finishGame() {
  gameFinished = true;
  stopTimer();
  setMessage(
    `Congratulations! You solved it in ${formatTime(elapsedSeconds)} using ${hintsUsed} hint(s).`,
    "success"
  );

  $("#completion-summary").textContent =
    `Time: ${formatTime(elapsedSeconds)} · Hints: ${hintsUsed} · Difficulty: ${difficulty}`;

  $("#player-name").value = "";
  $("#name-dialog").showModal();
}

function giveHint() {
  if (gameFinished) return;

  const candidates = [...$("#sudoku-board").querySelectorAll(".sudoku-cell")]
    .filter((cell) => !cell.disabled && !cell.value);

  if (candidates.length === 0) {
    setMessage("There are no empty cells available for a hint.", "info");
    return;
  }

  const cell = candidates[Math.floor(Math.random() * candidates.length)];
  const row = Number(cell.dataset.row);
  const col = Number(cell.dataset.col);

  cell.value = solution[row][col];
  cell.disabled = true;
  cell.classList.add("hinted");
  hintsUsed += 1;
  $("#hint-count").textContent = String(hintsUsed);
  setMessage("A correct cell was revealed and locked.", "success");

  if (isBoardComplete(getBoard())) {
    finishGame();
  }
}

function toggleTheme() {
  const dark = !document.body.classList.contains("dark-mode");
  document.body.classList.toggle("dark-mode", dark);
  localStorage.setItem(THEME_KEY, String(dark));
  $("#theme-toggle").textContent = dark ? "Light mode" : "Dark mode";
}

function handleBoardInput(event) {
  const cell = event.target.closest(".sudoku-cell");
  if (!cell || cell.disabled) return;

  const value = cell.value.replace(/[^1-9]/g, "").slice(0, 1);
  cell.value = value;
  cell.classList.remove("incorrect");

  if (!value) return;

  const row = Number(cell.dataset.row);
  const col = Number(cell.dataset.col);
  if (solution[row]?.[col] && Number(value) !== solution[row][col]) {
    cell.classList.add("incorrect");
  }
}

function clearScores() {
  localStorage.removeItem(STORAGE_KEY);
  renderScores();
  setMessage("Leaderboard cleared.", "info");
}

window.addEventListener("DOMContentLoaded", () => {
  applyTheme();
  renderScores();

  // Event delegation for all Sudoku cell input events.
  $("#sudoku-board").addEventListener("input", handleBoardInput);

  $("#new-game").addEventListener("click", newGame);
  $("#hint-button").addEventListener("click", giveHint);
  $("#check-solution").addEventListener("click", checkSolution);
  $("#theme-toggle").addEventListener("click", toggleTheme);
  $("#clear-scores").addEventListener("click", clearScores);

  $("#difficulty").addEventListener("change", newGame);

  $("#score-form").addEventListener("submit", (event) => {
    if (event.submitter?.value === "save") {
      const name = $("#player-name").value.trim();
      if (!name) {
        event.preventDefault();
        return;
      }
      saveScore(name);
    }
  });

  newGame();
});
