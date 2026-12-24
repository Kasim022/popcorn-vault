import json
from datetime import date
from pathlib import Path
from config import DATA_DIR, DATA_FILE
from models import Title

LIBRARY_VERSION = 1


def _write(path: Path, titles: list[Title]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "version": LIBRARY_VERSION,
        "titles": [t.to_dict() for t in titles],
    }
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def save_library(titles: list[Title]) -> None:
    _write(DATA_FILE, titles)

def export_library(titles: list[Title]) -> Path:
    path = Path.home() / "Downloads" / f"PopcornVault-backup-{date.today()}.json"
    _write(path, titles)
    return path


def load_library() -> list[Title]:
    if not DATA_FILE.exists():
        return []

    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # File is corrupted, so keep a copy instead of overwriting it later
        DATA_FILE.rename(DATA_DIR / "library.broken.json")
        return []

    return [Title.from_dict(d) for d in data.get("titles", [])]


if __name__ == "__main__":
    test = [
        Title(tmdb_id=27205, media_type="movie", title="Inception", year="2010",
              status="watched", is_favourite=True),
        Title(tmdb_id=1396, media_type="tv", title="Breaking Bad", year="2008",
              status="watchlist"),
    ]
    save_library(test)
    print("Saved to:", DATA_FILE)

    loaded = load_library()
    print("Same as before:", loaded == test)
    for t in loaded:
        print(" ", t.key, "|", t.status, "| favourite:", t.is_favourite)