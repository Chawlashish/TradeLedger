from itertools import count

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "trades", [])
    monkeypatch.setattr(main, "trade_ids", count(1))

    with TestClient(main.app) as test_client:
        yield test_client


def test_create_and_get_trade(client, valid_trade):
    response = client.post("/trades", json=valid_trade)
    assert response.status_code == 201
    created_trade = response.json()
    trade_id = created_trade["id"]
    response = client.get(f"/trades/{trade_id}")
    assert response.status_code == 200
    assert response.json() == created_trade


def create(client, payload, **changes):
    response = client.post("/trades", json={**payload, **changes})
    assert response.status_code == 201, response.text
    return response.json()


def read(client, trade):
    response = client.get(f"/trades/{trade['id']}")
    assert response.status_code == 200
    return response.json()


def listing(client):
    response = client.get("/trades")
    assert response.status_code == 200
    return response.json()


def test_get_second_trade(client, valid_trade):
    first = create(client, valid_trade)
    second = create(client, valid_trade, notes="Second trade")
    assert first["id"] != second["id"]
    assert second["notes"] == "Second trade"
    assert read(client, second) == second
    assert listing(client) == [first, second]


def test_empty_journal(client):
    assert listing(client) == []


def test_invalid_trade_is_not_saved(client, valid_trade):
    original = create(client, valid_trade)
    response = client.post("/trades", json={**valid_trade, "lot_size": -1})
    assert response.status_code == 422
    assert any(error["loc"][-1] == "lot_size" for error in response.json()["detail"])
    assert listing(client) == [original]


@pytest.mark.parametrize("changes", [{"commission": 2.5}, {"notes": None}])
def test_partial_update(client, valid_trade, changes):
    trade = create(client, valid_trade, notes="Keep unless cleared", commission=1)
    response = client.patch(f"/trades/{trade['id']}", json=changes)
    assert response.status_code == 200
    expected = {**trade, **changes}
    assert response.json() == expected
    assert read(client, trade) == expected


@pytest.mark.parametrize(
    "changes",
    [
        {"exit_price": 4750},
        {"exit_time": "2026-12-16T15:00:00+05:30"},
        {"commission": -1},
        {"exit_price": 4750, "exit_time": "2026-12-16T08:29:00Z"},
    ],
)
def test_rejected_update_preserves_trade(client, valid_trade, changes):
    trade = create(client, valid_trade, notes="Original")
    response = client.patch(
        f"/trades/{trade['id']}", json={**changes, "notes": "Changed"}
    )
    assert response.status_code == 422
    assert read(client, trade) == trade


def test_close_after_rejected_exit(client, valid_trade):
    trade = create(client, valid_trade)
    url = f"/trades/{trade['id']}"
    early = {"exit_price": 4750, "exit_time": "2026-12-16T13:59:00+05:30"}
    assert client.patch(url, json=early).status_code == 422
    assert read(client, trade) == trade
    closing = {**early, "exit_time": "2026-12-16T14:30:00+05:30"}
    response = client.patch(url, json=closing)
    assert response.status_code == 200
    assert response.json() == {**trade, **closing}
    assert read(client, trade) == response.json()


def test_delete_middle_and_create_again(client, valid_trade):
    first, middle, last = [create(client, valid_trade) for _ in range(3)]
    url = f"/trades/{middle['id']}"
    response = client.delete(url)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404
    assert client.patch(url, json={"notes": "Missing"}).status_code == 404
    assert listing(client) == [first, last]
    assert read(client, last) == last
    new = create(client, valid_trade)
    assert new["id"] > max(t["id"] for t in [first, middle, last])
    assert listing(client) == [first, last, new]


@pytest.mark.parametrize("path, status", [("999", 404), ("abc", 422)])
def test_invalid_lookup(client, path, status):
    assert client.get(f"/trades/{path}").status_code == status
