# Bank Management System

A simple full-stack banking project built with Python, Flask, MySQL, HTML, CSS, and JavaScript.

## Project Overview

This project simulates a basic bank management system where users can:

- create a new account
- log in with account number and PIN
- deposit money
- withdraw money
- check the current balance
- view account details

The project began as a command-line Python application and was later upgraded into a web-based system with a frontend and backend connection.

## Tech Stack

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript

## Project Structure

- `bankManagement.py` — original terminal-based banking logic
- `app.py` — Flask backend API
- `index.html` — frontend interface
- `styles.css` — frontend styling
- `script.js` — frontend JavaScript for form handling and API requests

## Database Setup

Create the database and table using MySQL:

```sql
CREATE DATABASE bank_system;

USE bank_system;

CREATE TABLE accounts (
    account_no BIGINT PRIMARY KEY,
    name VARCHAR(100),
    pin INT,
    balance DECIMAL(10,2)
);
```

Install the required Python packages:

```bash
pip install flask mysql-connector-python
```

## How to Run

### 1. Start the backend

Run the Flask server from the project folder:

```bash
python app.py
```

The app will serve the frontend directly at:

- http://127.0.0.1:5000

### 2. Open the app in a browser

Open this URL after starting the server:

- http://127.0.0.1:5000

### Optional environment variables

If you want to avoid hardcoding your database credentials, set these before running the app:

```bash
set DB_HOST=localhost
set DB_USER=root
set DB_PASSWORD=your_password
set DB_NAME=bank_system
```

## Features Implemented

- Create Account
- Login
- Deposit Amount
- Withdraw Amount
- Check Balance
- View Account Details

## Notes

- The frontend is connected to the Flask API.
- The backend communicates with the MySQL database.
- This project is suitable for learning full-stack application flow with a basic CRUD-style banking system.

## Future Enhancements

- add transaction history
- add admin panel
- add password hashing
- add session-based login
- improve validation and error messages
- convert to a more professional UI design
