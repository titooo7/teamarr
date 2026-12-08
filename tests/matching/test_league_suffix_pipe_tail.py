"""(fork #25) A team side ending in its league must not be swapped for the pipe tail.

Production, 2026-12-08: the Movistar guide (Dispatcharr source "spain movistar la
liga github") lists ``Jornada 6: Barcelona - Manchester City T26/27 · UEFA
Champions League`` with sub_title ``2026 | TP | ★7.6/10``. The EPG input joins
them with ``|``; team2's first pipe segment contains "UEFA Champions League", so
it was taken for a league prefix and replaced by ``2026 | TP |``. Every guide-only
channel group (no custom teams regex) failed with no_event_found.
"""

import pytest

from teamarr.consumers.matching.classifier import StreamCategory, classify_stream
from teamarr.services.detection_keywords import DetectionKeywordService
from teamarr.utilities.constants import GAME_SEPARATORS


@pytest.fixture
def dash_separator(monkeypatch):
    # Production adds " - " as a separator (fork #18, DB-only).
    monkeypatch.setattr(DetectionKeywordService, "_separators", [" - ", *GAME_SEPARATORS])


@pytest.mark.parametrize(
    "title",
    [
        "Jornada 6: Barcelona - Manchester City T26/27 · UEFA Champions League | 2026 | TP |",
        "Jornada 6: Barcelona - Manchester City T26/27 · UEFA Champions League | 2026 | TP",
        "Jornada 6: Villarreal - Sabah T26/27 · UEFA Champions League | 2026 | TP |",
    ],
)
def test_movistar_title_keeps_both_teams(dash_separator, title):
    c = classify_stream(title)
    assert c.category == StreamCategory.TEAM_VS_TEAM
    assert "2026" not in (c.team2 or "").split("|")[0]
    assert c.team2.startswith(("Manchester City", "Sabah"))


def test_league_prefix_is_still_stripped():
    c = classify_stream("NFL | Bills vs Broncos")
    assert c.team1 == "Bills"
    assert c.team2 == "Broncos"
