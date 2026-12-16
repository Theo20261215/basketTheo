# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## État du dépôt

Implémenté : `src/basket_theo/` (source ESPN, mappers, `fetch_data`), `web/` (page à 3 onglets),
`tests/test_mappers.py`, workflow `.github/workflows/publier.yml` (cron quotidien → GitHub Pages).
`SPEC.md` fait foi pour le périmètre (APK, comptes, notifications, autres compétitions hors
périmètre). Écart assumé avec la spec : seule la source **ESPN** est utilisée (`cdn.nba.com` répond
403, ne pas le contourner en imitant un navigateur).

Commandes (pas de venv ni pytest installés sur la machine de dev) :
```bash
export PYTHONPATH=src
python3 -m basket_theo.fetch_data            # génère web/data/data.json
python3 -m http.server 8000 --directory web  # http://localhost:8000
python3 -m pytest                            # si pytest est dispo
```
Remote : `git@github.com:Theo20261215/basketTheo.git`, branche `main` (Pages n'autorise le
déploiement que depuis la branche par défaut).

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
