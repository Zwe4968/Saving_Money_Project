-- Create Database if not exists (MySQL)
CREATE DATABASE IF NOT EXISTS finvue_db;
USE finvue_db;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    avatar_url VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Accounts Table
CREATE TABLE IF NOT EXISTS accounts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
    principal_balance DECIMAL(15, 2) NULL, -- Capital contribution; fixed unless the account is edited directly (not changed by transactions)
    type VARCHAR(50) NOT NULL DEFAULT 'Bank', -- K Plus, SCB, Bangkok Bank, Cash, Other
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_account (user_id, name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Liabilities Table
CREATE TABLE IF NOT EXISTS liabilities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
    due_date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_liability (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Categories Table
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    type ENUM('income', 'expense') NOT NULL,
    icon VARCHAR(50) NOT NULL,
    color VARCHAR(20) NOT NULL,
    UNIQUE KEY uniq_name_type (name, type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    date DATE NOT NULL,
    type ENUM('income', 'expense', 'transfer') NOT NULL,
    category_id INT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    account_id INT NULL, -- Source account (or Destination for income, Source for expense/transfer)
    to_account_id INT NULL, -- Destination account (only for transfer)
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE SET NULL,
    FOREIGN KEY (to_account_id) REFERENCES accounts(id) ON DELETE SET NULL,
    INDEX idx_user_transactions (user_id, date),
    INDEX idx_transaction_type (type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed default categories if they do not exist
INSERT INTO categories (name, type, icon, color) VALUES 
-- Expense Categories
('Food', 'expense', 'fa-utensils', '#ff5b5b'),
('Transport', 'expense', 'fa-car', '#3498db'),
('Shopping', 'expense', 'fa-shopping-bag', '#9b59b6'),
('Bills', 'expense', 'fa-file-invoice-dollar', '#f1c40f'),
('Entertainment', 'expense', 'fa-gamepad', '#e67e22'),
('Education', 'expense', 'fa-graduation-cap', '#1abc9c'),
('Healthcare', 'expense', 'fa-notes-medical', '#e74c3c'),
('Other', 'expense', 'fa-ellipsis-h', '#95a5a6'),
-- Income Categories
('Salary', 'income', 'fa-wallet', '#2ecc71'),
('Freelance', 'income', 'fa-laptop-code', '#3498db'),
('Bonus', 'income', 'fa-gift', '#e74c3c'),
('Other', 'income', 'fa-plus-circle', '#95a5a6')
ON DUPLICATE KEY UPDATE name=name;
