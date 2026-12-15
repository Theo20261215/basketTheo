# basketTheo — Dashboard NBA

Page HTML unique (français, mobile d'abord) : prochains matchs, derniers scores, tournois.

## Lancer

```bash
export PYTHONPATH=src            # ou pip install -e .  (nécessite requests)
python3 -m basket_theo.fetch_data   # génère web/data/data.json (--passe 3 --futur 7)
python3 -m http.server 8000 --directory web --bind 0.0.0.0
```
Ouvrir <http://localhost:8000>. Rafraîchir les données : relancer `fetch_data`
(ex. cron `*/15 * * * *`) ; la page se recharge seule toutes les 5 min.

Tests : `PYTHONPATH=src pytest` (pytest requis).

## Source de données
ESPN (API publique non officielle), un appel par jour. Le CDN NBA
(`cdn.nba.com`) répond 403 sans en-têtes de navigateur : il n'est pas utilisé.
En cas d'échec, le dernier `data.json` valide est conservé. Usage personnel uniquement.

## Accès depuis le smartphone
1. Smartphone sur le **même Wi-Fi** que l'ordinateur.
2. Trouver l'IP locale de l'ordinateur (`hostname -I`).
3. Ouvrir `http://<ip>:8000` dans Chrome ; menu ⋮ → « Ajouter à l'écran d'accueil ».
4. Dépannage : pare-feu de l'ordinateur (port 8000), Wi-Fi invité qui isole les appareils.
5. Sans ordinateur allumé : GitHub Pages + action planifiée qui régénère `data.json`.
