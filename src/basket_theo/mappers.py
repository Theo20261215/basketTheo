"""ESPN brut -> modèle normalisé."""
from __future__ import annotations

from typing import Optional

from .models import Equipe, Match, Serie, Tournoi

ETATS = {"pre": "avant", "in": "en_cours", "post": "termine"}
TITRES = {"playoffs": "Playoffs", "cup": "NBA Cup", "finales": "Finales NBA"}


def _score(v) -> Optional[int]:
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _equipe(c: dict, etat: str) -> Equipe:
    t = c.get("team", {})
    return Equipe(
        nom=t.get("displayName") or t.get("name", "?"),
        abbr=t.get("abbreviation", "?"),
        logo=t.get("logo"),
        score=_score(c.get("score")) if etat != "avant" else None,
        nom_court=t.get("shortDisplayName") or t.get("name"),
    )


def _note(comp: dict) -> Optional[str]:
    for n in comp.get("notes") or []:
        if n.get("headline"):
            return n["headline"]
    return None


def _tournoi(event: dict, comp: dict) -> Optional[str]:
    note = (_note(comp) or "").lower()
    if "nba finals" in note:
        return "finales"
    if "cup" in note or "in-season" in note:
        return "cup"
    # ESPN : season.type 3 = playoffs (5 = play-in, non retenu comme série)
    if event.get("season", {}).get("type") == 3 or "playoff" in note:
        return "playoffs"
    return None


def map_event(event: dict) -> Optional[Match]:
    comp = (event.get("competitions") or [None])[0]
    if not comp:
        return None
    cs = {c.get("homeAway"): c for c in comp.get("competitors", [])}
    if "home" not in cs or "away" not in cs:
        return None
    st = event.get("status", {}).get("type", {})
    etat = ETATS.get(st.get("state"), "avant")
    dom, ext = _equipe(cs["home"], etat), _equipe(cs["away"], etat)
    vainqueur = None
    if etat == "termine":
        if cs["home"].get("winner"):
            vainqueur = "domicile"
        elif cs["away"].get("winner"):
            vainqueur = "exterieur"
    v = comp.get("venue") or {}
    ville = (v.get("address") or {}).get("city")
    lieu = ", ".join(x for x in (v.get("fullName"), ville) if x) or None
    return Match(
        id=str(event.get("id")),
        date=event.get("date", ""),
        etat=etat,
        statut=st.get("shortDetail") or st.get("description", ""),
        domicile=dom,
        exterieur=ext,
        vainqueur=vainqueur,
        lieu=lieu,
        tournoi=_tournoi(event, comp),
        note=_note(comp),
    )


def map_events(events: list[dict]) -> list[Match]:
    """Mappe, déduplique par id, trie par date."""
    vus: dict[str, Match] = {}
    for e in events:
        m = map_event(e)
        if m:
            vus[m.id] = m
    return sorted(vus.values(), key=lambda m: m.date)


def build_series(matchs: list[Match]) -> list[Serie]:
    groupes: dict[frozenset, list[Match]] = {}
    for m in matchs:
        groupes.setdefault(frozenset((m.domicile.abbr, m.exterieur.abbr)), []).append(m)
    series = []
    for ms in groupes.values():
        premier = ms[0]
        haute, basse = premier.domicile, premier.exterieur
        vh = vb = 0
        for m in ms:
            if m.vainqueur is None:
                continue
            gagnant = m.domicile if m.vainqueur == "domicile" else m.exterieur
            if gagnant.abbr == haute.abbr:
                vh += 1
            else:
                vb += 1
        if vh == vb:
            resume = f"Égalité {vh}-{vb}"
        else:
            tete, (a, b) = (haute, (vh, vb)) if vh > vb else (basse, (vb, vh))
            resume = f"{tete.abbr} mène {a}-{b}" if max(vh, vb) < 4 else f"{tete.abbr} remporte la série {a}-{b}"
        series.append(Serie(haute, basse, vh, vb, resume, ms))
    return series


def build_tournois(matchs: list[Match]) -> list[Tournoi]:
    res = []
    for cle in ("playoffs", "cup", "finales"):
        ms = [m for m in matchs if m.tournoi == cle]
        t = Tournoi(cle=cle, titre=TITRES[cle])
        if cle == "cup":
            t.matchs = ms
        else:
            t.series = build_series(ms)
        res.append(t)
    return res
