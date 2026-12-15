"""Point d'entrée : python -m basket_theo.fetch_data"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .mappers import build_tournois, map_events
from .models import to_dict
from .sources import espn

log = logging.getLogger("basket_theo")
DEFAUT = Path(__file__).resolve().parents[2] / "web" / "data" / "data.json"


def build(events: list[dict], maintenant: datetime | None = None) -> dict:
    matchs = map_events(events)
    return {
        "genere_le": (maintenant or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "ESPN (non officielle)",
        "matchs": [to_dict(m) for m in matchs],
        "tournois": [to_dict(t) for t in build_tournois(matchs)],
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Génère data.json pour le dashboard NBA")
    p.add_argument("--sortie", type=Path, default=DEFAUT)
    p.add_argument("--passe", type=int, default=3, help="jours passés")
    p.add_argument("--futur", type=int, default=7, help="jours à venir")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    auj = date.today()
    try:
        events = espn.fetch_events(auj - timedelta(days=a.passe), auj + timedelta(days=a.futur))
    except Exception as exc:  # on garde le dernier data.json valide
        log.error("Échec de la récupération : %s", exc)
        log.warning("Dernier data.json conservé : %s", a.sortie)
        return 1
    data = build(events)
    a.sortie.parent.mkdir(parents=True, exist_ok=True)
    tmp = a.sortie.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(a.sortie)
    log.info("%d matchs écrits dans %s", len(data["matchs"]), a.sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
