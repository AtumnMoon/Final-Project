# Campus Information Explorer

A small beginner-level Python command-line app that retrieves **fictional** user records from the [JSONPlaceholder](https://jsonplaceholder.typicode.com/users) API, searches them by name and/or city, shows the match count, and exports the results to JSON. This is a programming simulation, not a real campus directory, and no private data is collected.

## Requirements

- Python 3.12+ (the code uses `typing.override`)
- Internet connection for live retrieval (tests run offline)

## Installation

```bash
python -m venv .venv

# Activate (pick one)
.venv\Scripts\Activate.ps1        # Windows PowerShell
.venv\Scripts\activate.bat        # Windows Command Prompt
source .venv/bin/activate         # macOS / Linux

python -m pip install -r requirements.txt
```

## Run the app

```bash
python main.py
```

The program asks for an **optional name** and an **optional city**:

- Press Enter on one prompt to search by the other only.
- Fill in both and a user must match **both**.
- Leave both empty to list all users.
- Matching is case-insensitive and uses partial text.

## Run the tests

From the project root:

```bash
python -m pytest -v
```

Tests use `tests/fixtures/users.json` and mocked requests, so no internet is needed.

## Example

Input:

```
Filter by name (press Enter to skip): leanne
Filter by city (press Enter to skip):
```

Output:

```
- Leanne Graham (Gwenborough)

Found 1 matching user(s).

Save results to JSON? (y/n): y
Export path [output/results.json]:
Saved 1 user(s) to output/results.json.
```

## Error handling

- API unavailable or offline: prints `Could not fetch users: ...` and exits without crashing.
- No matches: prints `No users matched your search.`
- Invalid export path: prints `Invalid export path (...)` and returns.

## Project structure

| File | Responsibility |
|---|---|
| `main.py` | CLI: user input and printing |
| `api_client.py` | API retrieval and `ApiError` |
| `services.py` | Normalizing and filtering users |
| `storage.py` | Saving records to JSON |
| `tests/test_services.py` | Automated tests |
| `tests/fixtures/users.json` | Fictional offline sample data |
| `output/results.json` | Sample exported output |
| `evidence/` | Screenshots, contribution notes, video link |

## Authors

- Partner A: Jay Andrei Olleres, 2025-00456-SR-0
- Partner B: Eliazar Estolano, 2025-00446-SR-0
