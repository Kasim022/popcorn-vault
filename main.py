import flet as ft
from pathlib import Path
from config import APP_NAME, BG
from ui.sidebar import build_sidebar
from ui.pages import PAGES
from tmdb import TMDBClient
from app_state import AppState
from storage import load_library
from token_store import load_token


def load_dev_token():
    path = Path("tmdb_token.txt")
    if path.exists():
        return path.read_text().strip()
    return None
 
def main(page: ft.Page):

    # Window setup
    page.title = APP_NAME
    page.window.width = 1100
    page.window.height = 700
    page.window.min_width = 800
    page.window.min_height = 500
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 0

    # App state (TMDB client, search results, later the library)
    token = load_token()
    state = AppState(
        tmdb=TMDBClient(token) if token else None,
        library=load_library(),
        )

    # Main area (right): starts on the Home page
    main_area = ft.Container(
        expand=True,
        padding=30,
        content=PAGES["home"](state),
    )

    # Swap the page when a sidebar button is clicked
    def on_page_change(key):
        main_area.content = PAGES[key](state)
        page.update()

    # Sidebar
    sidebar = build_sidebar(on_page_change)

    # Side by side
    page.add(
        ft.Row(
            controls=[sidebar, main_area],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")