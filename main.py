"""Provides a CLI interface for API requests."""

from pathlib import Path
from typing import Any

from api_client import ApiError, fetch_users
from services import filter_users, normalize_users
from storage import save_json


def display_users(users: list[dict[str, Any]]) -> None:
    """Print each matching user with their city, then the match count.

    Args:
        users: The filtered list of normalized user dictionaries.
    """
    for user in users:
        print(f"- {user['name']} ({user['city']})")
    print(f"\nFound {len(users)} matching user(s).")


def ask_save(users: list[dict[str, Any]]) -> None:
    """Prompt the user to optionally save results to a JSON file.

    Args:
        users: The filtered list of normalized user dictionaries to save.
    """
    choice = input("\nSave results to JSON? (y/n): ").strip().lower()
    if choice != "y":
        return

    default_path = "output/results.json"
    path = input(f"Export path [{default_path}]: ").strip() or default_path

    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        save_json(users, path)
        print(f"Saved {len(users)} user(s) to {path}.")
    except OSError as e:
        print(f"Invalid export path ({path}): {e}")


def main() -> None:
    """Run the interactive user lookup and export CLI."""
    try:
        raw_users = fetch_users()
    except ApiError as e:
        print(f"Could not fetch users: {e}")
        return

    users = normalize_users(raw_users)

    search_text = input("Filter by name (press Enter to skip): ").strip()
    city = input("Filter by city (press Enter to skip): ").strip()

    matched = filter_users(users, search_text=search_text, city=city)
    if not matched:
        print("No users matched your search.")
        return

    display_users(matched)
    ask_save(matched)


if __name__ == "__main__":
    main()
