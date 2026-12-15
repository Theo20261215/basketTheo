"""Source ESPN (API publique non officielle). Un appel par jour."""
from __future__ import annotations

from datetime import date, timedelta

import requests

URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"


def fetch_day(jour: date, session: requests.Session | None = None) -> dict:
    s = session or requests
    r = s.get(URL, params={"dates": jour.strftime("%Y%m%d")}, timeout=20)
    r.raise_for_status()
    return r.json()


def fetch_events(debut: date, fin: date) -> list[dict]:
    """Événements bruts de debut à fin inclus. Une journée en échec est
    ignorée (mais l'échec total est remonté par l'appelant)."""
    events, erreurs, nb = [], [], 0
    with requests.Session() as s:
        jour = debut
        while jour <= fin:
            nb += 1
            try:
                events.extend(fetch_day(jour, s).get("events", []))
            except requests.RequestException as exc:
                erreurs.append(f"{jour}: {exc}")
            jour += timedelta(days=1)
    if erreurs and len(erreurs) == nb:
        raise RuntimeError("Toutes les requêtes ESPN ont échoué : " + "; ".join(erreurs))
    return events
