# play.py
# Gestion des tours, Minimax Alpha-Bêta, HUMAN vs IA et IA vs IA

import copy
import math
import time

from game import Game, MAX, MIN   # MAX = +1 (COMPUTER), MIN = -1 (HUMAN)


class Play:
    def __init__(self, game: Game,
                 max_depth_h1: int = 5,
                 max_depth_h2: int = 7,
                 time_limit: int = 15):
        """
        game         : instance de Game
        max_depth_h1 : profondeur max pour heuristique simple (h1 : projet)
        max_depth_h2 : profondeur max pour heuristique strong (h2)
        time_limit   : temps max par tour (secondes)
        """
        self.game = game
        self.max_depth_h1 = max_depth_h1
        self.max_depth_h2 = max_depth_h2
        self.time_limit = time_limit

    # ------------------- TOUR HUMAIN (console) -------------------
    def humanTurn(self):
        """
        Tour de l'utilisateur (HUMAN) en mode console.
        Utilisé seulement si tu veux un mode texte.
        """
        side = self.game.playerSide['HUMAN']  # 'player1' ou 'player2'
        pits = self.game.state.p1_pits if side == 'player1' else self.game.state.p2_pits

        start_time = time.time()
        extra_turn = True

        while extra_turn and not self.game.gameOver():
            if time.time() - start_time > self.time_limit:
                print("Temps dépassé pour HUMAN, tour perdu.")
                break

            print("Votre côté :", pits)
            move = input("Choisissez une fosse (lettre) : ").strip().upper()

            if time.time() - start_time > self.time_limit:
                print("Temps dépassé pour HUMAN, tour perdu.")
                break

            if move not in pits:
                print("Fosse invalide (pas sur votre côté).")
                continue
            if self.game.state.board.get(move, 0) == 0:
                print("Fosse vide, choisissez une autre.")
                continue

            try:
                _, extra_turn = self.game.state.doMove(side, move)
                self.game.print_board("HUMAN", move)
                if extra_turn and not self.game.gameOver():
                    print("Vous rejouez (dernière graine dans votre magasin).")
            except ValueError as e:
                print("Erreur:", e)
                extra_turn = True

    # ------------------- TOUR COMPUTER (HUMAN vs IA) -------------------
    def computerTurn(self):
        """
        Tour de l'ordinateur (COMPUTER) en mode HUMAIN vs IA.

        Utilise MinimaxAlphaBetaPruning (pseudo-code du projet) avec :
        - evaluate() = h1 si currentHeuristic="simple"
        - evaluate() = h2 si currentHeuristic="strong"
        """
        side = self.game.playerSide['COMPUTER']
        start_time = time.time()

        # Choix de la profondeur initiale selon l’heuristique utilisée par COMPUTER
        if self.game.currentHeuristic == "strong":
            depth = self.max_depth_h2
        else:
            depth = self.max_depth_h1

        value, bestPit = MinimaxAlphaBetaPruning(
            game=self.game,
            player=MAX,          # COMPUTER = MAX = +1
            depth=depth,
            alpha=-math.inf,
            beta=math.inf,
            start_time=start_time,
            time_limit=self.time_limit
        )

        if bestPit is None:
            print("COMPUTER : aucun coup possible.")
            return None

        print(f"COMPUTER joue la fosse {bestPit}")
        _, extra_turn = self.game.state.doMove(side, bestPit)
        self.game.print_board("COMPUTER", bestPit)

        if extra_turn and not self.game.gameOver():
            print("COMPUTER rejoue (dernière graine dans son magasin).")
        return bestPit

    # ------------------- TOUR IA vs IA (IA1 ou IA2) -------------------
    def aiVsAiTurn(self, side: str):
        """
        Un coup pour IA1 ou IA2 en mode IA vs IA.

        side :
        - 'player1' -> IA1, heuristique = game.ia1_heuristic
        - 'player2' -> IA2, heuristique = game.ia2_heuristic
        """
        start_time = time.time()

        value, bestPit = MinimaxAIvsAI(
            game=self.game,
            side=side,
            depth=self.max_depth_h1,   # profondeur de base (bonus interne pour "strong")
            alpha=-math.inf,
            beta=math.inf,
            start_time=start_time,
            time_limit=self.time_limit
        )

        if bestPit is None:
            print(f"{side} : aucun coup possible.")
            return None

        print(f"{side} joue la fosse {bestPit}")
        _, extra_turn = self.game.state.doMove(side, bestPit)
        self.game.print_board(side, bestPit)

        if extra_turn and not self.game.gameOver():
            print(f"{side} rejoue (dernière graine dans son magasin).")
        return bestPit


