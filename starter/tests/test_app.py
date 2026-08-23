import pytest

import app


@pytest.fixture()
def client():
    app.app.config.update(TESTING=True)
    app.CURRENT["puzzle"] = None
    app.CURRENT["solution"] = None
    with app.app.test_client() as client:
        yield client


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Sudoku" in response.data


@pytest.mark.parametrize("difficulty", ["easy", "medium", "hard"])
def test_new_game_returns_puzzle_for_each_difficulty(client, difficulty):
    response = client.get(f"/new?difficulty={difficulty}")
    assert response.status_code == 200
    data = response.get_json()
    assert data["difficulty"] == difficulty
    assert len(data["puzzle"]) == 9
    assert all(len(row) == 9 for row in data["puzzle"])
    assert app.sudoku_logic.has_unique_solution(data["puzzle"])
    assert app.sudoku_logic.count_solutions(data["puzzle"]) == 1


def test_invalid_difficulty(client):
    response = client.get("/new?difficulty=expert")
    assert response.status_code == 400


def test_check_without_game(client):
    response = client.post("/check", json={"board": [[0] * 9 for _ in range(9)]})
    assert response.status_code == 400


def test_check_rejects_invalid_board(client):
    client.get("/new?difficulty=medium")
    response = client.post("/check", json={"board": [[0] * 8]})
    assert response.status_code == 400


def test_check_correct_solution(client):
    client.get("/new?difficulty=medium")
    solution = app.CURRENT["solution"]
    response = client.post("/check", json={"board": solution})
    assert response.status_code == 200
    data = response.get_json()
    assert data["incorrect"] == []
    assert data["complete"] is True


def test_check_marks_only_incorrect_entered_cells(client):
    client.get("/new?difficulty=medium")
    solution = app.CURRENT["solution"]
    board = [row[:] for row in solution]
    board[0][0] = 1 if solution[0][0] != 1 else 2
    response = client.post("/check", json={"board": board})
    data = response.get_json()
    assert [0, 0] in data["incorrect"]
    assert data["complete"] is False
