# SPEC — Dashboard NBA (page HTML)

## 1. Objectif

Une page web unique, en **français**, qui affiche sous forme de dashboard les
données de basketball NBA. Elle doit être lisible sur un smartphone Android
(navigateur) comme sur un ordinateur. **Pas d'APK** : seule la page HTML est
livrée.

## 2. Contenu du dashboard

1. **Prochains matchs** : tableau avec date, heure locale, équipes, lieu.
2. **Derniers scores** : matchs terminés des 2 à 3 derniers jours, avec score
   et vainqueur mis en évidence. Les matchs en cours sont signalés.
3. **Résultats des tournois majeurs** :
   - Playoffs (séries en cours, tableau)
   - NBA Cup (ex In-Season Tournament)
   - Finales NBA
   - Hors saison : message d'état vide explicite.

Textes, dates et heures en français (`fr-FR`), heures converties dans le fuseau
du visiteur. Affichage de la date de dernière mise à jour des données.

## 3. Architecture

Les navigateurs ne peuvent pas appeler directement les endpoints NBA (blocage
CORS). Les données sont donc récupérées côté Python, puis consommées par la
page.

```
Sources (NBA CDN / ESPN)  →  Script Python  →  data.json  →  index.html (JS)
```

- **Script Python** (`fetch_data.py`) : appelle les sources, normalise les
  données dans un modèle unique (`Match`, `Serie`, `Tournoi`), écrit
  `data/data.json`. Peut être relancé à la main ou par planification
  (cron / tâche planifiée).
- **Page statique** (`index.html` + CSS + JS sans framework) : lit
  `data.json` et construit les trois sections. Aucune dépendance côté client.
- **Service** : `python -m http.server`, ou un petit serveur Python qui sert la
  page et rafraîchit `data.json` à intervalle régulier.
- Le JS de la page isole l'accès aux données dans un seul module pour pouvoir
  changer de source sans toucher à l'affichage.

## 4. Sources de données

- Principale : endpoints JSON statiques `cdn.nba.com/static/json/...`
  (scoreboard du jour, calendrier de la saison). Sans clé.
- Secours : API publique non officielle d'ESPN.
- Alternative libre à évaluer : balldontlie (clé gratuite, limites à vérifier).
- Ces sources ne sont **pas officielles** : leur format peut changer. Le
  script journalise les erreurs et conserve le dernier `data.json` valide si un
  appel échoue.

## 5. Arborescence prévue

```
basketTheo/
├─ SPEC.md
├─ README.md              # lancement + guide d'accès depuis le smartphone
├─ pyproject.toml
├─ src/basket_theo/
│  ├─ sources/            # nba_cdn.py, espn.py
│  ├─ models.py           # structures normalisées
│  ├─ mappers.py          # brut → modèle
│  └─ fetch_data.py       # point d'entrée
├─ web/
│  ├─ index.html
│  ├─ style.css
│  ├─ app.js
│  └─ data/data.json     # généré
├─ fixtures/              # réponses réelles enregistrées
└─ tests/                 # pytest sur les mappers
```

## 4 bis. Contraintes de conception

- Mobile d'abord (une colonne, cartes empilées), thème clair/sombre selon le
  système.
- États gérés : chargement, erreur, données absentes, données périmées.
- Accessibilité de base : contrastes, textes lisibles, tableaux sémantiques.
- Bibliothèques Python en pur Python autant que possible (`httpx` ou
  `requests`, `pytest`).

## 6. Étapes

1. **Spike données** : interroger chaque source, relever le format, figer des
   fixtures, choisir la source principale. Priorité : playoffs et NBA Cup, les
   moins documentés.
2. **Modèle et mappers** testés sur les fixtures.
3. **Script `fetch_data.py`** produisant `data.json`.
4. **Page HTML** : trois sections, états d'erreur, français, responsive.
5. **Rafraîchissement** : planification du script + rechargement périodique
   de la page.
6. **README** avec le guide d'accès (section 7).

## 7. Guide d'accès depuis le smartphone (livré à la fin)

Livré dans le README une fois la page terminée :

- Lancer le serveur sur l'ordinateur et relever son adresse IP locale.
- Connecter le smartphone au **même Wi-Fi**.
- Ouvrir `http://<ip-de-l-ordinateur>:<port>` dans Chrome.
- Optionnel : « Ajouter à l'écran d'accueil » pour avoir une icône.
- Dépannage : pare-feu de l'ordinateur, réseau Wi-Fi invité qui isole les
  appareils.
- Option sans ordinateur allumé : héberger les fichiers statiques sur un
  service gratuit (ex. GitHub Pages) avec une action planifiée qui régénère
  `data.json`.

## 8. Hors périmètre

- Application Android / APK.
- Comptes utilisateurs, notifications, paris, statistiques détaillées de
  joueurs.
- Autres compétitions que la NBA (EuroLeague, JO…), sauf demande ultérieure.

## 9. Risques

- Endpoints non officiels susceptibles de changer ou de bloquer : isolés dans
  `sources/`, avec secours ESPN.
- Conditions d'utilisation des données NBA : usage personnel uniquement, pas de
  redistribution publique.
- Données de tournois incomplètes hors saison : prévoir l'état vide.

## 10. Questions ouvertes

- « Tournois majeurs » : Playoffs, NBA Cup et Finales suffisent-ils ?
- Usage en réseau local uniquement, ou hébergement public (GitHub Pages) ?
