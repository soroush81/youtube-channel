"""Central colour palette for every scene generator (owner, 2026-12-19: "Create a centralized reusable configuration
such as color_palette.py. Do not define random colors independently in every scene.").

Single source of truth stays config/palette.yaml (also used by modules/style.brand); this module gives Python names.
    from modules.color_palette import C, CAST_COLOURS
    C.soft_cream, C.deep_lavender, C.golden_yellow ...
"""
from __future__ import annotations

from types import SimpleNamespace

from modules.style import CORE, PALETTE

C = SimpleNamespace(**CORE)
CAST_COLOURS = {who: CORE[name] for who, name in PALETTE["cast_colours"].items()}
MOODS = PALETTE["moods"]
SHORT_FILM = SimpleNamespace(**{k: v.lower() for k, v in PALETTE["short_film"].items()})     # muted story sub-palette (2026-12-30)

__all__ = ["C", "CAST_COLOURS", "MOODS", "SHORT_FILM"]
