import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

API_NODE_URL = os.getenv("API_NODE_URL")

# Chemin absolu vers le dossier data/, peu importe d'où le script est lancé (terminal ou PyCharm)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def recuperer_clients():
    reponse = requests.get(f"{API_NODE_URL}/clients")
    reponse.raise_for_status()
    return pd.DataFrame(reponse.json())


def recuperer_produits():
    reponse = requests.get(f"{API_NODE_URL}/produits")
    reponse.raise_for_status()
    return pd.DataFrame(reponse.json())


def recuperer_lignes_commande_par_client(client_id):
    reponse = requests.get(f"{API_NODE_URL}/clients/{client_id}/lignes-commande")
    reponse.raise_for_status()
    return pd.DataFrame(reponse.json())


def construire_jeu_de_donnees():
    clients = recuperer_clients()
    produits = recuperer_produits()

    toutes_lignes = []
    for client_id in clients["id"]:
        lignes_client = recuperer_lignes_commande_par_client(client_id)
        if not lignes_client.empty:
            lignes_client["client_id"] = client_id
            toutes_lignes.append(lignes_client)

    if not toutes_lignes:
        raise ValueError("Aucune ligne de commande trouvée : impossible de construire le jeu de données")

    lignes_commande = pd.concat(toutes_lignes, ignore_index=True)

    return clients, produits, lignes_commande


if __name__ == "__main__":
    clients, produits, lignes_commande = construire_jeu_de_donnees()
    print("Clients récupérés :", len(clients))
    print("Produits récupérés :", len(produits))
    print("Lignes de commande récupérées :", len(lignes_commande))

    clients.to_csv(os.path.join(DATA_DIR, "clients_brut.csv"), index=False)
    produits.to_csv(os.path.join(DATA_DIR, "produits_brut.csv"), index=False)
    lignes_commande.to_csv(os.path.join(DATA_DIR, "lignes_commande_brut.csv"), index=False)
    print("Fichiers sauvegardés dans", DATA_DIR)