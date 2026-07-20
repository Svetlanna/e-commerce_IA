const pool = require('../config/db');

// GET /produits - liste tous les produits, avec filtre optionnel par catégorie
exports.getproduits = async (req, res) => {
  try {
    const { categorie_id } = req.query;
    let query = 'SELECT * FROM produits';
    let params = [];

    if (categorie_id) {
      query += ' WHERE categorie_id = ?';
      params.push(categorie_id);
    }

    const [rows] = await pool.query(query, params);
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération des produits' });
  }
};

// GET /produits/:id - un seul produit
exports.getProduitById = async (req, res) => {
  try {
    const { id } = req.params;
    const [rows] = await pool.query('SELECT * FROM produits WHERE id = ?', [id]);

    if (rows.length === 0) {
      return res.status(404).json({ erreur: 'Produit non trouvé' });
    }

    res.json(rows[0]);
  } catch (error) {
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de la récupération du produit' });
  }
};