const pool = require('../config/db');

// POST /commandes - passe une nouvelle commande via la procédure stockée
exports.creerCommande = async (req, res) => {
  try {
    const { client_id, produit_id, quantite } = req.body;

    // Validation basique des données reçues
    if (!client_id || !produit_id || !quantite) {
      return res.status(400).json({ erreur: 'client_id, produit_id et quantite sont requis' });
    }

    if (quantite <= 0) {
      return res.status(400).json({ erreur: 'La quantité doit être supérieure à 0' });
    }

    // Appel de la procédure stockée : c'est elle qui gère la transaction,
    // la vérification du stock et le rollback en cas de problème
    const [result] = await pool.query(
      'CALL passer_commande(?, ?, ?)',
      [client_id, produit_id, quantite]
    );

    // La procédure renvoie soit un message d'erreur ("Stock insuffisant"),
    // soit rien de spécial si tout s'est bien passé (COMMIT)
    const messageRetour = result[0]?.[0]?.message;

    if (messageRetour === 'Stock insuffisant') {
      return res.status(409).json({ erreur: messageRetour });
    }

    res.status(201).json({ message: 'Commande créée avec succès' });

  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la création de la commande' });
  }
};