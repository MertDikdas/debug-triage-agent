import os
from pathlib import Path

from dotenv import load_dotenv
from agents.decorators import tool

load_dotenv()

project_path = os.getenv("PROJECT_PATH")

if not project_path:
    raise RuntimeError("PROJECT_PATH is not defined in .env")

PROJECT_ROOT = Path(project_path).expanduser().resolve()

IGNORED_DIRECTORIES = {
    ".git",
    ".idea",
    ".venv",
    "node_modules",
    "target",
    "build",
    ".gradle",
}

BLOCKED_FILES = {
    ".env",
}

BLOCKED_EXTENSIONS = {
    ".key",
    ".pem",
    ".p12",
    ".pfx",
}


def get_safe_path(relative_path: str) -> Path:
    requested_path = (PROJECT_ROOT / relative_path).resolve()

    if requested_path != PROJECT_ROOT and PROJECT_ROOT not in requested_path.parents:
        raise ValueError("Access outside the project directory is not allowed.")

    return requested_path


def is_blocked(path: Path) -> bool:
    relative_parts = path.relative_to(PROJECT_ROOT).parts

    if any(part in IGNORED_DIRECTORIES for part in relative_parts):
        return True

    if path.name in BLOCKED_FILES:
        return True

    if path.suffix.lower() in BLOCKED_EXTENSIONS:
        return True

    return False


@tool
def list_project_files(path: str = ".") -> str:
    """
    List files and directories inside the Spring Boot project.

    Args:
        path: Relative directory path inside the project.
    """

    print(f"[TOOL] Listing directory: {path}")

    target = get_safe_path(path)

    if not target.exists():
        return f"Path does not exist: {path}"

    if not target.is_dir():
        return f"Path is not a directory: {path}"

    items = []

    for item in sorted(target.iterdir(), key=lambda p: p.name.lower()):
        if is_blocked(item):
            continue

        relative = item.relative_to(PROJECT_ROOT)

        if item.is_dir():
            items.append(f"[DIR]  {relative}")
        else:
            items.append(f"[FILE] {relative}")

    if not items:
        return "Directory is empty or contains only ignored files."

    return "\n".join(items[:200])


@tool
def read_project_file(path: str) -> str:
    """
    Read a text file from the Spring Boot project.

    Use this tool when a file may contain code or configuration relevant
    to the reported error.

    Args:
        path: Relative file path inside the project.
    """

    print(f"[TOOL] Reading file: {path}")

    target = get_safe_path(path)

    if is_blocked(target):
        return "Access to this file is blocked."

    if not target.exists():
        return f"File does not exist: {path}"

    if not target.is_file():
        return f"Path is not a file: {path}"

    try:
        content = target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "This file is not a readable UTF-8 text file."

    max_characters = 30_000

    if len(content) > max_characters:
        content = content[:max_characters]
        content += "\n\n[FILE TRUNCATED]"

    return content


@tool
def search_project_files(query: str) -> str:
    """
    Search for files inside the Spring Boot project by file name or path.

    Use this tool to quickly locate configuration, source, test,
    Docker, Maven, or migration files related to a problem.

    Args:
        query: Text to search for in file names and relative paths.
    """

    print(f"[TOOL] Searching project files for: {query}")

    query = query.lower().strip()

    if not query:
        return "Search query cannot be empty."

    matches = []

    for item in PROJECT_ROOT.rglob("*"):
        if is_blocked(item):
            continue

        if not item.is_file():
            continue

        relative = item.relative_to(PROJECT_ROOT)
        relative_text = str(relative).lower()

        if query in relative_text:
            matches.append(str(relative))

        if len(matches) >= 100:
            break

    if not matches:
        return f"No files found matching: {query}"

    return "\n".join(matches)