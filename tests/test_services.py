"""Automated tests for Campus Information Explorer.

Run from the project root:  python -m pytest -v
"""

import json
from pathlib import Path

import pytest
import requests

import api_client
from api_client import ApiError, fetch_users
from services import filter_users, normalize_users
from storage import save_json

FIXTURE = Path(__file__).parent / "fixtures" / "users.json"


def load_fixture() -> list[dict]:
    """Load the offline fixture and return the raw API-style records."""
    with FIXTURE.open(encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def users() -> list[dict]:
    """Normalized users built from the offline fixture."""
    return normalize_users(load_fixture())


# --- Required tests --------------------------------------------------------


def test_search_is_case_insensitive(users):
    """'leanne' and 'LEANNE' both find 'Leanne Graham'."""
    for term in ("leanne", "LEANNE", "LeAnNe"):
        result = filter_users(users, search_text=term)
        assert len(result) == 1
        assert result[0]["name"] == "Leanne Graham"


def test_search_no_match_returns_empty_list(users):
    """A nonsense search returns an empty list."""
    assert filter_users(users, search_text="zzzzzz") == []


def test_normalize_handles_missing_address_city():
    """A record with a null or absent address/company does not crash."""
    raw = [
        {"id": 10, "name": "No Address", "email": "a@b.c",
         "address": None, "company": None},
        {"id": 11, "name": "No Keys At All"},
    ]
    result = normalize_users(raw)

    assert len(result) == 2
    assert result[0]["city"] == "Unknown"
    assert result[0]["company"] == "Unknown"
    assert result[1]["city"] == "Unknown"
    assert result[1]["email"] == ""


# --- Extra service tests ---------------------------------------------------


def test_normalize_extracts_nested_fields(users):
    """Nested address.city and company.name are flattened correctly."""
    first = users[0]
    assert first == {
        "id": 1,
        "name": "Leanne Graham",
        "email": "Sincere@april.biz",
        "city": "Gwenborough",
        "company": "Romaguera-Crona",
    }


def test_empty_filter_returns_all_users(users):
    """No search text and no city returns every user."""
    assert filter_users(users) == users
    assert len(filter_users(users, "", "")) == len(users)


def test_city_filter_is_case_insensitive(users):
    """City matching ignores case."""
    result = filter_users(users, city="WISOKYBURGH")
    assert [u["name"] for u in result] == ["Ervin Howell"]


def test_name_and_city_filters_combine(users):
    """Both filters must match when both are given."""
    assert len(filter_users(users, search_text="leanne", city="Gwen")) == 1
    assert filter_users(users, search_text="leanne", city="Wisoky") == []


# --- Optional extensions: API failure and save/reload ----------------------


def test_fetch_users_raises_apierror_when_offline(monkeypatch):
    """A network failure becomes a controlled ApiError."""

    def fake_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError("no internet")

    monkeypatch.setattr(api_client.requests, "get", fake_get)

    with pytest.raises(ApiError):
        fetch_users()


def test_fetch_users_reports_http_status(monkeypatch):
    """An HTTP error keeps its status code on the ApiError."""

    class FakeResponse:
        status_code = 500

        def raise_for_status(self):
            raise requests.exceptions.HTTPError(response=self)

        def json(self):
            return []

    monkeypatch.setattr(
        api_client.requests, "get", lambda *a, **k: FakeResponse()
    )

    with pytest.raises(ApiError) as exc_info:
        fetch_users()
    assert exc_info.value.status_code == 500


def test_fetch_users_rejects_non_list_response(monkeypatch):
    """A JSON object instead of a list is rejected."""

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"error": "unexpected"}

    monkeypatch.setattr(
        api_client.requests, "get", lambda *a, **k: FakeResponse()
    )

    with pytest.raises(ApiError):
        fetch_users()


def test_save_json_roundtrip(users, tmp_path):
    """Saved JSON can be reopened and equals the original records."""
    out = tmp_path / "results.json"
    save_json(users, str(out))

    with out.open(encoding="utf-8") as f:
        assert json.load(f) == users


def test_save_json_invalid_path_raises_oserror(users, tmp_path):
    """Writing into a folder that does not exist raises OSError."""
    bad_path = tmp_path / "missing_folder" / "results.json"
    with pytest.raises(OSError):
        save_json(users, str(bad_path))
