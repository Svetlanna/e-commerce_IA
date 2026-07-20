const express = require('express');
const router = express.Router();
const commandesController = require('../controllers/commandesController');

router.post('/', commandesController.creerCommande);

module.exports = router;