from mancala_board import MancalaBoard

MAX = 1   
MIN = -1 

class Game:
    def __init__(self, humanside=None):
        """
        humanside : 'player1' ou 'player2' (côté choisi par l'utilisateur HUMAIN).
        COMPUTER est automatiquement l'autre côté.

        Si humanside est None : mode IA vs IA,
        on garde la convention HUMAN = player1, COMPUTER = player2.
        """
        self.state = MancalaBoard()

        if humanside is None:
            self.playerSide = {
                'HUMAN': 'player1',
                'COMPUTER': 'player2'
            }
        else:
            if humanside == 'player1':
                self.playerSide = {
                    'HUMAN': 'player1',
                    'COMPUTER': 'player2'
                }
            else:
                self.playerSide = {
                    'HUMAN': 'player2',
                    'COMPUTER': 'player1'
                }

        # Heuristique utilisée par evaluate() en mode HUMAIN vs IA
        # "simple" = h1 (équation (1) du projet)
        # "strong" = h2 (heuristique plus avancée)
        self.currentHeuristic = "simple"

        # Heuristiques pour mode IA vs IA :
        # IA1 = player1, IA2 = player2
        self.ia1_heuristic = "simple"
        self.ia2_heuristic = "simple"

    # ---------- Choix des heuristiques IA1 / IA2 (IA vs IA) ----------

    def set_ia1_heuristic(self, h: str):
        if h not in ("simple", "strong"):
            raise ValueError("Heuristique inconnue pour IA1 (simple/strong)")
        self.ia1_heuristic = h

    def set_ia2_heuristic(self, h: str):
        if h not in ("simple", "strong"):
            raise ValueError("Heuristique inconnue pour IA2 (simple/strong)")
        self.ia2_heuristic = h

    # ---------- Fin de partie / gagnant ----------

    def gameOver(self) -> bool:
        """
        Vrai si toutes les fosses d'un des joueurs sont vides.
        La collecte finale est faite dans MancalaBoard.doMove.
        """
        p1empty = all(self.state.board[p] == 0 for p in self.state.p1_pits)
        p2empty = all(self.state.board[p] == 0 for p in self.state.p2_pits)
        return p1empty or p2empty

    def findWinner(self):
        """
        Compare les deux magasins et retourne (gagnant, score).
        gagnant ∈ {'HUMAN', 'COMPUTER', 'DRAW'}
        score   = |store_gagnant - store_perdant|
        """
        humanside = self.playerSide['HUMAN']
        compside  = self.playerSide['COMPUTER']

        human_store = '1' if humanside == 'player1' else '2'
        comp_store  = '1' if compside  == 'player1' else '2'

        human_score = self.state.board[human_store]
        comp_score  = self.state.board[comp_store]

        if human_score > comp_score:
            return 'HUMAN', human_score - comp_score
        elif comp_score > human_score:
            return 'COMPUTER', comp_score - human_score
        else:
            return 'DRAW', 0

    # ---------- Heuristique h1 = projet (équation 1) ----------

    def heuristic_simple(self) -> int:
        """
        h1 : heuristique du projet (équation (1)) :

        value(n) = nbSeedsStore(playerSide[COMPUTER])
                   - nbSeedsStore(playerSide[HUMAN])
        """
        compside  = self.playerSide['COMPUTER']
        humanside = self.playerSide['HUMAN']

        comp_store  = '1' if compside  == 'player1' else '2'
        human_store = '1' if humanside == 'player1' else '2'

        return self.state.board[comp_store] - self.state.board[human_store]

    # ---------- Heuristique h2 = forte, très avantageuse ----------

    def heuristic_strong(self) -> int:
        """
        h2 : heuristique renforcée, toujours vue du point de vue de COMPUTER (MAX).

        Combinaison agressive :
        - 15 * (différence magasins)
        - 4  * (différence graines sur les fosses)
        - 3  * (captures possibles pour COMPUTER)
        - 2  * (captures possibles pour l'adversaire, en négatif)
        - 2  * (tours supplémentaires possibles pour COMPUTER)
        - 1  * (mobilité : nb de coups possibles)
        """
        board = self.state.board
        max_side = self.playerSide['COMPUTER']   # 'player1' ou 'player2'

        if max_side == 'player1':
            my_pits  = self.state.p1_pits
            op_pits  = self.state.p2_pits
            my_store, op_store = '1', '2'
        else:
            my_pits  = self.state.p2_pits
            op_pits  = self.state.p1_pits
            my_store, op_store = '2', '1'

        # 1) Différence magasins (score direct)
        store_diff = board[my_store] - board[op_store]

        # 2) Différence de graines sur les fosses
        my_side = sum(board[p] for p in my_pits)
        op_side = sum(board[p] for p in op_pits)
        side_diff = my_side - op_side

        # 3) Mobilité (nombre de coups possibles)
        my_moves = sum(1 for p in my_pits if board[p] > 0)
        op_moves = sum(1 for p in op_pits if board[p] > 0)
        mobility = my_moves - op_moves

        # 4) Opportunités de tour supplémentaire pour COMPUTER :
        # on approxime en comptant les fosses proches du magasin
        extra_turn_chances = 0
        # pour player1, fosses proches du magasin : E, F ; pour player2 : G, H
        if max_side == 'player1':
            near_store_pits = ('E', 'F')
        else:
            near_store_pits = ('G', 'H')
        for p in near_store_pits:
            if board[p] >= 1:
                extra_turn_chances += 1

        # 5) Opportunités de capture pour COMPUTER (positionnelles, approximatives) :
        capture_chances_me = 0
        capture_chances_opp = 0
        opp_map = self.state.opposite

        # a) cases où une capture est facilement possible pour COMPUTER :
        for p in my_pits:
            if board[p] == 0:
                opp_p = opp_map[p]
                if board[opp_p] > 0:
                    capture_chances_me += 1

        # b) cases où une capture est facile pour l'adversaire :
        for p in op_pits:
            if board[p] == 0:
                opp_p = opp_map[p]
                if board[opp_p] > 0:
                    capture_chances_opp += 1

        return (
            15 * store_diff +
            4  * side_diff +
            1  * mobility +
            2  * extra_turn_chances +
            3  * capture_chances_me -
            2  * capture_chances_opp
        )

    # ---------- Fonction d’évaluation (HUMAIN vs IA) ----------

    def evaluate(self) -> int:
        """
        Fonction d’évaluation utilisée par Minimax Alpha‑Bêta
        en mode HUMAIN vs IA (COMPUTER = MAX = 1).

        Toujours du point de vue de COMPUTER.
        - "simple" : h1 = heuristique du projet (équation 1).
        - "strong" : h2 = heuristique agressive.
        """
        if self.currentHeuristic == "strong":
            return self.heuristic_strong()
        else:
            return self.heuristic_simple()

    # ---------- Évaluation pour IA vs IA ----------

    def evaluate_for_side(self, side: str) -> int:
        """
        Pour le mode IA vs IA :
        - side = 'player1'  -> IA1 (ia1_heuristic)
        - side = 'player2'  -> IA2 (ia2_heuristic)

        On choisit h1 ou h2 selon ce côté, mais la valeur est toujours
        interprétée comme “vue du point de vue de COMPUTER (MAX)”.
        """
        if side == 'player1':
            h = self.ia1_heuristic
        else:
            h = self.ia2_heuristic

        old = self.currentHeuristic
        self.currentHeuristic = h
        v = self.evaluate()
        self.currentHeuristic = old
        return v

    # ---------- Affichage console (debug) ----------

    def print_board(self, last_move_player: str, last_move_pit: str):
        b = self.state.board
        print("--------------------------------------------------")
        print(f"Coup joué par {last_move_player} sur la fosse {last_move_pit}")
        print(f"Magasin 1 (Player1) = {b['1']}  |  Magasin 2 (Player2) = {b['2']}")
        print("Fosses Player1 (A–F) : ", end="")
        print(" ".join(f"{p}:{b[p]}" for p in self.state.p1_pits))
        print("Fosses Player2 (G–L) : ", end="")
        print(" ".join(f"{p}:{b[p]}" for p in self.state.p2_pits))
        print("--------------------------------------------------")
