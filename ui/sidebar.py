import flet as ft
from config import APP_NAME, SIDEBAR_BG, ACCENT, TEXT_MUTED, HOVER_BG

NAV_ITEMS = [
    ("home", "Home", ft.Icons.HOME_OUTLINED),
    ("watchlist", "Watchlist", ft.Icons.BOOKMARK_BORDER),
    ("watched", "Watched", ft.Icons.CHECK_CIRCLE_OUTLINE),
    ("favourites", "Favourites", ft.Icons.FAVORITE_BORDER),
]
SETTINGS_ITEM = ("settings", "Settings", ft.Icons.SETTINGS_OUTLINED)


def build_sidebar(on_select):
    selected_key = "home"
    items = {}  # key -> (box, icon, text)

    def make_item(key, label, icon_name):
        icon = ft.Icon(icon_name, size=20)
        text = ft.Text(label, size=15)
        box = ft.Container(
            content=ft.Row(controls=[icon, text], spacing=12),
            padding=ft.Padding(left=14, top=10, right=14, bottom=10),
            border_radius=10,
            on_click=lambda e: select(key),
            on_hover=lambda e: hover(e, key),
        )
        items[key] = (box, icon, text)
        return box

    def refresh_styles():
        for key, (box, icon, text) in items.items():
            is_selected = key == selected_key
            box.bgcolor = ACCENT if is_selected else None
            colour = "#000000" if is_selected else TEXT_MUTED
            icon.color = colour
            text.color = colour

    def hover(e, key):
        if key == selected_key:
            return
        box, icon, text = items[key]
        is_hovering = e.data in (True, "true")
        box.bgcolor = HOVER_BG if is_hovering else None
        box.update()        

    def select(key):
        nonlocal selected_key
        selected_key = key
        refresh_styles()
        sidebar.update()
        on_select(key)

    sidebar = ft.Container(
        width=220,
        bgcolor=SIDEBAR_BG,
        padding=20,
        content=ft.Column(
            expand=True,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Image(src="icon.png", width=32, height=32),
                        ft.Text(APP_NAME, size=20, weight=ft.FontWeight.BOLD, color=ACCENT),
                    ],
                ),
                ft.Container(height=20),
                *[make_item(*item) for item in NAV_ITEMS],
                ft.Container(expand=True),
                make_item(*SETTINGS_ITEM),
            ],
        ),
    )

    refresh_styles()
    return sidebar