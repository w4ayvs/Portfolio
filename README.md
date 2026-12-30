# Portfolio d'Anas Ait Elasri

Site statique (un seul fichier `index.html`), prêt pour GitHub Pages.

## Avant de publier
1. Mets ton CV final dans ce dossier, nommé exactement `CV_Anas_AitElasri.pdf`.
2. Crée un dossier `images/` et ajoute tes captures d'écran :
   - `packet-tracer.png`
   - `wireshark.png`
   - `automatisation.png`
   Si une image est absente, son emplacement disparaît automatiquement.
3. Pour afficher un lien de projet (GitHub, etc.) : dans `index.html`, trouve `<a class="projet-lien" href="#" hidden>`,
   retire `hidden` et remplace `#` par l'adresse du projet.
4. Vérifie les niveaux de langue (A2 / A2) et les certifications (statut « en cours »). Mets à jour si besoin.
5. Sécurité : ne publie jamais de clé d'API, de mot de passe, d'adresse IP réelle ni de données de clients,
   ni dans le site, ni dans tes dépôts (supprime les clés des workflows n8n avant de les exporter).

## Publier sur GitHub Pages
1. Crée un compte sur github.com si besoin.
2. Crée un dépôt public nommé `TON-PSEUDO.github.io`.
3. Dépose `index.html`, `CV_Anas_AitElasri.pdf` et le dossier `images/` (bouton « Add file » puis « Upload files »).
4. Va dans Settings, puis Pages, choisis la branche `main` et le dossier `/ (root)`, puis Save.
5. Après 1 à 2 minutes, le site est en ligne sur `https://TON-PSEUDO.github.io`.

## Modifier le site
Ouvre `index.html` avec un éditeur de texte (le Bloc-notes suffit, ou VS Code) : le texte est en français,
organisé par sections (À propos, Compétences, Projets, Parcours, Contact).

## Deux versions du site
- `index.html` : version **simulation d'entretien** (candidat diplômé, orienté support IT / Help Desk, mobile Kénitra, Rabat et Casablanca,
  certifications Cisco et Cybersecurity Fundamentals « terminées »).
- `index_reel.html` : version **réelle** (formation « en cours », certifications « en cours », sans mention de mobilité).
Pour publier la version réelle : renomme `index_reel.html` en `index.html` (remplace l'autre) avant de déposer les fichiers sur GitHub.
Ne publie jamais en ligne la version simulation comme si elle était vraie.
