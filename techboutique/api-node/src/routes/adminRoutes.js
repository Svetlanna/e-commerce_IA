const express = require('express');
const router = express.Router();
const adminController = require('../controllers/adminController');
const upload = require('../config/upload');
const { verifierToken, verifierAdmin } = require('../middlewares/authMiddleware');

router.post(
  '/produits/import',
  verifierToken,
  verifierAdmin,
  upload.single('fichier'),
  adminController.importerProduits
);

module.exports = router;