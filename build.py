#!/usr/bin/env python3
"""ClassemAI static site generator. No dependencies beyond Python 3.8+.

    python3 build.py

Reads  site.config.json, src/pages/<lang>/*.html, src/assets/
Writes docs/  (the folder GitHub Pages serves)

English is served at the site root, French under /fr/.
A page file is: front matter (key: value lines), a line with ---, then the HTML body.
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "docs"
CFG = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
BASE = CFG["base_url"].rstrip("/")
BASE_PATH = (urlparse(BASE).path.rstrip("/") or "") + "/"
EMAIL = CFG["contact_email"]
LANGS = ["en", "fr"]
YEAR = date.today().year

# ----------------------------------------------------------------------------
# Interface strings (navigation, footer, form, product mockups)
# ----------------------------------------------------------------------------
T = {
    "en": {
        "skip": "Skip to content",
        "nav": [("index", "Home"), ("technology", "Technology"), ("triavox", "TriaVox"),
                ("research", "Research"), ("about", "About"), ("contact", "Contact")],
        "nav_label": "Main navigation",
        "menu": "Menu",
        "demo": "Request a demo",
        "lang_switch": "Français",
        "lang_switch_label": "Lire cette page en français",
        "home_label": "ClassemAI, home",
        "f_tagline": "Intelligent medical software for emergency care.",
        "f_company": "Company", "f_product": "Product", "f_contact": "Contact",
        "f_links_company": [("about", "About"), ("technology", "Technology"), ("research", "Research"),
                            ("partnerships", "Partnerships")],
        "f_links_product": [("triavox", "TriaVox"), ("triavox", "Regulatory status", "#regulatory"),
                            ("contact", "Request a demo", "?reason=demo#form")],
        "f_legal": "Legal notice", "f_privacy": "Privacy", "f_rights": "All rights reserved.",
        "f_no_patient": "This website does not collect patient or medical data.",
        "reg_title": "Regulatory status",
        "reg_updated": "Status as of",
        # form
        "fm_name": "Full name", "fm_org": "Organisation", "fm_role": "Role",
        "fm_email": "Professional e-mail", "fm_reason": "Reason for contact", "fm_msg": "Message",
        "fm_reasons": [("demo", "Hospital demonstration"), ("clinical", "Clinical partnership"),
                       ("research", "Research collaboration"), ("business", "Business development"),
                       ("investor", "Investment"), ("media", "Media and general enquiries")],
        "fm_hint": "Do not include patient information or medical data in this form.",
        "fm_consent": "I agree that ClassemAI uses these details to answer my request, as described in the privacy notice.",
        "fm_send": "Send message",
        "fm_required": "required",
        "fm_err_required": "Fill in this field.",
        "fm_err_email": "Enter a valid e-mail address.",
        "fm_err_consent": "Tick the box to send your message.",
        "fm_ok": "Message sent. We will reply to the address you provided.",
        "fm_mailto": "Your e-mail application has opened with the message ready to send. If nothing happened, write to",
        "fm_fail": "The message could not be sent. Check your connection and try again, or write to",
        "fm_hp": "Leave this field empty",
        # mockups
        "mk_concept": "Conceptual interface. Fictional data. Not the marketed product.",
        "mk_intake": "Triage intake", "mk_listening": "Listening",
        "mk_transcript": "Patient's words",
        "mk_quote": "“My chest has felt tight for about an hour, and I keep sweating.”",
        "mk_obs": "Observations entered by the nurse",
        "mk_obs_items": [("Heart rate", "104 /min"), ("Blood pressure", "148/92 mmHg"),
                         ("SpO₂", "96 %"), ("Pain score", "7 / 10")],
        "mk_suggestion": "Suggested priority", "mk_level": "Level",
        "mk_scale": "Five-level triage scale, level 2 suggested",
        "mk_conf": "Confidence", "mk_conf_val": "High",
        "mk_why": "What contributed to this suggestion",
        "mk_factors": [("Chest tightness", 90), ("Sweating", 62), ("Onset under one hour", 48),
                       ("Pain score 7 / 10", 35)],
        "mk_confirm": "Confirm level 2", "mk_change": "Choose another level",
        "mk_decides": "The nurse decides. The suggestion is advisory.",
        "hero_alt": "A spoken description, drawn as a sound wave, branches into five triage levels; one level is highlighted as the suggestion.",
        "pub_empty": "References to peer-reviewed work will be listed here as they are released by ClassemAI.",
        "pub_read": "Read the publication",
        "pres_watch": "Watch on YouTube",
        "team_empty": "Founder and team profiles will be published here.",
        "e404_title": "Page not found", "e404_body": "The address may have changed. Start again from the home page.",
        "e404_cta": "Go to the home page",
    },
    "fr": {
        "skip": "Aller au contenu",
        "nav": [("index", "Accueil"), ("technology", "Technologie"), ("triavox", "TriaVox"),
                ("research", "Recherche"), ("about", "À propos"), ("contact", "Contact")],
        "nav_label": "Navigation principale",
        "menu": "Menu",
        "demo": "Demander une démonstration",
        "lang_switch": "English",
        "lang_switch_label": "Read this page in English",
        "home_label": "ClassemAI, accueil",
        "f_tagline": "Des logiciels médicaux intelligents pour la médecine d'urgence.",
        "f_company": "Entreprise", "f_product": "Produit", "f_contact": "Contact",
        "f_links_company": [("about", "À propos"), ("technology", "Technologie"), ("research", "Recherche"),
                            ("partnerships", "Partenariats")],
        "f_links_product": [("triavox", "TriaVox"), ("triavox", "Statut réglementaire", "#regulatory"),
                            ("contact", "Demander une démonstration", "?reason=demo#form")],
        "f_legal": "Mentions légales", "f_privacy": "Confidentialité", "f_rights": "Tous droits réservés.",
        "f_no_patient": "Ce site ne collecte aucune donnée de patient ni donnée médicale.",
        "reg_title": "Statut réglementaire",
        "reg_updated": "Statut au",
        "fm_name": "Nom et prénom", "fm_org": "Établissement ou organisation", "fm_role": "Fonction",
        "fm_email": "E-mail professionnel", "fm_reason": "Motif du contact", "fm_msg": "Message",
        "fm_reasons": [("demo", "Démonstration en établissement"), ("clinical", "Partenariat clinique"),
                       ("research", "Collaboration de recherche"), ("business", "Développement commercial"),
                       ("investor", "Investissement"), ("media", "Presse et demandes générales")],
        "fm_hint": "N'indiquez aucune information relative à un patient ni aucune donnée médicale dans ce formulaire.",
        "fm_consent": "J'accepte que ClassemAI utilise ces informations pour répondre à ma demande, comme décrit dans la notice de confidentialité.",
        "fm_send": "Envoyer le message",
        "fm_required": "obligatoire",
        "fm_err_required": "Renseignez ce champ.",
        "fm_err_email": "Saisissez une adresse e-mail valide.",
        "fm_err_consent": "Cochez la case pour envoyer votre message.",
        "fm_ok": "Message envoyé. Nous vous répondrons à l'adresse indiquée.",
        "fm_mailto": "Votre application de messagerie s'est ouverte avec le message prêt à envoyer. Si rien ne s'est passé, écrivez à",
        "fm_fail": "Le message n'a pas pu être envoyé. Vérifiez votre connexion et réessayez, ou écrivez à",
        "fm_hp": "Laissez ce champ vide",
        "mk_concept": "Interface conceptuelle. Données fictives. Ne correspond pas au produit commercialisé.",
        "mk_intake": "Accueil et tri", "mk_listening": "Écoute en cours",
        "mk_transcript": "Les mots du patient",
        "mk_quote": "« Ça me serre dans la poitrine depuis une heure à peu près, et je transpire sans arrêt. »",
        "mk_obs": "Constantes saisies par l'infirmier",
        "mk_obs_items": [("Fréquence cardiaque", "104 /min"), ("Pression artérielle", "148/92 mmHg"),
                         ("SpO₂", "96 %"), ("Douleur", "7 / 10")],
        "mk_suggestion": "Priorité proposée", "mk_level": "Niveau",
        "mk_scale": "Échelle de tri à cinq niveaux, niveau 2 proposé",
        "mk_conf": "Confiance", "mk_conf_val": "Élevée",
        "mk_why": "Ce qui a contribué à cette proposition",
        "mk_factors": [("Oppression thoracique", 90), ("Sueurs", 62), ("Début depuis moins d'une heure", 48),
                       ("Douleur 7 / 10", 35)],
        "mk_confirm": "Confirmer le niveau 2", "mk_change": "Choisir un autre niveau",
        "mk_decides": "L'infirmier décide. La proposition est indicative.",
        "hero_alt": "Une description orale, représentée par une onde sonore, se ramifie vers cinq niveaux de tri ; un niveau est mis en évidence comme proposition.",
        "pub_empty": "Les références des travaux évalués par les pairs seront listées ici au fur et à mesure de leur diffusion par ClassemAI.",
        "pub_read": "Lire la publication",
        "pres_watch": "Voir sur YouTube",
        "team_empty": "Les profils des fondateurs et de l'équipe seront publiés ici.",
        "e404_title": "Page introuvable", "e404_body": "L'adresse a peut-être changé. Repartez de la page d'accueil.",
        "e404_cta": "Aller à la page d'accueil",
    },
}

e = html.escape


# ----------------------------------------------------------------------------
# Partials
# ----------------------------------------------------------------------------
def logo_classemai(ink):
    """The 'sorting bars' mark and wordmark. ink = colour of bars 2-3 and of 'Classem'."""
    return (
        '<svg class="logo-svg" xmlns="http://www.w3.org/2000/svg" viewBox="14 14 500 96" role="img" aria-hidden="true" focusable="false">'
        '<rect x="20" y="24" width="92" height="16" rx="8" fill="#E67722"/>'
        f'<rect x="20" y="52" width="70" height="16" rx="8" fill="{ink}"/>'
        f'<rect x="20" y="80" width="48" height="16" rx="8" fill="{ink}"/>'
        f'<text x="140" y="92" font-family="Georgia, \'Times New Roman\', serif" font-size="72" font-weight="500" fill="{ink}">'
        'Classem<tspan fill="#E67722">AI</tspan></text></svg>'
    )


WAVE = [6, 10, 6, 26, 44, 20, 14, 62, 96, 54, 30, 70, 40, 18, 34, 22, 10, 14, 6]


def hero_svg(lang):
    """Voice wave resolving into five triage levels: the TriaVox idea, drawn for the site."""
    t = T[lang]
    bars = []
    x = 24
    for i, h in enumerate(WAVE):
        bars.append(f'<rect class="hv-bar" style="--i:{i}" x="{x}" y="{210 - h}" width="7" height="{2 * h}" rx="3.5"/>')
        x += 15
    ys = [62, 136, 210, 284, 358]
    branches, dots = [], []
    for i, y in enumerate(ys):
        hot = " hv-hot" if i == 2 else ""
        if y == 210:
            d = "M316 210 H640"
        else:
            d = f"M316 210 H384 C 452 210, 440 {y}, 520 {y} H640"
        branches.append(f'<path class="hv-branch{hot}" style="--i:{i}" pathLength="1" d="{d}"/>')
        dots.append(f'<circle class="hv-dot{hot}" style="--i:{i}" cx="648" cy="{y}" r="9"/>'
                    f'<text class="hv-num{hot}" style="--i:{i}" x="676" y="{y + 9}">{i + 1}</text>')
    return (f'<svg class="hero-visual" viewBox="0 0 720 420" role="img" aria-label="{e(t["hero_alt"])}" '
            'xmlns="http://www.w3.org/2000/svg">' + "".join(bars) + "".join(branches) + "".join(dots) + "</svg>")


def scale_strip(suggested, label):
    cells = "".join(
        f'<span class="scale-cell{" is-on" if n == suggested else ""}">{n}</span>' for n in range(1, 6))
    return f'<div class="scale" role="img" aria-label="{e(label)}">{cells}</div>'


def mock_intake(lang):
    t = T[lang]
    wave = "".join(f'<i style="height:{h}%"></i>' for h in [20, 45, 70, 35, 90, 55, 30, 65, 40, 25, 50, 15])
    obs = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in t["mk_obs_items"])
    return f'''<figure class="mock">
  <div class="mock-win">
    <div class="mock-bar"><span class="mock-title">{e(t["mk_intake"])}</span><span class="mock-live"><span class="mock-pulse"></span>{e(t["mk_listening"])}</span></div>
    <div class="mock-body">
      <div class="mock-wave" aria-hidden="true">{wave}</div>
      <p class="mock-label">{e(t["mk_transcript"])}</p>
      <p class="mock-quote">{e(t["mk_quote"])}</p>
      <p class="mock-label">{e(t["mk_obs"])}</p>
      <dl class="mock-obs">{obs}</dl>
    </div>
  </div>
  <figcaption>{e(t["mk_concept"])}</figcaption>
</figure>'''


def mock_suggestion(lang):
    t = T[lang]
    factors = "".join(
        f'<li><span>{e(k)}</span><span class="bar" aria-hidden="true"><i style="width:{w}%"></i></span></li>'
        for k, w in t["mk_factors"])
    return f'''<figure class="mock">
  <div class="mock-win">
    <div class="mock-bar"><span class="mock-title">{e(t["mk_suggestion"])}</span></div>
    <div class="mock-body">
      <div class="mock-level"><span class="mock-level-word">{e(t["mk_level"])}</span><span class="mock-level-num">2</span></div>
      {scale_strip(2, t["mk_scale"])}
      <div class="mock-conf"><span>{e(t["mk_conf"])}</span><span class="bar" aria-hidden="true"><i style="width:84%"></i></span><strong>{e(t["mk_conf_val"])}</strong></div>
      <p class="mock-label">{e(t["mk_why"])}</p>
      <ul class="mock-factors">{factors}</ul>
      <div class="mock-actions"><span class="mock-btn is-primary">{e(t["mk_confirm"])}</span><span class="mock-btn">{e(t["mk_change"])}</span></div>
      <p class="mock-foot">{e(t["mk_decides"])}</p>
    </div>
  </div>
  <figcaption>{e(t["mk_concept"])}</figcaption>
</figure>'''


def form(lang, root):
    t = T[lang]
    endpoint = CFG.get("form_endpoint", "").strip()
    action = endpoint or f"mailto:{EMAIL}"
    enctype = "" if endpoint else ' enctype="text/plain"'
    req = f'<span class="req">({e(t["fm_required"])})</span>'
    opts = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in t["fm_reasons"])
    legal = f'{root}legal.html#privacy'
    return f'''<form id="form" class="form" action="{e(action)}" method="post"{enctype} novalidate
  data-endpoint="{e(endpoint)}" data-email="{e(EMAIL)}"
  data-err-required="{e(t["fm_err_required"])}" data-err-email="{e(t["fm_err_email"])}" data-err-consent="{e(t["fm_err_consent"])}"
  data-ok="{e(t["fm_ok"])}" data-mailto="{e(t["fm_mailto"])}" data-fail="{e(t["fm_fail"])}">
  <p class="form-hint">{e(t["fm_hint"])}</p>
  <div class="form-grid">
    <div class="field"><label for="f-name">{e(t["fm_name"])} {req}</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
    <div class="field"><label for="f-email">{e(t["fm_email"])} {req}</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
    <div class="field"><label for="f-org">{e(t["fm_org"])} {req}</label><input id="f-org" name="organisation" type="text" autocomplete="organization" required></div>
    <div class="field"><label for="f-role">{e(t["fm_role"])}</label><input id="f-role" name="role" type="text" autocomplete="organization-title"></div>
    <div class="field field-wide"><label for="f-reason">{e(t["fm_reason"])} {req}</label><select id="f-reason" name="reason" required>{opts}</select></div>
    <div class="field field-wide"><label for="f-msg">{e(t["fm_msg"])} {req}</label><textarea id="f-msg" name="message" rows="6" required></textarea></div>
    <div class="field hp" aria-hidden="true"><label for="f-web">{e(t["fm_hp"])}</label><input id="f-web" name="website" type="text" tabindex="-1" autocomplete="off"></div>
    <div class="field field-wide check"><input id="f-consent" name="consent" type="checkbox" value="yes" required><label for="f-consent">{e(t["fm_consent"])} <a href="{legal}">{e(t["f_privacy"])}</a></label></div>
  </div>
  <button class="btn btn-primary" type="submit">{e(t["fm_send"])}</button>
  <p class="form-status" role="status" aria-live="polite"></p>
</form>'''


def regulatory(lang):
    t, r = T[lang], CFG["regulatory"]
    paras = "".join(f"<p>{e(p)}</p>" for p in r[f"long_{lang}"])
    return (f'<aside class="reg" id="regulatory" aria-labelledby="reg-h"><h2 id="reg-h">{e(t["reg_title"])}</h2>'
            f'<div class="reg-body">{paras}<p class="reg-date">{e(t["reg_updated"])} {e(r["updated"])}</p></div></aside>')


def publications(lang):
    t, pubs = T[lang], CFG.get("publications", [])
    if not pubs:
        return f'<p class="empty">{e(t["pub_empty"])}</p>'
    out = []
    for p in pubs:
        link = f'<a href="{e(p["url"])}" rel="noopener">{e(t["pub_read"])}</a>' if p.get("url") else ""
        award = f'<p class="pub-award">{e(p["award_" + lang])}</p>' if p.get("award_" + lang) else ""
        out.append(f'<li class="pub"><p class="pub-meta">{e(p.get("type_" + lang, ""))}, {e(str(p.get("year", "")))}</p>'
                   f'<h3>{e(p["title"])}</h3><p>{e(p.get("authors", ""))}</p>'
                   f'<p class="pub-venue">{e(p.get("venue", ""))}</p>{award}{link}</li>')
    return '<ul class="pubs">' + "".join(out) + "</ul>"


def presentations(lang):
    t, items = T[lang], CFG.get("presentations", [])
    out = []
    for p in items:
        meta = ", ".join(x for x in (p.get("event_" + lang, ""), p.get("lang_" + lang, "")) if x)
        out.append(f'<li class="pub"><p class="pub-meta">{e(meta)}</p><h3>{e(p["title"])}</h3>'
                   f'<a href="{e(p["url"])}" rel="noopener">{e(t["pres_watch"])}</a></li>')
    return '<ul class="pubs">' + "".join(out) + "</ul>"


def team(lang, root):
    t, people = T[lang], CFG.get("team", [])
    if not people:
        return f'<p class="empty">{e(t["team_empty"])}</p>'
    out = []
    for p in people:
        photo = f'<img src="{root}{e(p["photo"])}" alt="" loading="lazy" width="240" height="240">' if p.get("photo") else ""
        bio = f'<p>{e(p["bio_" + lang])}</p>' if p.get("bio_" + lang) else ""
        out.append(f'<li class="person">{photo}<h3>{e(p["name"])}</h3><p class="person-role">{e(p.get("role_" + lang, ""))}</p>{bio}</li>')
    return '<ul class="people">' + "".join(out) + "</ul>"


def legal_identity(lang):
    L = CFG["legal"]
    labels = {
        "en": [("publisher_name", "Publisher"), ("status_en", "Status"), ("legal_form", "Legal form"),
               ("share_capital", "Share capital"), ("registration", "Registration"), ("vat", "VAT number"),
               ("registered_office", "Registered office"), ("publication_director", "Publication director"),
               ("_email", "Contact"), ("host_name", "Hosting provider"), ("host_address", "Hosting provider address")],
        "fr": [("publisher_name", "Éditeur"), ("status_fr", "Statut"), ("legal_form", "Forme juridique"),
               ("share_capital", "Capital social"), ("registration", "Immatriculation"), ("vat", "TVA intracommunautaire"),
               ("registered_office", "Siège social"), ("publication_director", "Directeur de la publication"),
               ("_email", "Contact"), ("host_name", "Hébergeur"), ("host_address", "Adresse de l'hébergeur")],
    }[lang]
    rows = []
    for key, label in labels:
        val = f'<a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a>' if key == "_email" else e(L.get(key, "").strip())
        if val:
            rows.append(f"<div><dt>{e(label)}</dt><dd>{val}</dd></div>")
    return '<dl class="facts">' + "".join(rows) + "</dl>"


# ----------------------------------------------------------------------------
# Layout
# ----------------------------------------------------------------------------
def url_for(lang, slug):
    name = "" if slug == "index" else f"{slug}.html"
    return f"{BASE}/{'' if lang == 'en' else 'fr/'}{name}"


def layout(lang, slug, meta, body):
    t = T[lang]
    root = "" if lang == "en" else "../"
    here = "" if lang == "en" else "fr/"
    other = "fr" if lang == "en" else "en"
    other_href = f"{root}{'' if other == 'en' else 'fr/'}{slug}.html"

    def link(s, extra=""):
        return f"{root}{here}{s}.html{extra}"

    current = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="{link(s)}"{current if s == slug else ""}>{e(label)}</a></li>'
        for s, label in t["nav"])
    fcol = lambda items: "".join(
        f'<li><a href="{link(i[0], i[2] if len(i) > 2 else "")}">{e(i[1])}</a></li>' for i in items)
    social = "".join(
        f'<li><a href="{e(u)}" rel="noopener me">{name}</a></li>'
        for name, u in (("X", CFG["social"].get("x", "")), ("LinkedIn", CFG["social"].get("linkedin", ""))) if u)
    title = meta["title"]
    full_title = title if slug == "index" else f"{title} | ClassemAI"
    desc = meta["description"]
    theme = meta.get("header", "light")
    ld = {
        "@context": "https://schema.org", "@type": "Organization", "name": "ClassemAI",
        "url": BASE + "/", "logo": BASE + "/assets/img/classemai-logo.svg", "email": EMAIL,
        "description": T["en"]["f_tagline"],
        "sameAs": [u for u in CFG["social"].values() if u],
    }
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url_for(lang, slug)}">
<link rel="alternate" hreflang="en" href="{url_for("en", slug)}">
<link rel="alternate" hreflang="fr" href="{url_for("fr", slug)}">
<link rel="alternate" hreflang="x-default" href="{url_for("en", slug)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ClassemAI">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url_for(lang, slug)}">
<meta property="og:image" content="{BASE}/assets/img/og.png">
<meta property="og:locale" content="{"en_GB" if lang == "en" else "fr_FR"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E1B2A">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/sora-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/site.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="page-{slug} header-{theme}">
<a class="skip" href="#main">{e(t["skip"])}</a>
<header class="site-header">
  <div class="wrap header-in">
    <a class="logo" href="{link("index")}" aria-label="{e(t["home_label"])}">{logo_classemai("#FFFFFF" if theme == "dark" else "#0E2A47")}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">{e(t["menu"])}</button>
    <nav id="site-nav" class="site-nav" aria-label="{e(t["nav_label"])}">
      <ul>{nav}</ul>
      <div class="nav-side">
        <a class="lang" href="{other_href}" lang="{other}" hreflang="{other}" aria-label="{e(t["lang_switch_label"])}">{e(t["lang_switch"])}</a>
        <a class="btn btn-accent btn-small" href="{link("contact", "?reason=demo#form")}">{e(t["demo"])}</a>
      </div>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-top">
    <div class="footer-brand">
      <span class="logo">{logo_classemai("#FFFFFF")}</span>
      <p>{e(t["f_tagline"])}</p>
    </div>
    <nav aria-label="{e(t["f_company"])}"><h2>{e(t["f_company"])}</h2><ul>{fcol(t["f_links_company"])}</ul></nav>
    <nav aria-label="{e(t["f_product"])}"><h2>{e(t["f_product"])}</h2><ul>{fcol(t["f_links_product"])}</ul></nav>
    <div><h2>{e(t["f_contact"])}</h2><ul><li><a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a></li>{social}</ul></div>
  </div>
  <div class="wrap footer-reg">
    <p>{e(CFG["regulatory"]["short_" + lang])}</p>
    <p>{e(t["f_no_patient"])}</p>
  </div>
  <div class="wrap footer-bottom">
    <p>© {YEAR} ClassemAI. {e(t["f_rights"])}</p>
    <ul><li><a href="{link("legal")}">{e(t["f_legal"])}</a></li><li><a href="{link("legal", "#privacy")}">{e(t["f_privacy"])}</a></li></ul>
  </div>
</footer>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
'''


def render_body(lang, body):
    root = "" if lang == "en" else "../"
    here = root + ("" if lang == "en" else "fr/")
    tokens = {
        "{{root}}": root, "{{here}}": here, "{{email}}": EMAIL,
        "{{linkedin}}": e(CFG["social"].get("linkedin", "")),
        "{{hero_visual}}": hero_svg(lang), "{{mock_intake}}": mock_intake(lang),
        "{{mock_suggestion}}": mock_suggestion(lang), "{{form}}": form(lang, here),
        "{{regulatory}}": regulatory(lang), "{{publications}}": publications(lang), "{{presentations}}": presentations(lang),
        "{{team}}": team(lang, root), "{{legal_identity}}": legal_identity(lang),
        "{{reg_short}}": e(CFG["regulatory"]["short_" + lang]),
    }
    for k, v in tokens.items():
        body = body.replace(k, v)
    left = re.findall(r"\{\{[^}]+\}\}", body)
    if left:
        sys.exit(f"Unknown placeholder(s): {set(left)}")
    return body


def parse(path):
    head, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    meta = dict(line.split(":", 1) for line in head.strip().splitlines())
    return {k.strip(): v.strip() for k, v in meta.items()}, body


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(SRC / "assets", OUT / "assets")
    (OUT / "assets/img/classemai-logo.svg").write_text(
        logo_classemai("#0E2A47").replace('class="logo-svg" ', "").replace(' aria-hidden="true" focusable="false"', ' aria-label="ClassemAI"'),
        encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    (OUT / "CNAME").write_text(BASE.split("//", 1)[1] + "\n")
    pages = []
    for lang in LANGS:
        outdir = OUT if lang == "en" else OUT / "fr"
        outdir.mkdir(exist_ok=True)
        for f in sorted((SRC / "pages" / lang).glob("*.html")):
            meta, body = parse(f)
            (outdir / f.name).write_text(layout(lang, f.stem, meta, render_body(lang, body)), encoding="utf-8")
            pages.append((lang, f.stem))
    slugs = {l: {s for ll, s in pages if ll == l} for l in LANGS}
    if slugs["en"] != slugs["fr"]:
        sys.exit(f"Pages missing in one language: {slugs['en'] ^ slugs['fr']}")

    # 404 (served from any path, so every URL in it is absolute)
    t = T["en"]
    f404 = (f'<section class="page-head"><div class="wrap"><h1>{t["e404_title"]} <span lang="fr">/ {T["fr"]["e404_title"]}</span></h1>'
            f'<p class="lede">{t["e404_body"]}</p><p class="lede" lang="fr">{T["fr"]["e404_body"]}</p>'
            f'<p class="actions"><a class="btn btn-primary" href="index.html">{t["e404_cta"]}</a> '
            f'<a class="btn btn-ghost" href="fr/index.html" lang="fr">{T["fr"]["e404_cta"]}</a></p></div></section>')
    page = layout("en", "404", {"title": t["e404_title"], "description": t["e404_body"]}, f404)
    page = re.sub(r'(href|src)="(?!https?:|mailto:|#|/)([^"]*)"', lambda m: f'{m.group(1)}="{BASE_PATH}{m.group(2)}"', page)
    page = page.replace("<title>", '<meta name="robots" content="noindex">\n<title>', 1)
    page = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n', "", page).replace("fr/404.html", "fr/index.html")
    (OUT / "404.html").write_text(page, encoding="utf-8")

    today = date.today().isoformat()
    urls = "".join(f"<url><loc>{url_for(l, s)}</loc><lastmod>{today}</lastmod></url>" for l, s in pages)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")

    # Internal link check
    broken = []
    for f in OUT.rglob("*.html"):
        if f.name == "404.html":
            continue
        for href in re.findall(r'(?:href|src)="([^"]+)"', f.read_text(encoding="utf-8")):
            if re.match(r"(https?:|mailto:|#|data:)", href):
                continue
            target = (f.parent / href.split("#")[0].split("?")[0]).resolve()
            if not target.exists():
                broken.append(f"{f.relative_to(OUT)} -> {href}")
    if broken:
        sys.exit("Broken links:\n  " + "\n  ".join(broken))

    L = CFG["legal"]
    todo = [k for k in ("legal_form", "registration", "registered_office", "publication_director") if not L.get(k, "").strip()]
    print(f"Built {len(pages)} pages into {OUT.relative_to(ROOT)}/ for {BASE}")
    if todo:
        print("Before going live, fill in site.config.json > legal:", ", ".join(todo))
    if not CFG.get("form_endpoint", "").strip():
        print("Forms use mailto: (no form_endpoint set).")


if __name__ == "__main__":
    main()
