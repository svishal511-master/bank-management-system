CREATE DATABASE bank_system;

USE bank_system;

CREATE TABLE accounts (
    account_no BIGINT PRIMARY KEY,
    name VARCHAR(100),
    pin INT,
    balance DECIMAL(10,2)
);

pip install mysql-connector-python