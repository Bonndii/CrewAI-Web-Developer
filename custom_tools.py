import json
import os
from crewai.tools import tool

@tool("CreateProjectStructure")
def create_project_structure(structure_json: str) -> str:
    """
    Creates directories and empty files for the project.

    Args:
        structure_json: A JSON string in this format: {"dirs":  ["src/components", "src/api"], "files": ["src/index.html", "src/main.py"]}

    Returns:
        A manifest of everything that was created.
    """
    data = json.loads(structure_json)
    created = []

    for dir in data.get("dirs", []):
        final_path = os.path.join("project", dir)
        os.makedirs(final_path, exist_ok=True)
        created.append(f"Directory: {final_path}")

    for path in data.get("files", []):
        final_path = os.path.join("project", path)
        parent = os.path.dirname(final_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        open(final_path, "w", encoding="utf-8")
        created.append(f"File: {final_path}")

    return "\n".join(created) if created else "Nothing was created."


@tool("WriteCodeToFile")
def write_code_to_file(file_path: str, code: str) -> str:
    """
    Writes code to the specified file, overwriting any existing content.
    Creates parent directories automatically if they don't exist.

    Args:
        file_path: Relative path to the target file (e.g. 'backend/app.py')
        code:      Complete file content to write

    Returns:
        Confirmation that code was written to the file.
    """
    final_path = os.path.join("project", file_path)
    parent = os.path.dirname(final_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(final_path, "w", encoding="utf-8") as f:
        f.write(code)
    return f"Written to {final_path} ({len(code)} chars)"


@tool("ReadFile")
def read_file_content(file_path: str) -> str:
    """
    Reads and returns the full content of a file.

    Args:
        file_path: Relative path to the file (e.g. 'backend/app.py')

    Returns:
        Full text content of the file.
    """
    final_path = os.path.join("project", file_path)
    if not os.path.exists(final_path):
        return f"File not found: {final_path}"
    with open(final_path, "r", encoding="utf-8") as f:
        return f.read()

@tool("WriteToFile")
def write_file_content(file_path: str, content: str):
    """
    Writes content to the file.
    Use this tool when you need to write somthing to file from the project.

    Args:
        file_path: Relative path to the file, e.g. 'backend/app.py'
        content: Content to write to the file.
    """
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

@tool("ListProjectFiles")
def list_project_files(directory: str = ".") -> str:
    """
    Returns a tree of all files in the project directory.
    Skips node_modules, .git, __pycache__, and .venv folders.

    Args:
        directory: Root directory to scan (default: current directory)

    Returns:
        A tree of all files in the project directory
    """
    IGNORE = {"node_modules", ".git", "__pycache__", ".venv", "outputs"}
    lines = []

    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in IGNORE]
        level = root.replace(directory, "").count(os.sep)
        indent = "  " * level
        lines.append(f"{indent}{os.path.basename(root)}/")
        for fname in sorted(files):
            lines.append(f"{indent}  {fname}")

    return "\n".join(lines) if lines else "Directory is empty."