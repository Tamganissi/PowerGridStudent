
import io
import os
import sys
import unittest
from contextlib import redirect_stdout

# Permet de lancer ce fichier directement (bouton ▶ de VS Code) :
# les modules du projet se trouvent dans le dossier parent
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

try:
    import xmlrunner
except ImportError:  # module absent : on garde l'affichage unittest classique
    xmlrunner = None

from Reseau import Reseau
from Terrain import Terrain, Case

class TestReseau(unittest.TestCase):

    def test_definition_entree(self):
        r = Reseau()
        self.assertEqual(r.noeud_entree, -1)
        r.ajouter_noeud(3, (0, 0))
        r.definir_entree(3)
        self.assertEqual(r.noeud_entree, 3)
        # Un noeud inexistant ne peut pas devenir l'entrée
        r.definir_entree(7)
        self.assertEqual(r.noeud_entree, -1)

    def test_ajout_noeud(self):
        r = Reseau()
        self.assertTrue(r.ajouter_noeud(0, (1, 2)))
        self.assertEqual(r.noeuds[0], (1, 2))
        # Clé négative refusée
        self.assertFalse(r.ajouter_noeud(-1, (0, 0)))
        self.assertNotIn(-1, r.noeuds)
        # Clé non entière refusée
        self.assertFalse(r.ajouter_noeud("1", (0, 0)))
        # Clé déjà existante refusée, le noeud d'origine est conservé
        self.assertFalse(r.ajouter_noeud(0, (5, 5)))
        self.assertEqual(r.noeuds[0], (1, 2))
        self.assertEqual(len(r.noeuds), 1)

    def test_ajout_arc(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        # L'arc est stocké avec la plus petite clé en premier
        self.assertTrue(r.ajouter_arc(1, 0))
        self.assertEqual(r.arcs, [(0, 1)])
        # Arc déjà présent (dans un sens ou dans l'autre) refusé
        self.assertFalse(r.ajouter_arc(0, 1))
        self.assertFalse(r.ajouter_arc(1, 0))
        # Noeud inexistant ou boucle sur un même noeud refusés
        self.assertFalse(r.ajouter_arc(0, 5))
        self.assertFalse(r.ajouter_arc(0, 0))
        self.assertEqual(r.arcs, [(0, 1)])

    def test_validation_sans_entree(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        self.assertFalse(r.valider_reseau())

    def test_validation_arc_non_voisin(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 2))
        r.definir_entree(0)
        r.ajouter_arc(0, 1)
        self.assertFalse(r.valider_reseau())

    def test_distribution_entree_mal_placee(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 1))
        r.ajouter_noeud(1, (0, 0))
        r.definir_entree(0)
        r.ajouter_arc(0, 1)
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.CLIENT]]
        self.assertFalse(r.valider_distribution(t))

    def test_calcul_cout(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (0, 2))
        r.ajouter_arc(0, 1)
        r.ajouter_arc(1, 2)
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.OBSTACLE, Case.CLIENT]]
        # 2 arcs x 1.5 + entrée 1 + obstacle 2 + client 1
        self.assertEqual(r.calculer_cout(t), 7)

    def test_afficher(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 1))
        r.definir_entree(0)
        r.ajouter_arc(0, 1)
        r.ajouter_arc(1, 2)
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            r.afficher()
        self.assertEqual(sortie.getvalue(), "E-o\n  |\n  o\n3 noeuds, 2 arcs\n")

    def test_afficher_avec_terrain(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.OBSTACLE, Case.VIDE, Case.CLIENT]]
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            r.afficher_avec_terrain(t)
        self.assertEqual(sortie.getvalue(), "ET~C\n")

    def test_validation_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        self.assertTrue(r.valider_reseau())

    def test_validation_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)

        self.assertFalse(r.valider_reseau())

    def test_distribution_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.VIDE, Case.CLIENT],
        ]

        self.assertTrue(r.valider_distribution(t))

    def test_distribution_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]

        self.assertFalse(r.valider_distribution(t))

if __name__ == "__main__":
    if xmlrunner:
        unittest.main(testRunner=xmlrunner.XMLTestRunner(output=os.path.join(RACINE, "test-reports")))
    else:
        unittest.main()

