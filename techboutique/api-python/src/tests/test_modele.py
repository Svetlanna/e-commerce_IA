import os
import json
import numpy as np
from tensorflow import keras

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(BASE_DIR, "models")


def test_modele_existe():
    """Vérifie que le fichier du modèle entraîné existe bien."""
    chemin = os.path.join(MODELS_DIR, "modele_recommandation.keras")
    assert os.path.exists(chemin), "Le modèle entraîné n'a pas été sauvegardé"


def test_modele_se_charge_sans_erreur():
    """Vérifie que le modèle sauvegardé peut être rechargé sans erreur."""
    chemin = os.path.join(MODELS_DIR, "modele_recommandation.keras")
    modele = keras.models.load_model(chemin)
    assert modele is not None


def test_modele_predit_une_probabilite_valide():
    """
    Vérifie que la sortie du modèle est bien une probabilité (entre 0 et 1),
    peu importe l'entrée fournie - test de non-régression sur la structure du modèle.
    """
    chemin = os.path.join(MODELS_DIR, "modele_recommandation.keras")
    modele = keras.models.load_model(chemin)

    prediction = modele.predict([np.array([0]), np.array([0])], verbose=0)

    assert prediction.shape == (1, 1), "Le format de sortie du modèle a changé de manière inattendue"
    assert 0 <= prediction[0][0] <= 1, "La prédiction n'est pas une probabilité valide"


def test_mappings_existent_et_sont_coherents():
    """Vérifie que les fichiers de correspondance client/produit existent et ne sont pas vides."""
    with open(os.path.join(MODELS_DIR, "client_to_index.json")) as f:
        client_to_index = json.load(f)
    with open(os.path.join(MODELS_DIR, "produit_to_index.json")) as f:
        produit_to_index = json.load(f)

    assert len(client_to_index) > 0, "Le mapping des clients est vide"
    assert len(produit_to_index) > 0, "Le mapping des produits est vide"