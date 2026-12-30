# Portfolio — Anas Ait Elasri

Thème de portfolio statique (français par défaut, anglais, arabe RTL) au style « console SOC / support IT » : sombre cyber, clair, ou automatique selon le système. Aucun framework, aucune dépendance à l’exécution, aucun script tiers : le site est constitué de fichiers HTML, CSS, JS, polices et images servis tels quels.

Sept sections : À propos, Compétences, Projets, Cours, Parcours (Passé / Présent / Futur), Objectifs (analyse SWOT, objectif SMART, plan d’action) et Contact.




## Structure

```text
portfolio theme/
├─ build.py                  générateur statique (Python 3.10+, bibliothèque standard uniquement)
├─ content/
│  ├─ shared.json            identité, e-mail, LinkedIn, CV, ordre des projets, langues
│  ├─ fr/core.json           textes français (sections, interface, terminal)
│  ├─ fr/projects.json       projets français
│  ├─ en/…                   mêmes fichiers en anglais
│  └─ ar/…                   mêmes fichiers en arabe
├─ assets/
│  ├─ css/fonts.css          déclarations @font-face (IBM Plex auto-hébergé)
│  ├─ css/style.css          thème complet (sombre/clair, RTL, responsive, mouvement réduit, impression)
│  ├─ js/main.js             thème, animations, menus, filtres, copie, terminal
│  ├─ fonts/                 sous-ensembles WOFF2 (Mono, Sans, Sans Arabic — licence OFL)
│  └─ img/                   captures WebP, favicon.svg, og-image.png (1200 × 630)
├─ CV_Anas_Ait_Elasri.pdf    CV français lié par le site
├─ index.html                généré — français
├─ en/index.html             généré — anglais
└─ ar/index.html             généré — arabe
```

Les trois fichiers `index.html` sont **générés** : ne pas les modifier à la main, les changements seraient écrasés au prochain build.

## Modifier le contenu

1. Éditer les JSON dans `content/` (encodage UTF-8, guillemets doubles).
2. Régénérer les pages :

```bash
python build.py
```

3. Recharger le navigateur (le serveur local n’a pas besoin d’être redémarré).

### `content/shared.json`

Données communes aux trois langues :

- `name`, `email`, `linkedin` : identité et coordonnées (pas de téléphone).
- `cv` : nom du fichier PDF téléchargeable.
- `theme_color_dark` / `theme_color_light` : couleur de barre navigateur.
- `project_order` : ordre d’affichage des projets (`incident`, `packet-tracer`, `wireshark`, `automatisation`).
- `languages` : code, sens (`ltr`/`rtl`), nom affiché, locale Open Graph, chemin de sortie.

### `content/<langue>/core.json`

Copie localisée, organisée en 7 sections dans cet ordre :

| Section | Ancre | Clés JSON |
| --- | --- | --- |
| À propos | `#apropos` | `about.paragraphs`, `about.profile` (lignes `label`/`value`) |
| Compétences | `#competences` | `skills` (niveaux `p` = pratiqué, `n` = notion) |
| Projets | `#projets` | `content/<langue>/projects.json` |
| Cours | `#cours` | `courses.intro`, `courses.groups[]` (icône `network`/`automation`/`shield`, `title`, `modules[]` avec `title`/`text`) |
| Parcours | `#parcours` | `path.phases[]` (`key` `past`/`present`/`future`, `label`, `items[]` avec `date`, `state` `done`/`current`/`future`, `status` optionnel, `title`, `text` optionnel), `path.certs[]` (`state`, `status`, `meta`, `progress` optionnel), `path.langs[]` |
| Objectifs | `#objectifs` | `goals.swot` (4 quadrants `strengths`/`weaknesses`/`opportunities`/`threats` avec `code`, `title`, `sub`, `items[]`), `goals.smart` (`statement`, `rows[]`, `vision`), `goals.plan` (`when_label`, `result_label`, `steps[]` avec `title`, `text`, `when`, `result`) |
| Contact | `#contact` | `contact.headline`, `contact.lead`, `contact.status` |

S’y ajoutent `ui` (navigation à 7 entrées, libellés des contrôles), `hero` (rôle, accroche, `chips`, 4 étapes de méthode), `footer` (`location` pour la ligne de copyright), les métadonnées (`meta.title`, `meta.description`) et `terminal` (messages d’accueil, aide, sorties des commandes).

Les trois fichiers doivent garder la même structure. Les libellés de section (`kicker`) sont numérotés `01` à `07` ; en arabe, les titres et libellés de section utilisent la police arabe à la place de la police monospace.

### `content/<langue>/projects.json`

- `incident` : fiche de ticket mise en avant (identifiant, statut, type, catégorie, résumé, lignes du détail, lien).
- `items` : les autres projets, avec `id`, `ticket`, `type`, `category` (`support`, `network`, `automation`), `summary`, `tags`, `image` (`file`, `width`, `height`, `alt`, `caption`), `pipeline` optionnel et `link`.
- `filters` : boutons de filtre (`all`, `support`, `network`, `automation`).

Les identifiants de `project_order` et de `filters` doivent rester cohérents avec `projects.json` ; le compteur de résultats est mis à jour automatiquement (singulier/pluriel géré par langue).

### Images

- Remplacer les fichiers de `assets/img/` en conservant les noms, ou mettre à jour `image.file` et les dimensions `width`/`height` dans les trois `projects.json`.
- `assets/img/og-image.png` : image de partage 1200 × 630 px.
- `assets/img/favicon.svg` : icône de l’onglet.

### CV

