"""Een vaste tip per genre."""
from ..texts import GENRE_TIPS
from .common import tip


def check_genre_tip(ctx):
    """Een tip die bij het genre past (niet meetbaar, wel nuttig)."""
    genre, name = ctx.genre, ctx.name
    tips = []
    title, text, fix = GENRE_TIPS[genre]
    tips.append(tip("info", f"Tip voor {name}", title, text, fix))
    return tips
