# Suivi devis et factures (bêta)

Outil de démonstration pour artisans : il montre quels devis et factures relancer et prépare le message à envoyer. Toutes les données (« Jardins du Vallon » et ses clients) sont fictives.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.html` | Toute l'application : page, styles, code et données de démonstration |
| `test_app.py` | Test automatique dans un navigateur (facultatif) |
| `README.md` | Ce mode d'emploi |

## Lancer l'application

Double-cliquez sur `index.html`. Il n'y a rien à installer. Seule la police (Figtree, Google Fonts) est chargée depuis Internet ; sans connexion, une police du système la remplace.

## Mettre en ligne avec GitHub Pages

1. Créez un dépôt sur GitHub, par exemple `suivi-devis`.
2. Choisissez **Add file > Upload files**, déposez les trois fichiers, puis validez avec **Commit changes**.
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

## Règles de relance

- **Devis :** à relancer 7 jours après l'envoi (réglable).
- **Facture :** à relancer dès que l'échéance est dépassée (30 jours par défaut, réglable).
- **Entre deux relances :** 7 jours. Cette valeur est fixe dans le code (fonction `need`).
- **Ton des rappels de facture :** premier, deuxième, puis dernier rappel (fonction `letter`).

## Où modifier

Dans le script de `index.html` :

- `demo` : données fictives et réglages de départ
- `letter` : textes des relances
- `summary` : résumé du lundi
- `:root`, en haut du fichier : couleurs

## Limites

- Rien n'est envoyé automatiquement : les messages et le résumé se copient à la main.
- Les données restent dans le navigateur (`localStorage`). Elles ne sont ni sauvegardées ailleurs ni partagées entre appareils, et vider le navigateur les efface (gardez un fichier de session).
- Il n'y a ni compte ni mot de passe : sur un même navigateur, chacun peut ouvrir toutes les sessions. N'y mettez pas de vraies données de clients.

## Lancer le test

```
pip install playwright
playwright install chromium
python test_app.py
```
