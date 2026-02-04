CREATE DATABASE IF NOT EXISTS wallet_db;
USE wallet_db;

-- Asset Types (Requirement A1)
CREATE TABLE assets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- Wallets for System and Users (Requirement A2 & A3)
CREATE TABLE wallets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    owner_type ENUM('system', 'user') NOT NULL,
    owner_id INT NOT NULL,
    asset_id INT NOT NULL,
    balance DECIMAL(18, 4) DEFAULT 0.0000,
    FOREIGN KEY (asset_id) REFERENCES assets(id)
);

-- Ledger for Auditability (Brownie Points Requirement)
CREATE TABLE ledger_entries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id VARCHAR(100) NOT NULL,
    wallet_id INT NOT NULL,
    amount DECIMAL(18, 4) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (wallet_id) REFERENCES wallets(id),
    UNIQUE KEY (transaction_id, wallet_id)
);

-- Data Seeding
INSERT INTO assets (name) VALUES ('Gold Coins'), ('Loyalty Points');
INSERT INTO wallets (owner_type, owner_id, asset_id, balance) VALUES ('system', 1, 1, 1000000);
INSERT INTO wallets (owner_type, owner_id, asset_id, balance) VALUES ('user', 101, 1, 500.00);
INSERT INTO wallets (owner_type, owner_id, asset_id, balance) VALUES ('user', 102, 1, 100.00);