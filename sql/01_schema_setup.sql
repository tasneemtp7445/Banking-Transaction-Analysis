-- ============================================================================
-- Project 2: Banking Transaction Analysis (BFSI Domain)
-- Step 2A: Database Schema & Foreign Key Relational Setup (MySQL 8.0+)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS retail_banking_db;
USE retail_banking_db;

DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS customers;

-- Parent Table: Customers
CREATE TABLE customers (
    customer_id VARCHAR(15) PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    age INT CHECK (age >= 18),
    gender VARCHAR(10),
    city VARCHAR(50),
    account_type VARCHAR(20) NOT NULL,
    customer_segment VARCHAR(30),
    account_open_date DATE NOT NULL,
    opening_balance_inr DECIMAL(15, 2) DEFAULT 0.00
);

-- Child Table: Transactions
CREATE TABLE transactions (
    transaction_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(15) NOT NULL,
    transaction_date DATETIME NOT NULL,
    transaction_type VARCHAR(30) NOT NULL,
    channel VARCHAR(30) NOT NULL,
    account_type VARCHAR(20) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    currency VARCHAR(5) DEFAULT 'INR',
    status VARCHAR(20) NOT NULL,
    CONSTRAINT fk_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Indexes for analytical query performance
CREATE INDEX idx_txn_customer ON transactions(customer_id);
CREATE INDEX idx_txn_date ON transactions(transaction_date);
CREATE INDEX idx_txn_type ON transactions(transaction_type);
CREATE INDEX idx_txn_channel ON transactions(channel);
