const express = require('express');
const router = express.Router();
const statsController = require('../controllers/statsController');

router.get('/commandes', statsController.getCommandesClients);
router.get('/chiffre-affaires-clients', statsController.getChiffreAffairesClients);

module.exports = router;