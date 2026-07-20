const csv = require('csv-parser');
const { Readable } = require('stream');

// Parse un CSV en tableau d'objets
function parseCSV(buffer) {
  return new Promise((resolve, reject) => {
    const resultats = [];
    Readable.from(buffer.toString())
      .pipe(csv())
      .on('data', (row) => resultats.push(row))
      .on('end', () => resolve(resultats))
      .on('error', reject);
  });
}

// Parse un JSON (doit être un tableau d'objets)
function parseJSON(buffer) {
  const data = JSON.parse(buffer.toString());
  if (!Array.isArray(data)) {
    throw new Error('Le fichier JSON doit contenir un tableau de produits');
  }
  return data;
}

// Parse un TXT au format simple : une ligne = un produit, séparé par des virgules
// Format attendu : nom,prix,stock,categorie_id
function parseTXT(buffer) {
  const lignes = buffer.toString().split('\n').filter(l => l.trim() !== '');
  return lignes.map(ligne => {
    const [nom, prix, stock, categorie_id] = ligne.split(',').map(v => v.trim());
    return { nom, prix, stock, categorie_id };
  });
}

module.exports = { parseCSV, parseJSON, parseTXT };