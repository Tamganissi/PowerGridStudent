
from Terrain import Terrain, Case, SYMBOLES
from StrategieReseau import StrategieReseau, StrategieReseauAuto

class Reseau:
    def __init__(self):
        self.strat = StrategieReseauAuto()
        self.noeuds = {}
        self.arcs = []

        self.noeud_entree = -1

    def definir_entree(self, n: int) -> None:
        if n in self.noeuds.keys():
            self.noeud_entree = n
        else:
            self.noeud_entree = -1

    def ajouter_noeud(self, n: int, coords: tuple[int, int]) -> bool:
        # La clé doit être un entier positif qui n'existe pas déjà
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            return False
        if n in self.noeuds:
            return False
        self.noeuds[n] = coords
        return True

    def ajouter_arc(self, n1: int, n2: int) -> bool:
        if n1 > n2:
            tmp = n2
            n2 = n1
            n1 = tmp
        if n1 == n2:
            return False
        if n1 not in self.noeuds.keys() or n2 not in self.noeuds.keys():
            return False
        if (n1, n2) in self.arcs:
            return False
        self.arcs.append((n1, n2))
        return True

    def set_strategie(self, strat: StrategieReseau):
        self.strat = strat

    def _noeuds_relies_entree(self) -> set[int]:
        """Ensemble des noeuds atteignables depuis le noeud d'entrée."""
        if self.noeud_entree not in self.noeuds:
            return set()
        voisins = {n: [] for n in self.noeuds}
        for n1, n2 in self.arcs:
            if n1 in voisins and n2 in voisins:
                voisins[n1].append(n2)
                voisins[n2].append(n1)
        vus = {self.noeud_entree}
        a_visiter = [self.noeud_entree]
        while a_visiter:
            n = a_visiter.pop()
            for v in voisins[n]:
                if v not in vus:
                    vus.add(v)
                    a_visiter.append(v)
        return vus

    def valider_reseau(self) -> bool:
        if self.noeud_entree not in self.noeuds:
            return False
        for n1, n2 in self.arcs:
            if n1 not in self.noeuds or n2 not in self.noeuds:
                return False
            # Deux noeuds reliés doivent occuper des cases voisines
            (l1, c1), (l2, c2) = self.noeuds[n1], self.noeuds[n2]
            if abs(l1 - l2) + abs(c1 - c2) != 1:
                return False
        # Chaque noeud doit être relié (directement ou non) à l'entrée
        return len(self._noeuds_relies_entree()) == len(self.noeuds)

    def valider_distribution(self, t: Terrain) -> bool:
        # Le noeud d'entrée doit être placé sur l'entrée électrique du terrain
        if self.noeud_entree not in self.noeuds:
            return False
        if self.noeuds[self.noeud_entree] != t.get_entree():
            return False
        # Chaque client doit être couvert par un noeud relié à l'entrée
        coords_alimentees = {self.noeuds[n] for n in self._noeuds_relies_entree()}
        return all(client in coords_alimentees for client in t.get_clients())

    def configurer(self, t: Terrain):
        self.noeud_entree, self.noeuds, self.arcs  = self.strat.configurer(t)

    def afficher(self) -> None:
        """Affiche le réseau en ASCII : E = entrée, o = noeud, - et | = arcs."""
        if not self.noeuds:
            print("Réseau vide")
            return
        hauteur = max(l for l, _ in self.noeuds.values()) + 1
        largeur = max(c for _, c in self.noeuds.values()) + 1
        # Grille deux fois plus fine pour pouvoir dessiner les arcs entre les noeuds
        grille = [[" "] * (2 * largeur - 1) for _ in range(2 * hauteur - 1)]
        for n1, n2 in self.arcs:
            if n1 not in self.noeuds or n2 not in self.noeuds:
                continue
            (l1, c1), (l2, c2) = self.noeuds[n1], self.noeuds[n2]
            if abs(l1 - l2) + abs(c1 - c2) != 1:
                continue
            grille[l1 + l2][c1 + c2] = "-" if l1 == l2 else "|"
        for n, (l, c) in self.noeuds.items():
            grille[2 * l][2 * c] = "E" if n == self.noeud_entree else "o"
        for ligne in grille:
            print("".join(ligne).rstrip())
        print("{} noeuds, {} arcs".format(len(self.noeuds), len(self.arcs)))

    def afficher_avec_terrain(self, t: Terrain) -> None:
        coords_noeuds = set(self.noeuds.values())
        # Sur une case occupée par le réseau : T = obstacle traversé, + = case vide
        symboles_reseau = {Case.OBSTACLE: "T", Case.CLIENT: "C", Case.VIDE: "+", Case.ENTREE: "E"}
        for ligne, l in enumerate(t.cases):
            for colonne, c in enumerate(l):
                if (ligne, colonne) in coords_noeuds:
                    print(symboles_reseau[c], end="")
                else:
                    print(SYMBOLES[c], end="")
            print()

    def calculer_cout(self, t: Terrain) -> float:
        cout = 0
        for _ in self.arcs:
            cout += 1.5
        for n in self.noeuds.values():
            if t[n[0]][n[1]] == Case.OBSTACLE:
                cout += 2
            else:
                cout += 1
        return cout
