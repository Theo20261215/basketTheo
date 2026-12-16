"""Modèle normalisé, indépendant de la source."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Equipe:
    nom: str
    abbr: str
    logo: Optional[str] = None
    score: Optional[int] = None
    nom_court: Optional[str] = None  # ex. "Pacers"


@dataclass
class Match:
    id: str
    date: str  # ISO 8601 UTC, ex. 2026-12-15T00:00Z
    etat: str  # "avant" | "en_cours" | "termine"
    statut: str  # libellé source (ex. "Q3 4:12", "Final")
    domicile: Equipe
    exterieur: Equipe
    vainqueur: Optional[str] = None  # "domicile" | "exterieur" | None
    lieu: Optional[str] = None
    tournoi: Optional[str] = None  # None | "playoffs" | "cup" | "finales"
    note: Optional[str] = None


@dataclass
class Serie:
    equipe_haute: Equipe
    equipe_basse: Equipe
    victoires_haute: int
    victoires_basse: int
    resume: str
    matchs: list[Match] = field(default_factory=list)


@dataclass
class Tournoi:
    cle: str  # "playoffs" | "cup" | "finales"
    titre: str
    series: list[Serie] = field(default_factory=list)  # playoffs / finales
    matchs: list[Match] = field(default_factory=list)  # cup


def to_dict(obj):
    return asdict(obj)
