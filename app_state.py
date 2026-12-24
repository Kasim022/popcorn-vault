from dataclasses import dataclass, field
from datetime import datetime
from tmdb import TMDBClient
from models import Title, STATUS_NONE
from storage import save_library


@dataclass
class AppState:
    tmdb: TMDBClient | None = None
    library: list[Title] = field(default_factory=list)
    search_query: str = ""
    search_results: list[Title] = field(default_factory=list)
    browse_mode: str = "trending"
    browse_cache: dict[str, list[Title]] = field(default_factory=dict)

    # ---------- Library helpers ----------

    def find(self, key: str) -> Title | None:
        for t in self.library:
            if t.key == key:
                return t
        return None

    def use_saved(self, titles: list[Title]) -> list[Title]:
        merged = []
        for fresh in titles:
            saved = self.find(fresh.key)
            if saved is None:
                merged.append(fresh)
            else:
                # Keep your status/favourite, but refresh TMDB's info
                saved.title = fresh.title
                saved.year = fresh.year
                saved.poster_path = fresh.poster_path
                saved.vote_average = fresh.vote_average
                if fresh.overview:
                    saved.overview = fresh.overview
                merged.append(saved)
        return merged

    def update_library(self, title: Title) -> None:
        keep = title.status != STATUS_NONE or title.is_favourite
        saved = self.find(title.key)

        if keep and saved is None:
            title.added_at = datetime.now().isoformat(timespec="seconds")
            self.library.append(title)
        elif not keep and saved is not None:
            self.library = [t for t in self.library if t.key != title.key]

        save_library(self.library)

    def clear_library(self) -> None:
        for t in self.library:
            t.status = STATUS_NONE
            t.is_favourite = False
        self.library = []
        save_library(self.library)

    # ---------- TMDB token ----------

    def set_token(self, token: str | None) -> None:
        self.tmdb = TMDBClient(token) if token else None
        self.browse_cache = {}