from fnmatch import fnmatch
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SENSITIVE = [".env", ".env.*", "*.pem", "*.key", "id_rsa*", "id_ed25519*", ".ssh", ".aws", "credentials*"]
MAX_LINES = 200


def search(keyword, path):
    # Find the specific keyword in the file
    matches = []
    for number, line in enumerate(load_lines(path), start=1):
        if keyword.lower() in line.lower():
            matches.append(f"{number}: {line}")
    return "\n".join(matches)


def load_lines(path):
    # For sensitive files dont read
    full_path = (REPO / path).resolve()
    for part in full_path.parts:
        if any(fnmatch(part.lower(), pattern) for pattern in SENSITIVE):
            raise PermissionError(f"{path} is a sensitive file")

    # For files outside the repo, ask for user perm
    if not full_path.is_relative_to(REPO):
        answer = input(f"Allow the agent to read {full_path}? (y/n) ")
        if answer.strip().lower() != "y":
            raise PermissionError(f"The user did not allow {path}")

    # For other files, you can run
    return full_path.read_text(errors="replace").splitlines()


def read_file(path, start=1):
    lines = load_lines(path)
    start = max(start, 1)
    end = min(start + MAX_LINES - 1, len(lines))
    chunk = "\n".join(lines[start - 1:end])
    return f"[lines {start}-{end} of {len(lines)}]\n{chunk}"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Opens a text file and reads it. A large file is read in chunks of 200 lines. "
                "To read the next chunk, call it again with a higher start."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "path of the file, from the repo folder"},
                    "start": {"type": "integer", "description": "first line to read (default 1)"},
                },
                "required": ["path"],
            },
        },
    }
]
