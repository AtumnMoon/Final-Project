"""API for parsing and validating http/json calls."""

from typing import Any, override

import requests

API_URL: str = "https://jsonplaceholder.typicode.com/users"


class ApiError(Exception):
    """Raised when the API request fails or return unexpected data."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        """Initialize the error with a message and optional HTTP status code."""
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    @override
    def __str__(self) -> str:
        if self.status_code is not None:
            return f"[{self.status_code}] {self.message}"
        return self.message


def fetch_users(url: str = API_URL) -> list[dict[str, Any]]:
    """GET the users from the API.

    Args:
        url: The API endpoint URL to fetch users from.

    Returns:
        A list of user dictionaries.

    Raises:
        ApiError: If the request fails or the response is not a list.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        status_code = e.response.status_code if e.response is not None else None
        raise ApiError(
            f"Failed to fetch users: {e}", status_code=status_code
        ) from e

    if not isinstance(data, list):
        raise ApiError(f"Expected a list of users, got {type(data).__name__}")

    return data
