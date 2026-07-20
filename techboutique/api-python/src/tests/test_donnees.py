import pandas as pd
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(BASE_DIR, "src"))
DATA_DIR = os.path.join(BASE_DIR, "data")


def test_matrice_existe():
    """Vérifie que le fichier de matrice a bien été généré."""
    chemin = os.path.join(DATA_DIR, "matrice_client_produit.csv")
    assert os.path.exists(chemin), "La matrice client x produit n'a pas été générée"


def test_matrice_ne_contient_que_des_0_et_1():
    """Vérifie que la matrice ne contient que des valeurs binaires (0 ou 1)."""
    matrice = pd.read_csv(os.path.join(DATA_DIR, "matrice_client_produit.csv"), index_col=0)
    valeurs_uniques = set(matrice.values.flatten())
    assert valeurs_uniques.issubset({0, 1}), f"Valeurs inattendues trouvées : {valeurs_uniques}"


def test_pas_de_valeurs_manquantes():
    """Vérifie qu'il n'y a aucune valeur manquante dans la matrice."""
    matrice = pd.read_csv(os.path.join(DATA_DIR, "matrice_client_produit.csv"), index_col=0)
    assert matrice.isnull().sum().sum() == 0, "Des valeurs manquantes ont été trouvées dans la matrice"


def test_au_moins_un_achat_par_produit_ou_client():
    """
    Vérifie qu'il y a au moins quelques achats enregistrés au total
    (sinon le modèle n'aurait rien à apprendre).
    """
    matrice = pd.read_csv(os.path.join(DATA_DIR, "matrice_client_produit.csv"), index_col=0)
    nb_achats_total = matrice.values.sum()
    assert nb_achats_total > 0, "Aucun achat trouvé dans la matrice, le modèle ne peut pas être entraîné"