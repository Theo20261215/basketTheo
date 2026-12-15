# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## État du dépôt

Le dépôt ne contient pour l'instant que `SPEC.md` (spécification en français) — **aucun code, aucun
`pyproject.toml`, aucun test**. Il n'y a donc pas encore de commandes de build/lint/test : les
créer en suivant l'arborescence et les étapes de `SPEC.md` (§5 et §6), puis mettre ce fichier à jour.
`SPEC.md` fait foi pour le périmètre ; ne pas élargir (APK, comptes, notifications, autres
compétitions que la NBA sont hors périmètre, §8).

`basketTheo/` est un sous-dossier du monorepo `trinity/` mais **n'a aucun rapport** avec lui : le
`CLAUDE.md` parent (Spring Boot / React, ENSIMAG) ne s'applique pas ici.

## Architecture cible

Dashboard NBA en une seule page HTML en français (mobile d'abord, thème clair/sombre selon le
système) : prochains matchs, derniers scores (2–3 derniers jours, matchs en cours signalés),
tournois (playoffs, NBA Cup, finales ; message d'état vide hors saison).

Les navigateurs ne peuvent pas appeler les endpoints NBA (CORS), d'où un pipeline en deux temps :

```
Sources (cdn.nba.com / ESPN) → src/basket_theo/fetch_data.py → web/data/data.json → web/index.html + app.js
```

- **Python** (`src/basket_theo/`) : `sources/` (un module par source : `nba_cdn.py`, secours
  `espn.py`) → `mappers.py` (brut → modèle) → `models.py` (`Match`, `Serie`, `Tournoi`) → écriture
  de `data.json`. Les sources sont non officielles : en cas d'échec, journaliser et **conserver le
  dernier `data.json` valide**.
- **Front** (`web/`) : HTML/CSS/JS sans framework ni dépendance. L'accès aux données est isolé dans
  un seul module JS pour pouvoir changer de source sans toucher à l'affichage. Gérer les états
  chargement / erreur / données absentes / données périmées, afficher la date de dernière mise à
  jour, formater en `fr-FR` avec les heures converties dans le fuseau du visiteur.
- **Tests** : `pytest` sur les mappers, à partir de réponses réelles figées dans `fixtures/`.
- Bibliothèques Python en pur Python autant que possible (`httpx` ou `requests`, `pytest`).
- Service local prévu : `python -m http.server` (ou petit serveur Python qui rafraîchit
  `data.json`) ; le README final doit contenir le guide d'accès depuis smartphone (SPEC §7).

## Contraintes

- Données NBA : usage personnel uniquement, pas de redistribution publique (SPEC §9).
- Accessibilité de base : contrastes, tableaux sémantiques.
- Toute l'UI et les textes en français.
