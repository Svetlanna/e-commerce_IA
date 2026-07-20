import pandas as pd
import os

# Même logique : chemin absolu vers data/, peu importe d'où le script est lancé
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")


def charger_donnees_brutes():
    clients = pd.read_csv(os.path.join(DATA_DIR, "clients_brut.csv"))
    produits = pd.read_csv(os.path.join(DATA_DIR, "produits_brut.csv"))
    lignes_commande = pd.read_csv(os.path.join(DATA_DIR, "lignes_commande_brut.csv"))
    return clients, produits, lignes_commande


def nettoyer_donnees(clients, produits, lignes_commande):
    clients = clients.drop_duplicates(subset="id").dropna(subset=["id"])
    produits = produits.drop_duplicates(subset="id").dropna(subset=["id"])
    lignes_commande = lignes_commande.dropna(subset=["client_id", "produit_id"])
    lignes_commande = lignes_commande[lignes_commande["statut"] != "annulee"]
    return clients, produits, lignes_commande


def construire_matrice_client_produit(lignes_commande, produits, clients):
    tous_clients = clients["id"].unique()
    tous_produits = produits["id"].unique()

    matrice = pd.DataFrame(0, index=tous_clients, columns=tous_produits)

    for _, ligne in lignes_commande.iterrows():
        matrice.loc[ligne["client_id"], ligne["produit_id"]] = 1

    return matrice


if __name__ == "__main__":
    clients, produits, lignes_commande = charger_donnees_brutes()
    print("Avant nettoyage :", len(lignes_commande), "lignes de commande")

    clients, produits, lignes_commande = nettoyer_donnees(clients, produits, lignes_commande)
    print("Après nettoyage :", len(lignes_commande), "lignes de commande")

    matrice = construire_matrice_client_produit(lignes_commande, produits, clients)
    print("Matrice client x produit :", matrice.shape)
    print(matrice)

    matrice.to_csv(os.path.join(DATA_DIR, "matrice_client_produit.csv"))
    print("Matrice sauvegardée dans", os.path.join(DATA_DIR, "matrice_client_produit.csv"))