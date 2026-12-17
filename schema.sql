DROP DATABASE IF EXISTS db_gfl2_roster;
CREATE DATABASE db_gfl2_roster;
USE db_gfl2_roster;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE dolls (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    element VARCHAR(30) NOT NULL,
    rarity VARCHAR(10) NOT NULL,
    weapon VARCHAR(100) NOT NULL,
    fortification INT DEFAULT 0
);

INSERT INTO dolls (name, element, rarity, weapon, fortification) VALUES
('Groza', 'Omni', 'SR', 'OTs-14', 2),
('Makiatto', 'Freeze', 'SSR', 'WA2000', 1),
('Klukai', 'Corrosion', 'SSR', 'HK416', 0);
