import pandas as pd
import numpy as np
import os
import tensorflow as tf
from tensorflow import keras
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)


def charger_matrice():
    """Charge la matrice client x produit préparée à l'étape précédente."""
    matrice = pd.read_csv(os.path.join(DATA_DIR, "matrice_client_produit.csv"), index_col=0)
    return matrice


def transformer_en_exemples(matrice):
    """
    Transforme la matrice (client x produit avec des 0/1) en une liste d'exemples
    d'entraînement : (client_id, produit_id, a_achete).
    C'est le format attendu par un modèle d'embeddings.
    """
    exemples = []
    for client_id in matrice.index:
        for produit_id in matrice.columns:
            a_achete = matrice.loc[client_id, produit_id]
            exemples.append({
                "client_id": client_id,
                "produit_id": int(produit_id),
                "a_achete": a_achete
            })
    return pd.DataFrame(exemples)


def encoder_identifiants(df):
    """
    Les embeddings ont besoin d'indices commençant à 0 et continus (0, 1, 2...),
    pas des id MySQL bruts qui peuvent avoir des trous. On construit donc un mapping.
    """
    clients_uniques = df["client_id"].unique()
    produits_uniques = df["produit_id"].unique()

    client_to_index = {id_: i for i, id_ in enumerate(clients_uniques)}
    produit_to_index = {id_: i for i, id_ in enumerate(produits_uniques)}

    df["client_index"] = df["client_id"].map(client_to_index)
    df["produit_index"] = df["produit_id"].map(produit_to_index)

    return df, client_to_index, produit_to_index


def construire_modele(nb_clients, nb_produits, dimension_embedding=8):
    """
    Construit le modèle de recommandation par embeddings.
    - Une couche d'embedding pour les clients
    - Une couche d'embedding pour les produits
    - Les deux vecteurs sont combinés puis passés dans des couches denses
    - La sortie est une probabilité d'achat (0 à 1)
    """
    entree_client = keras.layers.Input(shape=(1,), name="client_input")
    entree_produit = keras.layers.Input(shape=(1,), name="produit_input")

    embedding_client = keras.layers.Embedding(nb_clients, dimension_embedding)(entree_client)
    embedding_produit = keras.layers.Embedding(nb_produits, dimension_embedding)(entree_produit)

    vecteur_client = keras.layers.Flatten()(embedding_client)
    vecteur_produit = keras.layers.Flatten()(embedding_produit)

    concatenation = keras.layers.Concatenate()([vecteur_client, vecteur_produit])

    x = keras.layers.Dense(16, activation="relu")(concatenation)
    x = keras.layers.Dropout(0.2)(x)
    x = keras.layers.Dense(8, activation="relu")(x)
    sortie = keras.layers.Dense(1, activation="sigmoid")(x)

    modele = keras.Model(inputs=[entree_client, entree_produit], outputs=sortie)
    modele.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])

    return modele


if __name__ == "__main__":
    matrice = charger_matrice()
    print("Matrice chargée :", matrice.shape)

    exemples = transformer_en_exemples(matrice)
    print("Nombre d'exemples générés :", len(exemples))
    print("Répartition achats/non-achats :")
    print(exemples["a_achete"].value_counts())

    exemples, client_to_index, produit_to_index = encoder_identifiants(exemples)

    # Séparation train/test - toujours avant toute normalisation éventuelle
    train, test = train_test_split(exemples, test_size=0.2, random_state=42)

    nb_clients = len(client_to_index)
    nb_produits = len(produit_to_index)

    modele = construire_modele(nb_clients, nb_produits)
    modele.summary()

    historique = modele.fit(
        [train["client_index"], train["produit_index"]],
        train["a_achete"],
        validation_data=([test["client_index"], test["produit_index"]], test["a_achete"]),
        epochs=20,
        batch_size=4,
        verbose=1
    )

    perte, precision = modele.evaluate([test["client_index"], test["produit_index"]], test["a_achete"])
    print(f"\nÉvaluation finale — perte: {perte:.4f}, précision: {precision:.4f}")

    # Sauvegarde du modèle et des mappings (indispensables pour l'API plus tard)
    modele.save(os.path.join(MODELS_DIR, "modele_recommandation.keras"))

    import json
    with open(os.path.join(MODELS_DIR, "client_to_index.json"), "w") as f:
        json.dump({str(k): v for k, v in client_to_index.items()}, f)
    with open(os.path.join(MODELS_DIR, "produit_to_index.json"), "w") as f:
        json.dump({str(k): v for k, v in produit_to_index.items()}, f)

    print("Modèle et mappings sauvegardés dans", MODELS_DIR)