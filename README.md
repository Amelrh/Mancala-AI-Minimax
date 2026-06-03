#  Mancala AI — Minimax Alpha-Beta

> **Jeu de Mancala avec Intelligence Artificielle (Minimax + Élagage Alpha-Bêta)**  
> Python · Pygame · Minimax · Heuristiques

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python)
![Pygame](https://img.shields.io/badge/Pygame-GUI-green)
![AI](https://img.shields.io/badge/AI-Minimax%20Alpha--Beta-purple)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

##  Description

Implémentation complète du jeu de stratégie **Mancala** avec une intelligence artificielle basée sur l'algorithme **Minimax avec élagage Alpha-Bêta**. Le projet propose une interface graphique Pygame et deux modes de jeu : **Humain vs IA** et **IA vs IA**, chacun avec le choix entre deux heuristiques d'évaluation.

---

##  Fonctionnalités

- 🎮 **Mode Humain vs Computer** — l'utilisateur joue contre l'IA
- 🤖 **Mode Computer vs Computer** — deux IA s'affrontent avec des heuristiques différentes
- 🧠 **Deux heuristiques IA** :
  - `h1` (simple) — différence des magasins
  - `h2` (strong) — heuristique avancée multi-critères
- ⏱️ **Limite de temps par tour** — 15 secondes
- 🎨 **Interface graphique Pygame** — plateau visuel avec graines animées
- 📟 **Mode console** disponible via `main.py`
- ♟️ Toutes les règles implémentées : captures, tours supplémentaires, collecte finale

---

##  Intelligence Artificielle

### Algorithme — Minimax Alpha-Bêta

L'IA utilise l'algorithme **Minimax avec élagage Alpha-Bêta** conforme au pseudo-code du sujet :

```
MinimaxAlphaBetaPruning(game, player, depth, α, β)
  if gameOver or depth==1 or temps_dépassé → return evaluate()
  if player == MAX (COMPUTER):
      pour chaque coup possible:
          valeur = MinimaxAlphaBeta(enfant, MIN, depth-1, α, β)
          si valeur ≥ β → coupure beta
          α = max(α, valeur)
  if player == MIN (HUMAN):
      pour chaque coup possible:
          valeur = MinimaxAlphaBeta(enfant, MAX, depth-1, α, β)
          si valeur ≤ α → coupure alpha
          β = min(β, valeur)
```

### Heuristique h1 — Simple (équation du projet)

```
value(n) = store(COMPUTER) - store(HUMAN)
```

### Heuristique h2 — Strong (multi-critères)

```
value(n) = 15 × (store_diff)
         + 4  × (seeds_pits_diff)
         + 1  × (mobilité)
         + 2  × (tours supplémentaires possibles)
         + 3  × (captures possibles pour COMPUTER)
         - 2  × (captures possibles pour l'adversaire)
```

### Profondeurs de recherche

| Heuristique | Profondeur (Humain vs IA) | Profondeur (IA vs IA) |
|-------------|--------------------------|----------------------|
| h1 simple   | 5                        | 5                    |
| h2 strong   | 7                        | 5 + bonus interne    |

---

##  Règles du Mancala implémentées

- **Plateau** : 12 fosses (A–F pour Player1, G–L pour Player2) + 2 magasins
- **Départ** : 4 graines par fosse, magasins à 0
- **Distribution** : sens antihoraire, en sautant le magasin adverse
- **Tour supplémentaire** : si la dernière graine tombe dans le magasin du joueur
- **Capture** : si la dernière graine tombe dans une fosse vide de son côté, et que la fosse opposée n'est pas vide
- **Fin de partie** : quand toutes les fosses d'un côté sont vides → l'autre joueur ramasse ses graines restantes

---

## 🗂️ Structure du projet

```
Mancala-game/
│
├── 📄 main.py             # Mode console (Humain vs IA / IA vs IA)
├── 📄 mancala_ui.py       # Interface graphique Pygame (point d'entrée GUI)
├── 📄 game.py             # Logique de jeu + heuristiques h1 et h2
├── 📄 mancala_board.py    # Représentation du plateau + règles (doMove)
├── 📄 play.py             # Algorithmes Minimax Alpha-Bêta + gestion des tours
│
└── 📁 backend/            # Assets graphiques
    ├── background.jpg
    ├── seed.png
    ├── plateau.png
    ├── titre.png
    └── *.ttf              # Polices personnalisées
```

---

##  Installation

### Prérequis

```
Python >= 3.11
```

### Installer les dépendances

```bash
pip install pygame
```

---

##  Utilisation

### Mode interface graphique (recommandé)

```bash
cd backend
python mancala_ui.py
```

L'interface vous guide à travers :
1. **Écran titre** → cliquez JOUER
2. **Choix du mode** → Humain vs Computer OU Computer vs Computer
3. **Choix de l'heuristique** → FAIBLE (h1) ou FORTE (h2)
4. **Partie** → cliquez sur une fosse pour jouer (mode Humain)

### Mode console

```bash
cd backend
python main.py
```

Suivez les instructions dans le terminal pour choisir le mode, le côté et l'heuristique.

---

##  Écrans de l'interface

| Écran | Description |
|-------|-------------|
| Titre | Écran d'accueil avec bouton JOUER |
| Mode | Choix entre Humain vs IA ou IA vs IA |
| Heuristiques | Sélection de h1 ou h2 pour chaque IA |
| Plateau | Jeu en temps réel avec timer, graines et messages |

---

##  Architecture logicielle

```
MancalaBoard   →   état du plateau, règles (doMove, possibleMoves)
     ↑
   Game        →   heuristiques h1/h2, évaluation, détection fin de partie
     ↑
   Play        →   Minimax Alpha-Bêta, tours Humain/IA/IA vs IA
     ↑
 MancalaUI     →   interface Pygame, navigation entre écrans
```

---

