const express = require('express');
const router = express.Router();
const produitsController = require('../controllers/produitsController');

router.get('/', produitsController.getproduits);
router.get('/:id', produitsController.getProduitById);

module.exports = router;