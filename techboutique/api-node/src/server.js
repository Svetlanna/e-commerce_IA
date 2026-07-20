require('dotenv').config();
const express = require('express');
const cors = require('cors');

const produitsRoutes = require('./routes/produitsRoutes');

const app = express();
app.use(cors());
app.use(express.json());

app.use('/produits', produitsRoutes);
const clientsRoutes = require('./routes/clientsRoutes');
app.use('/clients', clientsRoutes);

const commandesRoutes = require('./routes/commandesRoutes');
app.use('/commandes', commandesRoutes);


const statsRoutes = require('./routes/statsRoutes');
app.use('/stats', statsRoutes);

const authRoutes = require('./routes/authRoutes');
app.use('/auth', authRoutes);

const adminRoutes = require('./routes/adminRoutes');
app.use('/admin', adminRoutes);


const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Serveur démarré sur http://localhost:${PORT}`);
});