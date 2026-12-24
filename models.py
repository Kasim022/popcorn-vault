from dataclasses import dataclass, field, asdict, fields
from datetime import datetime
from config import TMDB_IMAGE_BASE

STATUS_NONE = "none"
STATUS_WATCHLIST = "watchlist"
STATUS_WATCHED = "watched"


@dataclass
class Title:
    tmdb_id: int
    media_type: str                  # "movie" or "tv"
    title: str
    year: str = ""
    genres: list[str] = field(default_factory=list)
    overview: str = ""
    poster_path: str | None = None
    vote_average: float = 0.0
    status: str = STATUS_NONE
    is_favourite: bool = False
    added_at: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds")
    )

    @property
    def key(self) -> str:
        return f"{self.media_type}:{self.tmdb_id}"

    @property
    def is_watched(self) -> bool:
        return self.status == STATUS_WATCHED

    @property
    def has_rating(self) -> bool:
        return self.vote_average > 0

    def poster_url(self, size: str = "w342") -> str | None:
        if self.poster_path is None:
            return None
        return f"{TMDB_IMAGE_BASE}{size}{self.poster_path}"

    def toggle_favourite(self) -> None:
        self.is_favourite = not self.is_favourite

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Title":
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known})


@dataclass
class CastMember:
    name: str
    character: str = ""
    profile_path: str | None = None

    def photo_url(self, size: str = "w185") -> str | None:
        if self.profile_path is None:
            return None
        return f"{TMDB_IMAGE_BASE}{size}{self.profile_path}"


@dataclass
class Review:
    author: str
    content: str
    rating: float | None = None


@dataclass
class Details:
    title: Title
    tagline: str = ""
    runtime: int | None = None          # minutes (movies only)
    seasons: int | None = None          # number of seasons (TV only)
    backdrop_path: str | None = None
    cast: list[CastMember] = field(default_factory=list)
    reviews: list[Review] = field(default_factory=list)

    def backdrop_url(self, size: str = "w780") -> str | None:
        if self.backdrop_path is None:
            return None
        return f"{TMDB_IMAGE_BASE}{size}{self.backdrop_path}"


if __name__ == "__main__":
    t = Title(tmdb_id=27205, media_type="movie", title="Inception", year="2010")
    print(t)
    print(t.key)
    d = t.to_dict()
    print(Title.from_dict(d) == t)   # should print True

    t.toggle_favourite()
    print(t.is_favourite)            # should print True

    print(t.is_watched)              # False (new titles aren't in any list yet)
    t.status = STATUS_WATCHED
    print(t.is_watched)              # True

    print(t.has_rating)              # False (no rating set)
    t.vote_average = 8.4
    print(t.has_rating)              # True

    print(t.poster_url())            # None (no poster set)
    t.poster_path = "/abc.jpg"
    print(t.poster_url())            # https://image.tmdb.org/t/p/w342/abc.jpg
    print(t.poster_url("w500"))      # same link but with w500