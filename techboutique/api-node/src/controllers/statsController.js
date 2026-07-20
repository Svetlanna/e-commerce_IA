const pool = require('../config/db');

// GET /stats/commandes - utilise la vue
exports.getCommandesClients = async (req, res) => {
  try {
    const { statut } = req.query;
    let query = 'SELECT * FROM vue_commandes_clients';
    let params = [];

    if (statut) {
      query += ' WHERE statut = ?';
      params.push(statut);
    }

    const [rows] = await pool.query(query, params);
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération des commandes' });
  }
};

// GET /stats/chiffre-affaires-clients - utilise le CTE
exports.getChiffreAffairesClients = async (req, res) => {
  try {
    const query = `
      WITH ventes_par_client AS (
          SELECT lc.commande_id, c.client_id, SUM(lc.quantite * lc.prix_unitaire) AS total_commande
          FROM lignes_commande lc
          JOIN commandes c ON lc.commande_id = c.id
          GROUP BY lc.commande_id, c.client_id
      )
      SELECT cl.id, cl.nom, cl.prenom, SUM(v.total_commande) AS total_depense
      FROM clients cl
      JOIN ventes_par_client v ON cl.id = v.client_id
      GROUP BY cl.id, cl.nom, cl.prenom
      ORDER BY total_depense DESC
    `;

    const [rows] = await pool.query(query);
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors du calcul du chiffre d\'affaires' });
  }
};