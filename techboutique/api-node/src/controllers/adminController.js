const pool = require('../config/db');
const { parseCSV, parseJSON, parseTXT } = require('../utils/parseProduits');
const nettoyerProduits = require('../utils/nettoyerProduits');

exports.importerProduits = async (req, res) => {
  const connection = await pool.getConnection();

  try {
    if (!req.file) {
      return res.status(400).json({ erreur: 'Aucun fichier reçu' });
    }

    const { buffer, mimetype, originalname } = req.file;

    // 1. Détecter le type de fichier et parser en conséquence
    let produitsBruts;
    if (mimetype === 'text/csv' || originalname.endsWith('.csv')) {
      produitsBruts = await parseCSV(buffer);
    } else if (mimetype === 'application/json' || originalname.endsWith('.json')) {
      produitsBruts = parseJSON(buffer);
    } else if (mimetype === 'text/plain' || originalname.endsWith('.txt')) {
      produitsBruts = parseTXT(buffer);
    } else {
      return res.status(400).json({ erreur: 'Format de fichier non reconnu' });
    }

    // 2. Nettoyer et valider les données
    const { valides, erreurs } = nettoyerProduits(produitsBruts);

    if (valides.length === 0) {
      return res.status(400).json({
        erreur: 'Aucun produit valide dans le fichier',
        erreurs
      });
    }

    // 3. Insertion en base, dans une transaction unique
    // Pourquoi une transaction ici ? Si l'insertion échoue au milieu
    // (ex. erreur réseau, contrainte violée), on ne veut pas se retrouver
    // avec seulement la moitié des produits insérés.
    await connection.beginTransaction();

    let nombreInseres = 0;
    for (const produit of valides) {
      await connection.query(
        'INSERT INTO produits (nom, prix, stock, categorie_id) VALUES (?, ?, ?, ?)',
        [produit.nom, produit.prix, produit.stock, produit.categorie_id]
      );
      nombreInseres++;
    }

    await connection.commit();

    // 4. Renvoyer un résumé clair à l'admin
    res.status(201).json({
      message: 'Import terminé',
      ajoutes: nombreInseres,
      ignores: erreurs.length,
      erreurs
    });

  } catch (error) {
    await connection.rollback();
    console.error(error);
    res.status(500).json({ erreur: 'Erreur lors de l\'import, aucune donnée n\'a été insérée' });
  } finally {
    connection.release();
  }
};