CREATE DATABASE IF NOT EXISTS POS_DB1;

USE POS_DB1;


CREATE TABLE IF NOT EXISTS events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    owner_id INT NOT NULL,
    name VARCHAR(250) NOT NULL UNIQUE,
    location VARCHAR(500) NULL,
    description TEXT NULL,
    capacity INT NULL
);

CREATE TABLE IF NOT EXISTS packages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    owner_id INT NOT NULL,
    name VARCHAR(250) NOT NULL UNIQUE,
    location VARCHAR(500) NULL,
    description TEXT NULL,
    capacity INT NULL
);

CREATE TABLE IF NOT EXISTS package_events (    
    package_id INT NOT NULL,
    event_id INT NOT NULL,
    PRIMARY KEY (package_id, event_id),
    FOREIGN KEY (package_id) REFERENCES packages(id),
    FOREIGN KEY (event_id) REFERENCES events(id)
);

CREATE TABLE IF NOT EXISTS tickets (
    code VARCHAR(500) PRIMARY KEY,
    package_id INT NULL,
    event_id INT NULL,
    status VARCHAR(50) DEFAULT 'valid',
    FOREIGN KEY (package_id) REFERENCES packages(id),
    FOREIGN KEY (event_id) REFERENCES events(id)
);