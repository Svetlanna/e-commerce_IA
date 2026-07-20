from flask import Flask, jsonify, request

from flask_cors import CORS
import tensorflow as tf
from tensorflow import keras
import numpy as np
import logging
import time
import json
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(BASE_DIR, "models")

app = Flask(__name__)


logging.basicConfig(
    filename=os.path.join(BASE_DIR, "api.log"),
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

@app.before_request
def avant_requete():
    request.debut_temps = time.time()

@app.after_request
def apres_requete(response):
    duree = time.time() - request.debut_temps
    logging.info(
        f"{request.method} {request.path} - statut:{response.status_code} - duree:{duree:.3f}s"
    )
    return response

# Configuration du monitorage : chaque requête est loguée avec son temps de réponse
logging.basicConfig(
    filename=os.path.join(BASE_DIR, "api.log"),
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

@app.before_request
def avant_requete():
    request.debut_temps = time.time()

@app.after_request
def apres_requete(response):
    duree = time.time() - request.debut_temps
    logging.info(
        f"{request.method} {request.path} - statut:{response.status_code} - "
        f"duree:{duree:.3f}s"
    )
    return response


CORS(app)  # autorise Angular à appeler cette API depuis un autre port

# Chargement du modèle et des mappings une seule fois, au démarrage du serveur
modele = keras.models.load_model(os.path.join(MODELS_DIR, "modele_recommandation.keras"))

with open(os.path.join(MODELS_DIR, "client_to_index.json")) as f:
    client_to_index = json.load(f)

with open(os.path.join(MODELS_DIR, "produit_to_index.json")) as f:
    produit_to_index = json.load(f)

# On garde aussi le mapping inverse (index -> id produit réel), utile pour la réponse
index_to_produit = {v: k for k, v in produit_to_index.items()}


@app.route("/recommandations/<client_id>", methods=["GET"])
def recommander(client_id):
    """
    Renvoie les produits les plus recommandés pour un client donné,
    en excluant ceux qu'il a déjà achetés (si l'info est fournie).
    """
    if client_id not in client_to_index:
        return jsonify({"erreur": "Client inconnu du modèle (aucun historique disponible)"}), 404

    client_index = client_to_index[client_id]
    nb_produits = len(produit_to_index)

    # On prédit un score pour CE client contre TOUS les produits
    clients_array = np.array([client_index] * nb_produits)
    produits_array = np.array(list(range(nb_produits)))

    scores = modele.predict([clients_array, produits_array], verbose=0).flatten()

    # On trie les produits par score décroissant, on garde le top 5
    top_indices = scores.argsort()[::-1][:5]

    recommandations = [
        {
            "produit_id": int(index_to_produit[i]),
            "score": float(scores[i])
        }
        for i in top_indices
    ]

    return jsonify({"client_id": client_id, "recommandations": recommandations})


@app.route("/sante", methods=["GET"])
def sante():
    return jsonify({
        "statut": "ok",
        "modele_charge": True,
        "nb_clients_connus": len(client_to_index),
        "nb_produits_connus": len(produit_to_index),
        "horodatage": datetime.now().isoformat()
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)