# Cookie Clicker (Pygame)

Un mini-clone de **Cookie Clicker** réalisé avec **Pygame** en POO, en respectant de bonnes pratiques de séparation des responsabilités.
- 3 bâtiments (Grand-mère, Ferme, Usine) produisent automatiquement des cookies.
- Améliorations :
  - +Cookies par clic (upgrade clic)
  - +Production d’un bâtiment donné (upgrade par bâtiment)
  - Multiplicateur global de production
- Menu d’accueil : Nouvelle partie / Charger / Crédits / Quitter
- Sauvegarde/chargement en JSON (`save.json`)
- Classe `Button` réactive : états normal / survol / clic

## Installation
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Contrôles
- **Clic gauche** sur le grand cookie : gagne des cookies (puissance de clic améliorée par l’upgrade clic).
- **Boutons** à droite : acheter des bâtiments (coût croissant).
- **Boutons** en bas : acheter des upgrades (coût croissant).
- **Échap** en jeu : retour au menu.
- **S** en jeu : sauvegarder.
- **L** en jeu : charger.

## Fichiers
- `main.py` — point d’entrée
- `core/ui.py` — classe `Button`
- `core/state.py` — état du jeu, upgrades
- `core/game.py` — écran de jeu
- `core/menu.py` — menu d’accueil & crédits
- `core/save.py` — sauvegarde/chargement
- `models/building.py` — classe `Building`

Bon jeu !
