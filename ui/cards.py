import flet as ft
from config import CARD_BG, ACCENT, TEXT, TEXT_MUTED, HOVER_BG
from models import Title, STATUS_NONE, STATUS_WATCHLIST, STATUS_WATCHED

CARD_WIDTH = 170
POSTER_HEIGHT = 250


# ---------- Poster ----------

def poster_placeholder(width=CARD_WIDTH, height=POSTER_HEIGHT):
    return ft.Container(
        width=width,
        height=height,
        bgcolor=HOVER_BG,
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(ft.Icons.MOVIE_OUTLINED, size=40, color=TEXT_MUTED),
    )


def build_poster(title: Title, width=CARD_WIDTH, height=POSTER_HEIGHT):
    url = title.poster_url()
    if url is None:
        return poster_placeholder(width, height)
    return ft.Image(
        src=url,
        width=width,
        height=height,
        fit=ft.BoxFit.COVER,
        error_content=poster_placeholder(width, height),
    )

def media_badge(title: Title):
    label = "TV" if title.media_type == "tv" else "MOVIE"
    return ft.Container(
        top=8,
        left=8,
        padding=ft.Padding(left=8, top=3, right=8, bottom=3),
        border_radius=6,
        bgcolor="#CC000000",
        content=ft.Text(label, size=10, weight=ft.FontWeight.BOLD, color=ACCENT),
    )

# ---------- Watchlist / Watched / Favourite buttons ----------

def build_actions(title: Title, icon_size=18, on_change=None):
    watchlist_btn = ft.IconButton(icon_size=icon_size)
    watched_btn = ft.IconButton(icon_size=icon_size)
    heart_btn = ft.IconButton(icon_size=icon_size)

    def refresh_buttons():
        on_watchlist = title.status == STATUS_WATCHLIST
        watchlist_btn.icon = ft.Icons.BOOKMARK if on_watchlist else ft.Icons.BOOKMARK_BORDER
        watchlist_btn.icon_color = ACCENT if on_watchlist else TEXT_MUTED
        watchlist_btn.tooltip = "Remove from watchlist" if on_watchlist else "Add to watchlist"

        watched = title.is_watched
        watched_btn.icon = ft.Icons.CHECK_CIRCLE if watched else ft.Icons.CHECK_CIRCLE_OUTLINE
        watched_btn.icon_color = ACCENT if watched else TEXT_MUTED
        watched_btn.tooltip = "Remove from watched" if watched else "Mark as watched"

        fav = title.is_favourite
        heart_btn.icon = ft.Icons.FAVORITE if fav else ft.Icons.FAVORITE_BORDER
        heart_btn.icon_color = ACCENT if fav else TEXT_MUTED
        heart_btn.tooltip = "Remove from favourites" if fav else "Add to favourites"

    def changed():
        refresh_buttons()
        actions.update()
        if on_change:
            on_change(title)

    def set_status(new_status):
        if title.status == new_status:
            title.status = STATUS_NONE
        else:
            title.status = new_status
        changed()

    def toggle_heart(e):
        title.toggle_favourite()
        if title.is_favourite and title.status == STATUS_NONE:
            title.status = STATUS_WATCHED      # favouriting implies you've seen it
        changed()

    watchlist_btn.on_click = lambda e: set_status(STATUS_WATCHLIST)
    watched_btn.on_click = lambda e: set_status(STATUS_WATCHED)
    heart_btn.on_click = toggle_heart

    actions = ft.Row(
        spacing=0,
        controls=[watchlist_btn, watched_btn, heart_btn],
    )

    def redraw():                     
        refresh_buttons()
        actions.update()

    actions.data = redraw            
    refresh_buttons()
    return actions

# ---------- Card ----------

def build_card(title: Title, on_click=None, on_change=None):
    actions = build_actions(title, on_change=on_change)  
    actions.alignment = ft.MainAxisAlignment.END

    info = ft.Container(
        padding=ft.Padding(left=10, top=8, right=2, bottom=4),
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Text(
                    title.title,
                    size=14,
                    weight=ft.FontWeight.BOLD,
                    color=TEXT,
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
                ft.Row(
                    spacing=4,
                    controls=[
                        ft.Text(title.year or "—", size=12, color=TEXT_MUTED),
                        *(
                            [
                                ft.Icon(ft.Icons.STAR, size=14, color=ACCENT),
                                ft.Text(f"{title.vote_average:.1f}", size=12, color=TEXT_MUTED),
                            ]
                            if title.has_rating
                            else [ft.Text("No rating", size=12, color=TEXT_MUTED)]
                        ),
                    ],
                ),
                actions,
            ]
        )
    )

    return ft.Container(
        width=CARD_WIDTH,
        bgcolor=CARD_BG,
        border_radius=12,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
                on_click=(lambda e: on_click(title, actions.data)) if on_click else None,
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Stack(controls=[build_poster(title), media_badge(title)]),
                info,
            ],
        ),
    )

# ---------- Grid ----------

def build_card_grid(titles, on_click=None, on_change=None):
    return ft.Row(
        wrap=True,
        spacing=16,
        run_spacing=16,
        controls=[build_card(t, on_click, on_change) for t in titles],
    )