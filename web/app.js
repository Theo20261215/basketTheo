"use strict";
/* Accès aux données isolé ici : changer de source = modifier ce seul module. */
const Donnees = {
  async charger() {
    const r = await fetch("data/data.json?t=" + Date.now(), { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return r.json();
  },
};

const REFRESH_MS = 5 * 60 * 1000;
const PERIME_MS = 6 * 3600 * 1000;
const $ = (id) => document.getElementById(id);
const fJour = new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long" });
const fJourCourt = new Intl.DateTimeFormat("fr-FR", { weekday: "short", day: "numeric", month: "short" });
const fHeure = new Intl.DateTimeFormat("fr-FR", { hour: "2-digit", minute: "2-digit" });
const fComplet = new Intl.DateTimeFormat("fr-FR", { dateStyle: "long", timeStyle: "short" });

function el(tag, attrs = {}, ...enfants) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v; else e.setAttribute(k, v);
  }
  for (const c of enfants.flat()) if (c != null) e.append(c);
  return e;
}
const vide = (txt) => el("p", { class: "vide" }, txt);

function ligneEquipe(eq, gagnant, afficherScore) {
  return el("div", { class: "equipe" + (gagnant ? " gagnant" : "") },
    eq.logo ? el("img", { src: eq.logo, alt: "", loading: "lazy" }) : null,
    el("span", { class: "nom" }, eq.nom),
    afficherScore ? el("span", { class: "pts" }, eq.score ?? "–") : null);
}

function carteMatch(m) {
  const score = m.etat !== "avant";
  const badge = m.etat === "en_cours"
    ? el("span", { class: "badge live" }, "● EN DIRECT · " + m.statut)
    : el("span", { class: "badge" }, m.etat === "termine" ? "Terminé" : fHeure.format(new Date(m.date)));
  return el("article", { class: "carte" },
    ligneEquipe(m.exterieur, m.vainqueur === "exterieur", score),
    ligneEquipe(m.domicile, m.vainqueur === "domicile", score),
    el("p", { class: "muted" }, badge, " ", [m.note, m.lieu].filter(Boolean).join(" · ")));
}

function parJour(matchs, conteneur, carte) {
  const groupes = new Map();
  for (const m of matchs) {
    const k = fJour.format(new Date(m.date));
    if (!groupes.has(k)) groupes.set(k, []);
    groupes.get(k).push(m);
  }
  for (const [jour, ms] of groupes) {
    conteneur.append(el("div", { class: "jour" }, jour),
      el("div", { class: "grille" }, ms.map(carte)));
  }
}

