"""API for processing and filtering user object."""

from typing import Any


def normalize_users(raw_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convert raw API records into flat user dictionaries.

    Args:
        raw_records: Raw user records from the API.

    Returns:
        A list of normalized dictionaries with id, name,
        email, city, and company.
    """
    normalized: list[dict[str, Any]] = []

    for record in raw_records:
        address = record.get("address")
        company = record.get("company")

        city = address.get("city") if isinstance(address, dict) else None
        company_name = (
            company.get("name") if isinstance(company, dict) else None
        )

        normalized.append(
            {
                "id": record.get("id"),
                "name": record.get("name") or "",
                "email": record.get("email") or "",
                "city": city or "Unknown",
                "company": company_name or "Unknown",
            }
        )

    return normalized


def filter_users(
    users: list[dict[str, Any]],
    search_text: str = "",
    city: str = "",
) -> list[dict[str, Any]]:
    """Filter users by name and city.

    Args:
        users: Normalized user dictionaries.
        search_text: Case-insensitive substring to match against name.
        city: Case-insensitive substring to match against city.

    Returns:
        A list of users matching the provided filters.
    """
    search_query = search_text.strip().lower()
    city_query = city.strip().lower()

    if not search_query and not city_query:
        return list(users)

    return [
        user
        for user in users
        if (
            not search_query
            or search_query in str(user.get("name", "")).lower()
        )
        and (not city_query or city_query in str(user.get("city", "")).lower())
    ]
