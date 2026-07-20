const pool = require('../config/db');

// GET /clients - liste tous les clients
exports.getClients = async (req, res) => {
  try {
    const [rows] = await pool.query('SELECT id, nom, prenom, email, telephone, date_inscription FROM clients');
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération des clients' });
  }
};

// GET /clients/:id - un client précis
exports.getClientById = async (req, res) => {
  try {
    const { id } = req.params;
    const [rows] = await pool.query(
      'SELECT id, nom, prenom, email, telephone, date_inscription FROM clients WHERE id = ?',
      [id]
    );

    if (rows.length === 0) {
      return res.status(404).json({ erreur: 'Client non trouvé' });
    }

    res.json(rows[0]);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération du client' });
  }
};

// GET /clients/:id/commandes - historique de commandes d'un client
exports.getCommandesByClient = async (req, res) => {
  try {
    const { id } = req.params;
    const [rows] = await pool.query(
      `SELECT c.id, c.date_commande, c.statut, c.montant_total
       FROM commandes c
       WHERE c.client_id = ?
       ORDER BY c.date_commande DESC`,
      [id]
    );
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération des commandes' });
  }
};
exports.getLignesCommandeByClient = async (req, res) => {
  try {
    const { id } = req.params;
    const [rows] = await pool.query(
      `SELECT lc.commande_id, lc.produit_id, lc.quantite, lc.prix_unitaire, c.statut
       FROM lignes_commande lc
       JOIN commandes c ON lc.commande_id = c.id
       WHERE c.client_id = ?`,
      [id]
    );
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération des lignes de commande' });
  }
};