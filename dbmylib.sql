-- 1. Création de la table des utilisateurs (Admins et Membres)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_complet VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    mot_de_passe VARCHAR(255) NOT NULL,
    role ENUM('admin', 'member') DEFAULT 'member'
);

-- 2. Création de la table des auteurs
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_complet VARCHAR(100) NOT NULL
);

-- 3. NOUVEAU : Création de la table des genres (Catégories)
CREATE TABLE genres (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_genre VARCHAR(100) NOT NULL UNIQUE
);

-- 4. Création de la table des livres (Mise à jour avec genre_id)
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titre VARCHAR(255) NOT NULL,
    author_id INT,
    genre_id INT, -- L'ajout de la relation avec le genre
    isbn VARCHAR(20) UNIQUE,
    quantite_totale INT DEFAULT 1,
    quantite_dispo INT DEFAULT 1,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE SET NULL,
    FOREIGN KEY (genre_id) REFERENCES genres(id) ON DELETE SET NULL
);

-- 5. Création de la table des emprunts
CREATE TABLE loans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    book_id INT NOT NULL,
    date_emprunt DATE NOT NULL,
    date_retour_prevue DATE NOT NULL,
    date_retour_reelle DATE NULL,
    statut ENUM('en_cours', 'retourne', 'en_retard') DEFAULT 'en_cours',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
);