# ------------------- MINIMAX ALPHA-BETA (HUMAN vs IA) -------------------
def MinimaxAlphaBetaPruning(game: Game, player: int, depth: int,
                            alpha: float, beta: float,
                            start_time: float, time_limit: float):
    """
    Version utilisée pour HUMAIN vs COMPUTER (conforme au pseudo-code du sujet).

    - game       : instance de Game
    - player     : MAX (=1, COMPUTER) ou MIN (=-1, HUMAN)
    - depth      : profondeur restante
    - alpha, beta: bornes pour l'élagage
    - start_time, time_limit : gestion du temps
    """
    # Condition d'arrêt : fin de jeu, profondeur 1 ou temps dépassé
    if game.gameOver() or depth == 1 or (time.time() - start_time > time_limit):
        bestValue = game.evaluate()  # h1 ou h2, vue du COMPUTER (MAX)
        return bestValue, None

    # Noeud MAX : COMPUTER
    if player == MAX:
        bestValue = -math.inf
        bestPit = None
        current_side = game.playerSide['COMPUTER']   # 'player1' ou 'player2'

        for pit in game.state.possibleMoves(current_side):
            child_game = copy.deepcopy(game)
            child_game.state.doMove(current_side, pit)

            value, _ = MinimaxAlphaBetaPruning(
                child_game, MIN, depth - 1, alpha, beta, start_time, time_limit
            )

            if value > bestValue:
                bestValue = value
                bestPit = pit

            if bestValue >= beta:
                break  # coupure beta

            if bestValue > alpha:
                alpha = bestValue

        return bestValue, bestPit

    # Noeud MIN : HUMAN
    else:
        bestValue = math.inf
        bestPit = None
        current_side = game.playerSide['HUMAN']     # 'player1' ou 'player2'

        for pit in game.state.possibleMoves(current_side):
            child_game = copy.deepcopy(game)
            child_game.state.doMove(current_side, pit)

            value, _ = MinimaxAlphaBetaPruning(
                child_game, MAX, depth - 1, alpha, beta, start_time, time_limit
            )

            if value < bestValue:
                bestValue = value
                bestPit = pit

            if bestValue <= alpha:
                break  # coupure alpha

            if bestValue < beta:
                beta = bestValue

        return bestValue, bestPit


# ------------------- MINIMAX IA vs IA (avec avantage pour h2) -------------------
def MinimaxAIvsAI(game: Game, side: str, depth: int,
                  alpha: float, beta: float,
                  start_time: float, time_limit: float):
    """
    Version spéciale pour IA vs IA.

    - side : 'player1' ou 'player2' qui joue au noeud courant.
    - player1 = IA1 -> heuristique game.ia1_heuristic
    - player2 = IA2 -> heuristique game.ia2_heuristic

    On utilise une forme de negamax :
      valeur(position) pour 'side'
      = max_{coups} - valeur(position' pour l'adversaire)

    Et on donne un avantage de profondeur au côté qui utilise "strong" (h2).
    """
    # Choix de l'heuristique pour ce côté
    if side == 'player1':
        current_h = game.ia1_heuristic
    else:
        current_h = game.ia2_heuristic

    # Avantage : si ce côté utilise h2 ("strong"),
    # il cherche un niveau plus profond
    if current_h == "strong" and depth > 1:
        depth_effective = depth + 1
    else:
        depth_effective = depth

    # Conditions d'arrêt avec profondeur effective
    if game.gameOver() or depth_effective == 1 or (time.time() - start_time > time_limit):
        bestValue = game.evaluate_for_side(side)
        return bestValue, None

    bestValue = -math.inf
    bestPit = None

    for pit in game.state.possibleMoves(side):
        child_game = copy.deepcopy(game)
        child_game.state.doMove(side, pit)

        other_side = 'player2' if side == 'player1' else 'player1'

        value, _ = MinimaxAIvsAI(
            child_game,
            side=other_side,
            depth=depth_effective - 1,
            alpha=-beta,
            beta=-alpha,
            start_time=start_time,
            time_limit=time_limit
        )
        value = -value  # negamax

        if value > bestValue:
            bestValue = value
            bestPit = pit

        if bestValue > alpha:
            alpha = bestValue
        if alpha >= beta:
            break  # coupure

    return bestValue, bestPit
