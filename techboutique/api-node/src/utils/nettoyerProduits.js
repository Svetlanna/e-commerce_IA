// Nettoie et valide un tableau de produits bruts (venant du fichier)
// Retourne : { valides: [...], erreurs: [...] }
function nettoyerProduits(produitsBruts) {
  const valides = [];
  const erreurs = [];
  const nomsVus = new Set();

  produitsBruts.forEach((produit, index) => {
    const ligneNum = index + 1;

    // 1. Vérifier que les champs obligatoires existent
    const nom = produit.nom?.trim();
    const prixBrut = produit.prix;
    const stockBrut = produit.stock;

    if (!nom) {
      erreurs.push(`Ligne ${ligneNum}: nom manquant`);
      return;
    }

    // 2. Vérifier et convertir le prix
    const prix = parseFloat(String(prixBrut).replace(',', '.'));
    if (isNaN(prix) || prix <= 0) {
      erreurs.push(`Ligne ${ligneNum}: prix invalide ("${prixBrut}")`);
      return;
    }

    // 3. Vérifier et convertir le stock (0 par défaut si absent)
    let stock = parseInt(stockBrut, 10);
    if (isNaN(stock) || stock < 0) {
      stock = 0;
    }

    // 4. Détecter les doublons à l'intérieur du même fichier
    const cleNom = nom.toLowerCase();
    if (nomsVus.has(cleNom)) {
      erreurs.push(`Ligne ${ligneNum}: doublon ignoré ("${nom}")`);
      return;
    }
    nomsVus.add(cleNom);

    // 5. Nettoyer categorie_id (optionnel)
    let categorie_id = parseInt(produit.categorie_id, 10);
    if (isNaN(categorie_id)) {
      categorie_id = null;
    }

    valides.push({
      nom,
      prix,
      stock,
      categorie_id
    });
  });

  return { valides, erreurs };
}

module.exports = nettoyerProduits;