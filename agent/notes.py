from pathlib import Path

NOTES_FILE = Path(__file__).resolve().parent / "notes.md"


def save_note(note):
    # Add one short note at the end of the file
    with NOTES_FILE.open("a") as file:
        file.write(f"- {note.strip()}\n")
    return "Note saved"


def read_notes():
    # Give back all the notes
    if not NOTES_FILE.exists():
        return "[no notes yet]"
    return NOTES_FILE.read_text()
