# Relance — suivi des devis et factures

Pour artisans et petites entreprises : l'application montre quels devis et factures relancer et prépare le message à envoyer. Elle complète le logiciel de facturation, elle ne le remplace pas. Les données de démonstration (« Jardins du Vallon » et ses clients) sont fictives.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.html` | Toute l'application : page, styles, code et données de démonstration |
| `sw.js`, `manifest.webmanifest`, `icon-*.png` | Installation sur téléphone ou ordinateur et usage hors connexion |
| `fonts/` | Police Figtree (licence libre OFL) |
| `test_app.py` | Test automatique dans un navigateur (facultatif) |
| `README.md` | Ce mode d'emploi |

## Lancer l'application

Double-cliquez sur `index.html`. Il n'y a rien à installer et rien n'est chargé depuis un autre site.

## Mettre en ligne avec GitHub Pages

1. Créez un dépôt sur GitHub, par exemple `suivi-devis`.
2. Choisissez **Add file > Upload files**, déposez tous les fichiers et le dossier `fonts`, puis validez avec **Commit changes**.
3. Ouvrez **Settings > Pages**, choisissez **Deploy from a branch**, la branche `main` et le dossier `/ (root)`, puis **Save**.
4. Après quelques minutes, l'adresse du site s'affiche sur cette même page.

Avec un compte GitHub gratuit, le dépôt doit être public : tout le monde peut alors lire le code.

## Une seule version, une session par utilisateur

Tout le monde utilise la même adresse : une mise à jour de `index.html` profite à tous, sans toucher aux données de chacun.

- **Session :** chaque session a ses dossiers et ses réglages. Elle s'enregistre toute seule dans le navigateur. Son nom est celui de l'entreprise (Réglages).
- **Nouvelle session :** crée une session vide.
- **Enregistrer dans un fichier / Ouvrir un fichier :** copie de sauvegarde, ou passage sur un autre appareil. Un fichier ouvert crée toujours une nouvelle session, il n'en remplace aucune.
- **Tout effacer** (à côté d'Annuler) : vide les dossiers de la session ouverte. Se confirme par un second clic et s'annule avec Annuler tant que la page reste ouverte et que la session ne change pas.
- **Supprimer la session :** définitif, sauf si vous avez gardé un fichier.

## Fiches, envoi et export

- **Fiche :** numéro, e-mail, téléphone et note privée, tous facultatifs. Bouton **Modifier** sur chaque ligne.
- **Envoi :** le message s'ouvre dans la messagerie ou dans WhatsApp de l'utilisateur, qui relit et envoie lui-même.
- **IBAN et coordonnées** (Réglages) : ajoutés aux rappels. Un IBAN dont les chiffres de contrôle sont faux est refusé.
- **Export Excel :** tableau CSV de tous les dossiers.
- **Sauvegarde :** un rappel s'affiche sans copie, puis tous les 14 jours.

## Règles de relance

- **Devis :** à relancer 7 jours après l'envoi (réglable).
- **Facture :** à relancer dès que l'échéance est dépassée (30 jours par défaut, réglable).
- **Entre deux relances :** 7 jours (réglable).
- **Ton des rappels de facture :** premier, deuxième, puis dernier rappel (fonction `letter`).

## Où modifier

Dans le script de `index.html` :

- `demo` : données fictives et réglages de départ
- `letter` : textes des relances
- `summary` : résumé du lundi
- `:root`, en haut du fichier : couleurs

## Limites

- Rien n'est envoyé automatiquement : l'utilisateur envoie chaque message.
- Les données restent dans le navigateur (`localStorage`). Elles ne sont ni sauvegardées ailleurs ni partagées entre appareils, et vider le navigateur les efface (gardez un fichier de session).
- Il n'y a ni compte ni mot de passe : sur un même navigateur, chacun peut ouvrir toutes les sessions. À réserver à un appareil personnel ou professionnel protégé.

## Lancer le test

```
pip install playwright
playwright install chromium
python test_app.py
```
