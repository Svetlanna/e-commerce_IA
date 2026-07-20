const multer = require('multer');

// On stocke le fichier temporairement en mémoire (pas sur disque)
// car on le traite immédiatement puis on le jette
const storage = multer.memoryStorage();

const upload = multer({
  storage,
  limits: { fileSize: 5 * 1024 * 1024 }, // limite 5 Mo
  fileFilter: (req, file, cb) => {
    const typesAutorises = ['text/csv', 'application/json', 'text/plain'];
    if (typesAutorises.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('Type de fichier non autorisé. Utilisez CSV, JSON ou TXT.'));
    }
  }
});

module.exports = upload;