from unittest.mock import MagicMock, patch
from app import app


def test_index_returns_200_and_title():
    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"Task Manager" in response.data


@patch("app.get_db")
def test_get_tasks_returns_json_without_db(mock_get_db):
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [{"id": 1, "title": "Write tests"}]

    mock_conn = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_db.return_value = mock_conn

    client = app.test_client()
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.get_json() == [{"id": 1, "title": "Write tests"}]
    mock_cursor.execute.assert_called_once_with("SELECT * FROM tasks")
    mock_conn.close.assert_called_once()


@patch("app.get_db")
def test_add_task_inserts_without_db(mock_get_db):
    mock_cursor = MagicMock()
    mock_conn = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_db.return_value = mock_conn

    client = app.test_client()
    response = client.post("/tasks", data={"title": "Buy milk"})

    assert response.status_code == 200
    assert b"Task added." in response.data
    mock_cursor.execute.assert_called_once_with(
        "INSERT INTO tasks (title) VALUES (%s)",
        ("Buy milk",),
    )
    mock_conn.commit.assert_called_once()
    mock_conn.close.assert_called_once()
