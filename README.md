# Site institutionnel ClassemAI

Site statique multipage, bilingue (anglais à la racine, français sous `/fr/`), sans dépendance ni service tiers. Aucun cookie, aucune mesure d'audience, polices auto-hébergées.

## Mettre en ligne sur GitHub Pages

1. Créer un dépôt GitHub (par exemple `classemai-site`) et y pousser le contenu de ce dossier :

   ```bash
   git init
   git add .
   git commit -m "Site ClassemAI"
   git branch -M main
   git remote add origin git@github.com:<compte>/classemai-site.git
   git push -u origin main
   ```

2. Dans le dépôt : **Settings > Pages > Build and deployment**
   - Source : *Deploy from a branch*
   - Branch : `main`, dossier **`/docs`**
   - Save

3. Le site est en ligne après une à deux minutes à l'adresse indiquée par GitHub.

Le dossier `docs/` est déjà construit : aucune étape de build n'est nécessaire pour la première mise en ligne.

### Nom de domaine

`site.config.json` contient `base_url` (par défaut `https://classemai.com`). Cette valeur sert aux balises canoniques, à Open Graph, au sitemap et aux liens de la page 404.

- **Domaine personnalisé** : renseigner le domaine dans Settings > Pages > Custom domain, configurer le DNS chez le registrar (enregistrement `CNAME` vers `<compte>.github.io`, ou enregistrements `A` de GitHub pour un domaine racine), cocher *Enforce HTTPS*.
- **Adresse GitHub par défaut** (`https://<compte>.github.io/classemai-site`) : mettre cette adresse dans `base_url`, puis reconstruire.

## Modifier le site

```bash
python3 build.py      # Python 3.8+, aucune installation
```

Le script régénère `docs/`, vérifie tous les liens internes et signale les mentions légales manquantes. Committer ensuite `docs/` avec le reste.

| Pour changer | Modifier |
| --- | --- |
| Statut réglementaire (page TriaVox, pied de page, mentions légales) | `site.config.json` > `regulatory` |
| Mentions légales (forme, capital, RCS, siège, directeur de la publication) | `site.config.json` > `legal` |
| Adresse de contact, réseaux sociaux | `site.config.json` |
| Publications (page Research) | `site.config.json` > `publications` |
| Fondateurs et équipe (page About) | `site.config.json` > `team` |
| Réception des formulaires | `site.config.json` > `form_endpoint` |
| Texte d'une page | `src/pages/en/*.html` et `src/pages/fr/*.html` |
| Navigation, pied de page, formulaire, maquettes | dictionnaire `T` dans `build.py` |
| Couleurs, typographie, composants | `src/assets/css/site.css` (variables en tête de fichier) |

Chaque page est un fichier : quelques lignes d'en-tête (`title`, `description`, `header: dark` en option), une ligne `---`, puis le HTML du contenu. Une page doit exister dans les deux langues, avec le même nom de fichier.

### Ajouter un produit

Créer `src/pages/en/<produit>.html` et `src/pages/fr/<produit>.html` sur le modèle de `triavox.html`, puis ajouter le lien dans `f_links_product` (pied de page) et, si besoin, dans `nav` (dictionnaire `T` de `build.py`).

### Formulaires

Sans `form_endpoint`, le formulaire ouvre la messagerie du visiteur avec un message prérempli. Pour recevoir les demandes directement, indiquer l'URL d'un service de formulaires acceptant un POST JSON (Formspree, Basin, ou un point d'accès propre). Dans ce cas, ajouter ce sous-traitant dans la notice de confidentialité (`legal.html`).

Protection anti-spam : champ piège invisible et délai minimal avant envoi. Aucun captcha tiers.

## Avant la mise en ligne

- [ ] Compléter `legal` dans `site.config.json` dès l'immatriculation (forme juridique, capital, RCS, siège, directeur de la publication). Ces mentions sont obligatoires en France pour un site professionnel.
- [ ] Vérifier `base_url`.
- [ ] Faire relire les maquettes de la page TriaVox (cas fictif, niveau proposé, facteurs) par un clinicien.
- [ ] Relire le bloc `regulatory` : il doit décrire le statut réel au jour de la publication.
- [ ] N'ajouter une publication, un partenaire, un logo d'établissement ou un membre d'équipe que s'il est réel, public et autorisé.

## Règles de contenu tenues par ce site

- TriaVox est présenté comme une aide à la décision, jamais comme un système autonome.
- Aucune revendication de marquage CE, de conformité MDR, de résultat clinique ou de performance.
- Les résultats de recherche sont distingués des performances d'un produit commercialisé.
- Les interfaces affichées sont identifiées comme conceptuelles, avec des données fictives.
- Le site ne collecte aucune donnée de patient ni donnée médicale.

## Structure

```
site.config.json     statut, mentions, contact, publications, équipe
build.py             générateur (mise en page, navigation, formulaires, maquettes, sitemap, 404)
src/pages/en|fr/     contenu des pages
src/assets/          CSS, JS, polices, images
docs/                site généré, servi par GitHub Pages
```
