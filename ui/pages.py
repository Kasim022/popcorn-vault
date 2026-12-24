import webbrowser
import flet as ft
from models import STATUS_WATCHLIST
from tmdb import TMDBClient, TMDBError
from token_store import save_token, delete_token
from ui.cards import build_card_grid
from ui.details import open_details
import os
from config import APP_NAME, APP_VERSION, ACCENT, TEXT, TEXT_MUTED, CARD_BG, DATA_DIR, GITHUB_URL
from storage import export_library


# ---------- Reusable pieces ----------

def page_header(title, subtitle):
    return ft.Column(
        spacing=4,
        controls=[
            ft.Text(title, size=28, weight=ft.FontWeight.BOLD, color=TEXT),
            ft.Text(subtitle, color=TEXT_MUTED),
        ],
    )


def empty_state(icon, message):
    return ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(icon, size=48, color=TEXT_MUTED),
                ft.Text(message, color=TEXT_MUTED),
            ],
        ),
    )


def loading(message="Searching..."):
    return ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.ProgressRing(color=ACCENT),
                ft.Text(message, color=TEXT_MUTED),
            ],
        ),
    )


# ---------- Browse ----------

BROWSE_MODES = [
    ("trending", "Trending"),
    ("movie", "Popular Movies"),
    ("tv", "Popular TV"),
]

TMDB_API_URL = "https://www.themoviedb.org/settings/api"


def fetch_browse(state, mode):
    if mode not in state.browse_cache:
        if mode == "trending":
            state.browse_cache[mode] = state.use_saved(state.tmdb.trending())
        else:
            state.browse_cache[mode] = state.use_saved(state.tmdb.popular(mode))
    return state.use_saved(state.browse_cache[mode])


# ---------- Home ----------

def build_home_page(state):

    # ---------- Building the results area ----------

    def on_card_click(title, redraw_card):
        def on_change(t):
            state.update_library(t)
            redraw_card()
        open_details(results.page, state.tmdb, title, on_change)

    def card_grid_view(titles):
        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=[build_card_grid(titles, on_card_click, state.update_library)],
        )

    def browse_view(mode):
        if state.tmdb is None:
            return empty_state(ft.Icons.KEY_OFF, "Add your TMDB token in Settings to browse")
        try:
            titles = fetch_browse(state, mode)
        except TMDBError as err:
            return empty_state(ft.Icons.ERROR_OUTLINE, str(err))
        return card_grid_view(titles)

    def search_view():
        if state.search_results:
            return card_grid_view(state.use_saved(state.search_results))
        return empty_state(ft.Icons.SEARCH_OFF, f'No results for "{state.search_query}"')

    def show(control):
        results.content = control
        results.update()

    # ---------- Browse pills ----------

    chips = {}

    def refresh_chips():
        active = None if state.search_query else state.browse_mode
        for mode, chip in chips.items():
            selected = mode == active
            chip.bgcolor = ACCENT if selected else CARD_BG
            chip.content.color = "#000000" if selected else TEXT_MUTED

    def select_mode(mode):
        state.browse_mode = mode
        state.search_query = ""
        state.search_results = []
        search.value = ""
        refresh_chips()
        chip_row.update()
        search.update()
        show(loading("Loading..."))
        show(browse_view(mode))

    for mode, label in BROWSE_MODES:
        chips[mode] = ft.Container(
            padding=ft.Padding(left=14, top=6, right=14, bottom=6),
            border_radius=20,
            content=ft.Text(label, size=13),
            on_click=lambda e, m=mode: select_mode(m),
        )

    chip_row = ft.Row(spacing=8, controls=list(chips.values()))
    refresh_chips()

    # ---------- Search ----------

    def do_search(e):
        query = search.value.strip()

        if not query:
            # Empty search box + Enter = go back to browsing
            state.search_query = ""
            state.search_results = []
            refresh_chips()
            chip_row.update()
            show(browse_view(state.browse_mode))
            return

        if state.tmdb is None:
            show(empty_state(ft.Icons.KEY_OFF, "Add your TMDB token in Settings to search"))
            return

        show(loading())

        try:
            titles = state.use_saved(state.tmdb.search(query))
        except TMDBError as err:
            show(empty_state(ft.Icons.ERROR_OUTLINE, str(err)))
            return

        state.search_query = query
        state.search_results = titles
        refresh_chips()
        chip_row.update()
        show(search_view())

    search = ft.TextField(
        hint_text="Search movies and shows...",
        prefix_icon=ft.Icons.SEARCH,
        bgcolor=CARD_BG,
        width=600,
        value=state.search_query,
        on_submit=do_search,
        border={
            ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                border_radius=12,
                side=ft.BorderSide(width=0, color=ft.Colors.TRANSPARENT),
            ),
            ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                border_radius=12,
                side=ft.BorderSide(width=2, color=ACCENT),
            ),
        },
    )

    # ---------- What to show first ----------

    if state.search_query:
        start = search_view()
    else:
        start = browse_view(state.browse_mode)

    results = ft.Container(expand=True, content=start)

    return ft.Column(
        expand=True,
        spacing=16,
        controls=[
            page_header("Home", "Discover movies and shows"),
            search,
            chip_row,
            results,
        ],
    )


