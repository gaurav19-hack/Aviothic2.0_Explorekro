-- =============================================
-- Database: ExploreKro
-- =============================================

PRAGMA foreign_keys = ON;

-- =============================================
-- Table: user
-- =============================================
CREATE TABLE user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(200) NOT NULL,
    phone VARCHAR(20),
    address VARCHAR(200)
);

-- =============================================
-- Table: booking
-- =============================================
CREATE TABLE booking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type VARCHAR(50) NOT NULL,               -- e.g., 'stay', 'bike', 'car'
    details VARCHAR(200),
    date DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user (id) ON DELETE CASCADE
);

-- =============================================
-- Table: "order"
-- =============================================
CREATE TABLE "order" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item VARCHAR(100) NOT NULL,              -- e.g., 'Pizza', 'Pasta', 'Helmet'
    status VARCHAR(50) DEFAULT 'Pending',
    date DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user (id) ON DELETE CASCADE
);

-- =============================================
-- Table: category
-- =============================================
CREATE TABLE category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,       -- e.g., 'Stays', 'Food', 'Bikes', 'Cars'
    description TEXT,
    image_url VARCHAR(255)
);

-- =============================================
-- Table: item
-- =============================================
CREATE TABLE item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,              -- e.g., 'Taj Hotel', 'Domino’s Pizza', 'Yamaha FZ'
    description TEXT,
    price DECIMAL(10,2),
    location VARCHAR(200),
    image_url VARCHAR(255),
    category_id INTEGER NOT NULL,
    FOREIGN KEY (category_id) REFERENCES category (id) ON DELETE CASCADE
);

-- =============================================
-- Optional: Initial Category Data
-- =============================================
INSERT INTO category (name, description, image_url) VALUES
('Stays', 'Find hotels, hostels, and resorts.', '/static/images/stayp.jpg'),
('Food', 'Order from local restaurants and cafes.', '/static/images/foodp.jpg'),
('Bikes', 'Rent or explore different bikes.', '/static/images/bikep.jpg'),
('Cars', 'Explore car rentals for trips.', '/static/images/carp.jpg');