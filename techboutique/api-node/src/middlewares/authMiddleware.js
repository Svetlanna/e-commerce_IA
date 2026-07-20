const jwt = require('jsonwebtoken');

exports.verifierToken = (req, res, next) => {
  const authHeader = req.headers['authorization'];

  if (!authHeader) {
    return res.status(401).json({ erreur: 'Token manquant' });
  }

  const token = authHeader.split(' ')[1]; // format attendu: "Bearer <token>"

  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.utilisateur = decoded;
    next();
  } catch (error) {
    return res.status(403).json({ erreur: 'Token invalide ou expiré' });
  }
};

exports.verifierAdmin = (req, res, next) => {
  if (req.utilisateur.role !== 'admin') {
    return res.status(403).json({ erreur: 'Accès réservé aux administrateurs' });
  }
  next();
};