# ---------- Watchlist / Watched / Favourites ----------

def build_list_page(state, title, subtitle, matches, empty_icon, empty_message):
    body = ft.Container(expand=True)

    def make_body():
        titles = [t for t in state.library if matches(t)]
        titles.sort(key=lambda t: t.added_at, reverse=True)
        if not titles:
            return empty_state(empty_icon, empty_message)
        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=[build_card_grid(titles, on_card_click, on_change)],
        )

    def on_change(t):
        state.update_library(t)
        body.content = make_body()
        body.update()

    def on_card_click(t, redraw_card):
        open_details(body.page, state.tmdb, t, on_change)

    body.content = make_body()

    return ft.Column(
        expand=True,
        spacing=20,
        controls=[page_header(title, subtitle), body],
    )


def build_watchlist_page(state):
    return build_list_page(
        state, "Watchlist", "Things you want to watch",
        lambda t: t.status == STATUS_WATCHLIST,
        ft.Icons.BOOKMARK_BORDER, "Your watchlist is empty",
    )


def build_watched_page(state):
    return build_list_page(
        state, "Watched", "Everything you've finished",
        lambda t: t.is_watched,
        ft.Icons.CHECK_CIRCLE_OUTLINE, "Nothing watched yet",
    )


def build_favourites_page(state):
    return build_list_page(
        state, "Favourites", "The ones you loved",
        lambda t: t.is_favourite,
        ft.Icons.FAVORITE_BORDER, "No favourites yet",
    )


# ---------- Settings ----------