const MS_JOUR = 86400e3;
function jourDebut(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
function libelleJour(d) {
  const ecart = Math.round((jourDebut(d) - jourDebut(new Date())) / MS_JOUR);
  if (ecart === 0) return "Aujourd'hui";
  if (ecart === 1) return "Demain";
  return fJourCourt.format(d);
}

/* Carte « à venir » : équipes à gauche (visiteur au-dessus, domicile dessous),
   jour relatif + heure locale à droite. */
function carteAvenir(m) {
  const d = new Date(m.date);
  const eq = (e) => el("div", { class: "eq" },
    e.logo ? el("img", { src: e.logo, alt: "", loading: "lazy" }) : el("span", { class: "eq-vide" }),
    el("span", {}, e.nom_court || e.nom));
  return el("article", { class: "avenir", title: m.lieu || "" },
    el("div", { class: "equipes" }, eq(m.exterieur), eq(m.domicile)),
    el("div", { class: "quand" },
      el("span", {}, libelleJour(d)),
      el("time", { datetime: m.date }, fHeure.format(d))));
}

function tableauProchains(matchs) {
  const c = $("prochains"); c.replaceChildren();
  if (!matchs.length) return c.append(vide("Aucun match programmé dans les prochains jours."));
  const fuseau = Intl.DateTimeFormat().resolvedOptions().timeZone;
  c.append(el("div", { class: "avenir-grille" }, matchs.map(carteAvenir)),
    el("p", { class: "muted pied" }, "Heure locale" + (fuseau ? " (" + fuseau.replace("_", " ") + ")" : "")));
}

function rendreTournois(tournois) {
  const c = $("tournois"); c.replaceChildren();
  for (const t of tournois) {
    c.append(el("h2", {}, t.titre));
    const n = t.series.length + t.matchs.length;
    if (!n) {
      const msg = { playoffs: "Aucune série de playoffs en cours (hors période des playoffs).",
        cup: "Aucun match de NBA Cup dans la période affichée.",
        finales: "Pas de finales NBA en cours (hors saison)." }[t.cle];
      c.append(vide(msg)); continue;
    }
    for (const s of t.series) {
      c.append(el("article", { class: "carte" },
        el("div", { class: "serie-t" }, el("strong", {}, `${s.equipe_haute.nom} – ${s.equipe_basse.nom}`),
          el("span", { class: "badge" }, `${s.victoires_haute}-${s.victoires_basse}`)),
        el("p", { class: "muted" }, s.resume),
        el("div", { class: "grille" }, s.matchs.map(carteMatch))));
    }
    if (t.matchs.length) c.append(el("div", { class: "grille" }, t.matchs.map(carteMatch)));
  }
}

function rendre(d) {
  const maintenant = Date.now();
  const ms = d.matchs;
  const avenir = ms.filter((m) => m.etat === "avant").slice(0, 20);
  const directs = ms.filter((m) => m.etat === "en_cours");
  const finis = ms.filter((m) => m.etat === "termine" && maintenant - new Date(m.date) < 3 * 86400e3)
    .sort((a, b) => b.date.localeCompare(a.date));
  tableauProchains(avenir);
  const s = $("scores"); s.replaceChildren();
  if (!directs.length && !finis.length) s.append(vide("Aucun match joué ces derniers jours."));
  if (directs.length) { s.append(el("div", { class: "jour" }, "En cours")); s.append(el("div", { class: "grille" }, directs.map(carteMatch))); }
  parJour(finis, s, carteMatch);
  rendreTournois(d.tournois);
  const gen = new Date(d.genere_le);
  $("maj").textContent = "Données mises à jour le " + fComplet.format(gen) + " · source : " + d.source;
  alerte(maintenant - gen > PERIME_MS ? "Attention : ces données datent de plus de 6 h. Relancez fetch_data." : null);
}

function alerte(txt) { const a = $("alerte"); a.hidden = !txt; a.textContent = txt || ""; }

let dernier = null;
async function maj(manuel = false) {
  const b = $("actualiser");
  b.disabled = true; b.classList.add("charge");
  try {
    dernier = await Donnees.charger();
    rendre(dernier);
    if (manuel) $("maj").textContent += " · actualisé à " + fHeure.format(new Date());
  } catch (e) {
    if (dernier) alerte("Rafraîchissement impossible, données précédentes affichées (" + e.message + ").");
    else { $("maj").textContent = "Erreur de chargement."; alerte("Impossible de charger data.json (" + e.message + "). Lancez d'abord : python -m basket_theo.fetch_data"); }
  } finally {
    b.disabled = false; b.classList.remove("charge");
  }
}

/* Onglets accessibles (flèches, Début/Fin) ; l'onglet est mémorisé dans l'URL. */
const ONGLETS = ["scores", "prochains", "tournois"];
function choisir(nom, focus = false) {
  if (!ONGLETS.includes(nom)) nom = ONGLETS[0];
  for (const n of ONGLETS) {
    const t = $("tab-" + n), actif = n === nom;
    t.setAttribute("aria-selected", actif);
    t.tabIndex = actif ? 0 : -1;
    $("panel-" + n).hidden = !actif;
    if (actif && focus) t.focus();
  }
  history.replaceState(null, "", "#" + nom);
}
for (const n of ONGLETS) {
  $("tab-" + n).addEventListener("click", () => choisir(n));
  $("tab-" + n).addEventListener("keydown", (e) => {
    const i = ONGLETS.indexOf(n);
    const cible = { ArrowRight: (i + 1) % 3, ArrowLeft: (i + 2) % 3, Home: 0, End: 2 }[e.key];
    if (cible !== undefined) { e.preventDefault(); choisir(ONGLETS[cible], true); }
  });
}
$("actualiser").addEventListener("click", () => maj(true));
choisir(location.hash.slice(1));
maj();
setInterval(maj, REFRESH_MS);
