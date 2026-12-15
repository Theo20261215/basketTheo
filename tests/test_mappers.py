import json
from pathlib import Path

from basket_theo.mappers import build_tournois, map_event, map_events

FIX = Path(__file__).resolve().parents[1] / "fixtures"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))["events"]


def test_match_termine():
    ms = map_events(load("espn_scoreboard_20261212.json"))
    m = next(x for x in ms if x.domicile.abbr == "MEM")
    assert m.etat == "termine"
    assert (m.domicile.score, m.exterieur.score) == (136, 103)
    assert m.vainqueur == "domicile"
    assert m.tournoi is None


def test_match_a_venir_sans_score():
    m = map_events(load("espn_scoreboard_20261216.json"))[0]
    assert m.etat == "avant"
    assert m.domicile.score is None and m.vainqueur is None


def _ev(season_type, headline, home_wins, away_wins):
    def team(ha, ab, w):
        return {"homeAway": ha, "winner": w, "score": "100", "team": {"abbreviation": ab, "displayName": ab}}
    return {
        "id": f"{ab_id}", "date": "2027-05-01T00:00Z", "season": {"type": season_type},
        "status": {"type": {"state": "post", "shortDetail": "Final"}},
        "competitions": [{"notes": [{"headline": headline}] if headline else [],
                          "competitors": [team("home", "AAA", home_wins), team("away", "BBB", away_wins)]}],
    }


ab_id = 1


def test_serie_playoffs_et_cup():
    global ab_id
    evs = []
    for i, hw in enumerate([True, True, False]):
        ab_id = i
        evs.append(_ev(3, "East 1st Round", hw, not hw))
    ab_id = 10
    evs.append(_ev(2, "Emirates NBA Cup - Semifinal", True, False))
    ms = map_events(evs)
    t = {x.cle: x for x in build_tournois(ms)}
    assert len(t["playoffs"].series) == 1
    s = t["playoffs"].series[0]
    assert (s.victoires_haute, s.victoires_basse) == (2, 1)
    assert s.resume == "AAA mène 2-1"
    assert len(t["cup"].matchs) == 1
    assert t["finales"].series == []


def test_event_invalide_ignore():
    assert map_event({"id": "1", "competitions": []}) is None