def build_settings_page(state):

    # ---------- Your data ----------

    data_status = ft.Text(size=13)

    def show_data_status(message, ok=True):
        data_status.value = message
        data_status.color = ACCENT if ok else ft.Colors.RED_300
        data_status.update()

    def export(e):
        path = export_library(state.library)
        show_data_status(f"Exported {len(state.library)} titles to {path}")

    def open_folder(e):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(DATA_DIR)

    def do_clear(e):
        state.clear_library()
        page_column.page.pop_dialog()
        show_data_status("Library cleared.")

    def confirm_clear(e):
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Clear your library?"),
            content=ft.Text(
                f"This removes all {len(state.library)} titles from your Watchlist, "
                "Watched and Favourites. It can't be undone, so export a backup first "
                "if you want to keep them."
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: page_column.page.pop_dialog()),
                ft.TextButton(
                    "Clear library",
                    on_click=do_clear,
                    style=ft.ButtonStyle(color=ft.Colors.RED_300),
                ),
            ],
        )
        page_column.page.show_dialog(dialog)

    data_section = ft.Column(
        spacing=8,
        controls=[
            ft.Text("Your data", size=16, weight=ft.FontWeight.BOLD, color=TEXT),
            ft.Text(
                "Your lists are saved in a single file on this PC. Export a backup "
                "or open the folder to copy it somewhere safe.",
                color=TEXT_MUTED,
            ),
            ft.Row(
                spacing=10,
                wrap=True,
                controls=[
                    ft.OutlinedButton("Export backup", icon=ft.Icons.DOWNLOAD, on_click=export),
                    ft.OutlinedButton("Open data folder", icon=ft.Icons.FOLDER_OPEN, on_click=open_folder),
                    ft.TextButton(
                        "Clear library",
                        icon=ft.Icons.DELETE_OUTLINE,
                        on_click=confirm_clear,
                        style=ft.ButtonStyle(color=ft.Colors.RED_300),
                    ),
                ],
            ),
            data_status,
        ],
    )

    # ---------- Token status ----------

    key_info = ft.Text(size=14)
    status = ft.Text(size=13)

    def refresh_key_info():
        if state.tmdb:
            key_info.value = "A TMDB token is saved on this PC."
            key_info.color = ft.Colors.GREEN_400
        else:
            key_info.value = "No token saved yet. Follow the steps below to get a free one."
            key_info.color = TEXT_MUTED
            

    def show_status(message, ok):
        status.value = message
        status.color = ACCENT if ok else ft.Colors.RED_300
        status.update()

    # ---------- Saving / removing ----------

    key_field = ft.TextField(
        label="TMDB API Read Access Token",
        hint_text="Paste your token here",
        password=True,
        can_reveal_password=True,
        width=500,
    )

    def save_key(e):
        token = key_field.value.strip()
        if not token:
            show_status("Paste your token first.", False)
            return

        show_status("Checking your token with TMDB...", True)
        try:
            TMDBClient(token).check()
        except TMDBError as err:
            show_status(str(err), False)
            return

        save_token(token)
        state.set_token(token)
        key_field.value = ""
        refresh_key_info()
        show_status("Token saved. You're ready to search!", True)
        page_column.update()

    def remove_key(e):
        delete_token()
        state.set_token(None)
        refresh_key_info()
        show_status("Token removed from this PC.", True)
        page_column.update()

    buttons = ft.Row(
        spacing=10,
        controls=[
            ft.FilledButton(
                "Save token",
                on_click=save_key,
                style=ft.ButtonStyle(bgcolor=ACCENT, color="#000000"),
            ),
            ft.TextButton(
                "Remove token",
                on_click=remove_key,
                style=ft.ButtonStyle(color=TEXT_MUTED),
            ),
        ],
    )

    # ---------- How to get a key ----------

    steps = [
        "1. Create a free account at themoviedb.org and verify your email",
        "2. Go to Settings → API and request a Developer key (personal use)",
        "3. Copy the long 'API Read Access Token' (it starts with eyJ...)",
        "4. Paste it above and click Save token",
    ]

    how_to = ft.Column(
        spacing=6,
        controls=[
            ft.Text("How to get a free TMDB token", size=16,
                    weight=ft.FontWeight.BOLD, color=TEXT),
            *[ft.Text(s, color=TEXT_MUTED) for s in steps],
            ft.TextButton(
                "Open TMDB API settings",
                icon=ft.Icons.OPEN_IN_NEW,
                on_click=lambda e: webbrowser.open(TMDB_API_URL),
                style=ft.ButtonStyle(color=ACCENT),
            ),
        ],
    )

    refresh_key_info()

    page_column = ft.Column(
        expand=True,
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header("Settings", "Your TMDB token and app info"),
            key_info,
            key_field,
            buttons,
            status,
            ft.Divider(color=CARD_BG),
            how_to,
            ft.Divider(color=CARD_BG),
            data_section,
            ft.Divider(color=CARD_BG),
            ft.Text("About", size=20, weight=ft.FontWeight.BOLD, color=TEXT),
            ft.Text(f"{APP_NAME} v{APP_VERSION}", color=TEXT_MUTED),
            ft.Text(
                "Your lists are stored only on this PC. No accounts, no tracking, no ads.",
                color=TEXT_MUTED,
            ),
            ft.TextButton(
                "View source on GitHub",
                icon=ft.Icons.CODE,
                on_click=lambda e: webbrowser.open(GITHUB_URL),
                style=ft.ButtonStyle(color=ACCENT),
            ),
            ft.Row(
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Image(src="tmdb_logo.svg", width=100),
                    ft.Text(
                        "This product uses the TMDB API but is not endorsed or certified by TMDB.",
                        size=12,
                        color=TEXT_MUTED,
                        expand=True,
                    ),
                ],
            ),
        ],
    )
    return page_column
            
# ---------- Lookup table ----------

PAGES = {
    "home": build_home_page,
    "watchlist": build_watchlist_page,
    "watched": build_watched_page,
    "favourites": build_favourites_page,
    "settings": build_settings_page,
}