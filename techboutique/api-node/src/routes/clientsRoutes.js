const express = require('express');
const router = express.Router();
const clientsController = require('../controllers/clientsController');

router.get('/', clientsController.getClients);
router.get('/:id', clientsController.getClientById);
router.get('/:id/commandes', clientsController.getCommandesByClient);
router.get('/:id/lignes-commande', clientsController.getLignesCommandeByClient);

module.exports = router;