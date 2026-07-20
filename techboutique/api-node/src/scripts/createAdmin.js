require('dotenv').config();
const bcrypt = require('bcrypt');
const pool = require('../config/db');

async function createAdmin() {
  const email = 'admin@techboutique.com';
  const motDePasse = 'motdepasse123'; // à changer !
  const hash = await bcrypt.hash(motDePasse, 10);

  await pool.query(
    'INSERT INTO utilisateurs (email, mot_de_passe, role) VALUES (?, ?, ?)',
    [email, hash, 'admin']
  );

  console.log('Admin créé avec succès :', email);
  process.exit();
}

createAdmin();