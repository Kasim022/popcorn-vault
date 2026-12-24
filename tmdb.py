import httpx
from config import TMDB_API_BASE
from models import Title, Details, CastMember, Review


class TMDBError(Exception):
    """Raised when something goes wrong talking to TMDB."""


class TMDBClient:
    def __init__(self, token: str):
        self.client = httpx.Client(
            base_url=TMDB_API_BASE,
            headers={
                "Authorization": f"Bearer {token}",
                "accept": "application/json",
            },
            timeout=10.0,
        )

    def get_details(self, title: Title) -> Details:
        data = self._get(
            f"/{title.media_type}/{title.tmdb_id}",
            params={"append_to_response": "credits,reviews"},
        )

        # Fill in what search results didn't include
        title.genres = [g["name"] for g in data.get("genres", [])]
        if not title.overview:
            title.overview = data.get("overview", "")

        cast = [
            CastMember(
                name=c.get("name", ""),
                character=c.get("character", ""),
                profile_path=c.get("profile_path"),
            )
            for c in data.get("credits", {}).get("cast", [])[:10]
        ]

        reviews = [
            Review(
                author=r.get("author", "Anonymous"),
                content=r.get("content", ""),
                rating=r.get("author_details", {}).get("rating"),
            )
            for r in data.get("reviews", {}).get("results", [])[:3]
        ]

        return Details(
            title=title,
            tagline=data.get("tagline", ""),
            runtime=data.get("runtime"),
            seasons=data.get("number_of_seasons"),
            backdrop_path=data.get("backdrop_path"),
            cast=cast,
            reviews=reviews,
        )

    # ---------- Internal helper ----------

    def _get(self, path: str, params: dict | None = None) -> dict:
        try:
            response = self.client.get(path, params=params)
        except httpx.RequestError as e:
            raise TMDBError("Couldn't reach TMDB. Check your internet connection.") from e

        if response.status_code == 401:
            raise TMDBError("Your TMDB token isn't valid. Check it in Settings.")
        if response.status_code != 200:
            raise TMDBError(f"TMDB returned an error ({response.status_code}).")

        return response.json()

    # ---------- Public methods ----------

    def search(self, query: str) -> list[Title]:
        data = self._get(
            "/search/multi",
            params={"query": query, "include_adult": "false"},
        )
        titles = []
        for item in data.get("results", []):
            if item.get("media_type") not in ("movie", "tv"):
                continue
            titles.append(self._to_title(item))
        return titles

    def trending(self) -> list[Title]:                          
        data = self._get("/trending/all/week")
        return [
            self._to_title(item)
            for item in data.get("results", [])
            if item.get("media_type") in ("movie", "tv")
        ]

    def popular(self, media_type: str) -> list[Title]:          
        data = self._get(f"/{media_type}/popular")
        titles = []
        for item in data.get("results", []):
            item["media_type"] = media_type
            titles.append(self._to_title(item))
        return titles

    def check(self) -> None:
        self._get("/authentication")

    # ---------- Converting TMDB data to Title ----------

    @staticmethod
    def _to_title(item: dict) -> Title:
        name = item.get("title") or item.get("name") or "Untitled"
        date = item.get("release_date") or item.get("first_air_date") or ""
        return Title(
            tmdb_id=item["id"],
            media_type=item["media_type"],
            title=name,
            year=date[:4],
            overview=item.get("overview", ""),
            poster_path=item.get("poster_path"),
            vote_average=round(item.get("vote_average", 0.0), 1),
        )


if __name__ == "__main__":
    from pathlib import Path

    token = Path("tmdb_token.txt").read_text().strip()
    tmdb = TMDBClient(token)

    results = tmdb.search("inception")
    details = tmdb.get_details(results[0])

    print("Title:   ", details.title.title, f"({details.title.year})")
    print("Tagline: ", details.tagline)
    print("Genres:  ", ", ".join(details.title.genres))
    print("Runtime: ", details.runtime, "mins")
    print("Backdrop:", details.backdrop_url())
    print("Cast:")
    for c in details.cast[:5]:
        print("  -", c.name, "as", c.character)
    print("Reviews: ", len(details.reviews))
    for r in details.reviews:
        print("  -", r.author, "|", r.rating, "|", r.content[:80], "...")