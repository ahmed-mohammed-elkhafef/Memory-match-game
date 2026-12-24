"""Create the project skeleton for the Memory Match Game.

Run once from the repository root:

    python project_setup.py

The script is safe to run more than once: it never overwrites a file
that already exists.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent

PACKAGES = ["game", "models", "services", "gui"]

MODULES = {
    "game": ["card.py", "board.py", "game.py"],
    "models": ["player.py", "result.py"],
    "services": ["score.py", "storage.py", "leaderboard.py"],
}

EXTRA_FOLDERS = ["data", "assets/images"]

README = """# Memory Match Game

Python final project: a card-matching game with difficulty levels, scoring
and a persistent leaderboard.

## Features

## Installation

## Running the application

## Project structure

## Tests
"""

REQUIREMENTS = """# The application uses only the Python standard library, tkinter included.
"""

GITIGNORE = """__pycache__/
*.pyc
.venv/
venv/
.env
.idea/
.vscode/
.DS_Store
"""


def create_folders():
    """Create every package and data folder if it is missing."""
    for name in PACKAGES + EXTRA_FOLDERS:
        (ROOT / name).mkdir(parents=True, exist_ok=True)


def create_packages():
    """Add __init__.py to each package and an empty file for each module."""
    for package in PACKAGES:
        (ROOT / package / "__init__.py").touch(exist_ok=True)
        for module in MODULES.get(package, []):
            (ROOT / package / module).touch(exist_ok=True)


def create_root_files():
    """Create the entry point, the README and the requirements file."""
    for name, content in (("main.py", ""), ("README.md", README), ("requirements.txt", REQUIREMENTS)):
        path = ROOT / name
        if not path.exists():
            path.write_text(content, encoding="utf-8")


def create_data_file():
    """Start the leaderboard file as an empty JSON list."""
    path = ROOT / "data" / "leaderboard.json"
    if not path.exists():
        path.write_text("[]\n", encoding="utf-8")


def create_keep_files():
    """Git ignores empty folders, so each one needs a placeholder file."""
    for folder in EXTRA_FOLDERS:
        (ROOT / folder / ".gitkeep").touch(exist_ok=True)


def create_gitignore():
    """Write the .gitignore file once."""
    path = ROOT / ".gitignore"
    if not path.exists():
        path.write_text(GITIGNORE, encoding="utf-8")


def main():
    create_folders()
    create_packages()
    create_root_files()
    create_data_file()
    create_keep_files()
    create_gitignore()
    print("Project structure is ready.")


if __name__ == "__main__":
    main()