Remplacer `CV_Anas_Ait_Elasri.pdf` par le nouveau PDF, ou changer le nom dans `shared.json` (`cv`) après avoir renommé le fichier.

## Activer les liens « Voir le fichier du projet »

Les liens de projets sont volontairement désactivés : dans les trois `projects.json`, `link.url` est vide, et `build.py` insère alors un commentaire HTML à la place du bouton.

Pour activer un lien, renseigner `link.url` et `link.label` (par exemple `https://github.com/…`, `https://…/rapport.pdf`, ou un PDF ajouté au site), puis relancer `python build.py`. Les URL `http(s)` s’ouvrent dans un nouvel onglet avec `rel="noopener noreferrer"`. Pour un fichier local, utiliser de préférence une URL absolue `https://…` ; sinon, tenir compte du chemin relatif de chaque page (`fichier.pdf` depuis la page FR, `../fichier.pdf` depuis EN/AR). Le champ `link` de l’incident suit la même règle.

## Terminal (superposition optionnelle)

Bouton `>_` dans l’en-tête (bureau) ou « Ouvrir le terminal » (mobile / hero). Commandes :

| Commande | Effet |
| --- | --- |
| `help` | Liste des commandes |
| `whoami` | Présentation en une ligne |
| `status` | Diplôme, objectif professionnel, mobilité |
| `skills` | Compétences groupées |
| `projects` | Liste numérotée des projets |
| `open <1-4>` | Ferme le terminal, réinitialise les filtres, défile et place le focus sur le projet |
| `contact` | E-mail, LinkedIn, mobilité |
| `cv` | Ouvre le CV PDF dans un nouvel onglet |
| `theme dark\|light\|auto` | Change le thème et l’enregistre |
| `lang fr\|en\|ar` | Navigue vers la version choisie |
| `clear` | Vide la sortie |
| `exit` | Ferme le terminal |

Fonctions : historique (flèches ↑/↓, 100 entrées max.), complétion Tab (commandes et arguments), écho échappé en texte brut (pas d’injection HTML), fermeture par Échap, bouton, clic sur le fond ou `exit`, focus rendu au déclencheur. Le terminal s’ouvre en `<dialog>` modal ; le reste de la page est verrouillé en défilement.

## Thème, mouvement et impression

- **Thème** : `Auto` par défaut (suit `prefers-color-scheme`, sombre sinon) ; choix `Cyber` (sombre) ou `Clair`. Préférence stockée dans `localStorage` sous `anas-theme`. Un script en tête de page applique le thème avant le premier rendu pour éviter tout flash.
- **Mouvement** : `Système` par défaut ou `Réduit` (`localStorage` `anas-motion`). Respecte aussi `prefers-reduced-motion: reduce` : animations désactivées, étapes de méthode statiques, contenu immédiatement visible.
- **Impression** : feuille noir sur blanc indépendante du thème actif ; masque la navigation et les contrôles, déploie les blocs `<details>` (fiche incident) pendant l’impression, puis les referme.
- **Accessibilité** : lien d’évitement, structure sémantique, focus visible, libellés ARIA, navigation clavier, `aria-current` sur la section active, annonce du compteur de projets, contrastes élevés dans les deux thèmes.
- **RTL** : la page arabe utilise `dir="rtl"`, la police IBM Plex Sans Arabic auto-hébergée, des icônes et une mise en page adaptées ; les extraits de code/terminal restent en LTR.

## Déploiement GitHub Pages

1. Créer le dépôt (ou réutiliser un dépôt de site personnel) et y copier **le contenu de ce dossier** (pas le dossier parent), y compris `.nojekyll`, `assets/`, `content/`, `en/`, `ar/`, `index.html`, le CV et `build.py`.
2. Pousser sur la branche `main`.
3. Dans le dépôt : **Settings → Pages → Build and deployment → Deploy from a branch**, choisir `main` et `/ (root)`, puis enregistrer.
4. Attendre le déploiement, puis vérifier les trois URL. Tous les liens internes sont relatifs : le site fonctionne à la racine d’un domaine comme dans un sous-chemin (`https://utilisateur.github.io/depot/`).

Le site peut aussi être déposé tel quel sur Netlify, Cloudflare Pages, Vercel ou tout hébergement statique.

### Après avoir fixé l’URL définitive

Le thème n’impose pas de domaine. Une fois l’adresse connue, mettre à jour `build_page()` dans `build.py` pour ajouter, dans le `<head>` des trois pages :

- les URL absolues `og:image` et `twitter:image` (les robots sociaux n’acceptent pas les chemins relatifs) ;
- les balises `canonical` et `alternate hreflang` (`fr`, `en`, `ar`, plus `x-default`) ;
- éventuellement `og:url`.

Puis relancer `python build.py`. On peut aussi ajouter un `sitemap.xml` et un `robots.txt` si nécessaire.

## Vérifications

- `python build.py` génère les trois pages sans erreur ; `node --check assets/js/main.js` valide la syntaxe JS.
- Les JSON sont valides, les pages n’ont pas d’ID dupliqué ni de balise non fermée, et toutes les références locales (CSS, JS, polices, images, CV) existent.
- Parcours Playwright (Edge headless) : 79 vérifications bureau et 40 vérifications mobile/langues/RTL, toutes réussies — thème et persistance, mouvement réduit, navigation active (7 sections), révélations au défilement, filtres, copie e-mail (succès et échec), impression, terminal (commandes, historique, Tab, échappement XSS, focus, fermeture), liens de langue, compteurs, conformité du contenu FR/EN/AR (cours, phases du parcours, certifications, SWOT, SMART, plan d’action, contact, pied de page), absence de débordement horizontal et zéro erreur console.
