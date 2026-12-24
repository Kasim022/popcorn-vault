import flet as ft
from config import CARD_BG, ACCENT, TEXT, TEXT_MUTED, HOVER_BG
from models import Details, CastMember, Review
from tmdb import TMDBError
from ui.cards import build_poster, build_actions

DIALOG_WIDTH = 820
DIALOG_HEIGHT = 560


# ---------- Opening the panel ----------

def open_details(page, tmdb, title, on_change=None):
    dialog = ft.AlertDialog(
        bgcolor=CARD_BG,
        content_padding=0,
        content=ft.Container(
            width=DIALOG_WIDTH,
            height=200,
            alignment=ft.Alignment.CENTER,
            content=ft.ProgressRing(color=ACCENT),
        ),
    )
    page.show_dialog(dialog)

    try:
        details = tmdb.get_details(title)
    except TMDBError as err:
        dialog.content = ft.Container(
            width=DIALOG_WIDTH,
            padding=30,
            content=ft.Text(str(err), color=TEXT_MUTED),
        )
        dialog.update()
        return

    dialog.content = build_details_view(details, on_close=lambda e: page.pop_dialog(), on_change=on_change)
    dialog.update()


# ---------- Small pieces ----------

def section_title(text):
    return ft.Text(text, size=18, weight=ft.FontWeight.BOLD, color=TEXT)


def genre_chip(name):
    return ft.Container(
        padding=ft.Padding(left=10, top=4, right=10, bottom=4),
        border_radius=20,
        bgcolor=HOVER_BG,
        content=ft.Text(name, size=12, color=TEXT),
    )


def cast_card(member: CastMember):
    url = member.photo_url()
    placeholder = ft.Icon(ft.Icons.PERSON, size=36, color=TEXT_MUTED)
    if url is None:
        photo = placeholder
    else:
        photo = ft.Image(src=url, width=72, height=72, fit=ft.BoxFit.COVER, error_content=placeholder)

    return ft.Container(
        width=90,
        content=ft.Column(
            spacing=4,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=72,
                    height=72,
                    border_radius=36,
                    bgcolor=HOVER_BG,
                    clip_behavior=ft.ClipBehavior.HARD_EDGE,
                    alignment=ft.Alignment.CENTER,
                    content=photo,
                ),
                ft.Text(member.name, size=12, color=TEXT, text_align=ft.TextAlign.CENTER,
                        max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(member.character, size=11, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
            ],
        ),
    )


def review_card(review: Review):
    body = ft.Text(review.content, size=13, color=TEXT_MUTED, max_lines=4,
                   overflow=ft.TextOverflow.ELLIPSIS)

    header_bits = [ft.Text(review.author, weight=ft.FontWeight.BOLD, color=TEXT)]
    if review.rating is not None:
        header_bits += [
            ft.Icon(ft.Icons.STAR, size=14, color=ACCENT),
            ft.Text(f"{review.rating:.0f}/10", size=12, color=TEXT_MUTED),
        ]

    controls = [ft.Row(spacing=6, controls=header_bits), body]

    if len(review.content) > 300:
        toggle = ft.TextButton("Read more", style=ft.ButtonStyle(color=ACCENT))

        def flip(e):
            if body.max_lines is None:
                body.max_lines = 4
                toggle.content = "Read more"
            else:
                body.max_lines = None
                toggle.content = "Show less"
            card.update()

        toggle.on_click = flip
        controls.append(toggle)

    card = ft.Container(
        padding=14,
        border_radius=10,
        bgcolor=HOVER_BG,
        content=ft.Column(spacing=6, controls=controls),
    )
    return card


# ---------- The full panel ----------

def build_details_view(details: Details, on_close, on_change=None):
    t = details.title

    # Backdrop with a close button on top
    backdrop_src = details.backdrop_url()
    if backdrop_src:
        backdrop = ft.Image(src=backdrop_src, width=DIALOG_WIDTH, height=260, fit=ft.BoxFit.COVER)
    else:
        backdrop = ft.Container(width=DIALOG_WIDTH, height=80, bgcolor=HOVER_BG)

    header = ft.Stack(
        controls=[
            backdrop,
            ft.Container(
                top=10,
                right=10,
                content=ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    icon_color=TEXT,
                    bgcolor="#99000000",
                    tooltip="Close",
                    on_click=on_close,
                ),
            ),
        ],
    )

    # Quick facts line: year • Movie/TV • runtime or seasons
    facts = [t.year or "—", "Movie" if t.media_type == "movie" else "TV Show"]
    if details.runtime:
        facts.append(f"{details.runtime // 60}h {details.runtime % 60}m")
    if details.seasons:
        facts.append(f"{details.seasons} season{'s' if details.seasons != 1 else ''}")

    info_controls = [ft.Text(t.title, size=26, weight=ft.FontWeight.BOLD, color=TEXT)]
    if details.tagline:
        info_controls.append(ft.Text(details.tagline, italic=True, color=TEXT_MUTED))
    info_controls += [
                ft.Row(
            spacing=6,
            controls=[
                ft.Text("  •  ".join(facts), color=TEXT_MUTED),
                *(
                    [
                        ft.Icon(ft.Icons.STAR, size=16, color=ACCENT),
                        ft.Text(f"{t.vote_average:.1f}", color=TEXT),
                    ]
                    if t.has_rating
                    else [ft.Text("No rating yet", color=TEXT_MUTED)]
                ),
            ],
        ),

        ft.Row(wrap=True, spacing=6, run_spacing=6, controls=[genre_chip(g) for g in t.genres]),
        ft.Text(t.overview or "No summary available.", size=14, color=TEXT),
        build_actions(t, icon_size=22, on_change=on_change),
    ]

    top = ft.Row(
        spacing=20,
        vertical_alignment=ft.CrossAxisAlignment.START,
        controls=[
            ft.Container(
                border_radius=10,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
                content=build_poster(t, width=150, height=225),
            ),
            ft.Column(spacing=10, expand=True, controls=info_controls),
        ],
    )

    # Cast
    if details.cast:
        cast_section = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8,
                              controls=[cast_card(c) for c in details.cast])
    else:
        cast_section = ft.Text("No cast information.", color=TEXT_MUTED)

    # Reviews
    if details.reviews:
        review_section = ft.Column(spacing=10, controls=[review_card(r) for r in details.reviews])
    else:
        review_section = ft.Text("No reviews yet.", color=TEXT_MUTED)

    body = ft.Container(
        padding=24,
        content=ft.Column(
            spacing=18,
            controls=[
                top,
                section_title("Cast"),
                cast_section,
                section_title("Reviews"),
                review_section,
            ],
        ),
    )

    return ft.Container(
        width=DIALOG_WIDTH,
        height=DIALOG_HEIGHT,
        content=ft.Column(spacing=0, scroll=ft.ScrollMode.AUTO, controls=[header, body]),
    )