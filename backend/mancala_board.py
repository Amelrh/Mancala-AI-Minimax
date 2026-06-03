# mancala_board.py

class MancalaBoard:
    def __init__(self):
        """
        Plateau Mancala :
        - 12 fosses : A–F pour Player1, G–L pour Player2
        - 2 magasins : '1' pour Player1, '2' pour Player2
        - 4 graines par fosse au départ, magasins à 0.
        """
        self.board = {
            'A': 4, 'B': 4, 'C': 4, 'D': 4, 'E': 4, 'F': 4, '1': 0,
            'G': 4, 'H': 4, 'I': 4, 'J': 4, 'K': 4, 'L': 4, '2': 0
        }

        # Fosses de chaque joueur
        self.p1_pits = ('A', 'B', 'C', 'D', 'E', 'F')
        self.p2_pits = ('G', 'H', 'I', 'J', 'K', 'L')

        # Fosse opposée pour la règle de capture
        self.opposite = {
            'A': 'L', 'B': 'K', 'C': 'J', 'D': 'I', 'E': 'H', 'F': 'G',
            'G': 'F', 'H': 'E', 'I': 'D', 'J': 'C', 'K': 'B', 'L': 'A'
        }

        # Ordre circulaire (sens antihoraire) pour la distribution
        # On inclut toujours son propre magasin, on saute toujours le magasin adverse. [web:60][web:66]
        self.next_pit = {
            'A': 'B', 'B': 'C', 'C': 'D', 'D': 'E', 'E': 'F', 'F': '1', '1': 'G',
            'G': 'H', 'H': 'I', 'I': 'J', 'J': 'K', 'K': 'L', 'L': '2', '2': 'A'
        }

    # ------------------- Coups possibles -------------------

    def possibleMoves(self, player: str):
        """
        Retourne la liste des fosses jouables pour 'player'.
        player = 'player1' -> fosses A–F
        player = 'player2' -> fosses G–L

        On ne retourne que les fosses qui contiennent au moins 1 graine.
        """
        if player == 'player1':
            pits = self.p1_pits
        else:
            pits = self.p2_pits

        return [p for p in pits if self.board[p] > 0]

    # ------------------- Exécution d'un coup -------------------

    def doMove(self, player: str, pit: str):
        """
        Exécute un coup pour 'player' à partir de la fosse 'pit'.

        Règles implémentées : [web:60][web:157]
        - Un joueur ne peut jouer que sur ses fosses (A–F ou G–L).
        - Un joueur ne peut pas choisir une fosse vide.
        - Il ramasse toutes les graines de la fosse choisie.
        - Il distribue les graines une par une en sens antihoraire (next_pit).
        - Il ne dépose jamais dans le magasin adverse (on le saute).
        - Si la dernière graine tombe dans une fosse vide de SON côté et que
          la fosse opposée contient des graines, il capture :
            * cette graine
            * + toutes les graines de la fosse opposée
          et les met dans son magasin.
        - Si la dernière graine tombe dans son magasin, il rejoue (extra_turn = True).
        - Après le coup, si toutes les fosses d'un joueur sont vides,
          l'autre ramasse toutes ses graines restantes dans son magasin.

        Retourne (last_pit, extra_turn).
        """
        # Vérification côté valide
        if player == 'player1':
            if pit not in self.p1_pits:
                raise ValueError("Player1 ne peut jouer que sur A–F")
            my_pits = self.p1_pits
            my_store = '1'
            opp_store = '2'
        else:
            if pit not in self.p2_pits:
                raise ValueError("Player2 ne peut jouer que sur G–L")
            my_pits = self.p2_pits
            my_store = '2'
            opp_store = '1'

        seeds = self.board.get(pit, 0)
        if seeds <= 0:
            raise ValueError("Fosse vide, coup impossible")

        # Ramasser toutes les graines de la fosse choisie
        self.board[pit] = 0

        current = pit
        # Distribution en sens antihoraire
        while seeds > 0:
            current = self.next_pit[current]

            # Ne jamais déposer dans le magasin adverse [web:66][web:155]
            if current == opp_store:
                current = self.next_pit[current]

            self.board[current] += 1
            seeds -= 1

        last_pit = current
        extra_turn = False

        # Cas 1 : dernière graine dans le magasin du joueur -> rejoue
        if last_pit == my_store:
            extra_turn = True

        # Cas 2 : dernière graine dans une fosse vide de son côté -> capture
        elif last_pit in my_pits and self.board[last_pit] == 1:
            opp_pit = self.opposite[last_pit]
            if self.board[opp_pit] > 0:
                captured = self.board[opp_pit] + self.board[last_pit]
                self.board[opp_pit] = 0
                self.board[last_pit] = 0
                self.board[my_store] += captured

        # Fin de partie : si un côté est vide, l'autre ramasse ses graines restantes [web:60][web:157]
        if all(self.board[p] == 0 for p in self.p1_pits):
            reste = sum(self.board[p] for p in self.p2_pits)
            self.board['2'] += reste
            for p in self.p2_pits:
                self.board[p] = 0

        elif all(self.board[p] == 0 for p in self.p2_pits):
            reste = sum(self.board[p] for p in self.p1_pits)
            self.board['1'] += reste
            for p in self.p1_pits:
                self.board[p] = 0

        return last_pit, extra_turn
