const fs = require('fs');
const { parseCSV } = require('../utils/parseProduits');

async function test() {
  const buffer = fs.readFileSync('./test-produits.csv');
  const resultat = await parseCSV(buffer);
  console.log(resultat);
}

test();