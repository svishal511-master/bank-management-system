import os

from flask import Flask, jsonify, request, send_from_directory
import mysql.connector
from mysql.connector import Error as MySQLError

app = Flask(__name__, static_folder='.', static_url_path='')

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "svishal511"),
    "database": os.getenv("DB_NAME", "bank_system"),
}


def error_response(message, status=400):
    return jsonify({"success": False, "message": message}), status


def parse_account_number(value):
    if value in (None, ""):
        raise ValueError("Account number is required")
    try:
        account = int(value)
    except (TypeError, ValueError):
        raise ValueError("Account number must be a valid integer")
    if account <= 0:
        raise ValueError("Account number must be greater than 0")
    return account


def parse_pin(value):
    if value in (None, ""):
        raise ValueError("PIN is required")
    try:
        pin = int(value)
    except (TypeError, ValueError):
        raise ValueError("PIN must be a valid 4-digit integer")
    if len(str(pin)) != 4:
        raise ValueError("PIN must be exactly 4 digits")
    return pin


def parse_amount(value):
    if value in (None, ""):
        raise ValueError("Amount is required")
    try:
        amount = float(value)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a valid number")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    return amount


def get_db_connection():
    try:
        db = mysql.connector.connect(**DB_CONFIG)
        db.autocommit = False
        return db
    except MySQLError as exc:
        raise RuntimeError(f"Database connection failed: {exc}") from exc


@app.route('/')
def home():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/create-account', methods=['POST'])
def create_account():
    data = request.get_json(silent=True) or {}

    try:
        account = parse_account_number(data.get('account_no'))
        name = data.get('name')
        pin = parse_pin(data.get('pin'))
        amount = parse_amount(data.get('amount'))
    except ValueError as exc:
        return error_response(str(exc))

    if not isinstance(name, str) or not name.strip():
        return error_response("Name is required")

    try:
        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute("SELECT * FROM accounts WHERE account_no=%s", (account,))
        if cursor.fetchone():
            cursor.close()
            db.close()
            return error_response("Account already exists", 409)

        sql = """INSERT INTO accounts (account_no, name, pin, balance)
                 VALUES (%s, %s, %s, %s)"""
        cursor.execute(sql, (account, name.strip(), pin, amount))
        db.commit()
    except RuntimeError as exc:
        return error_response(str(exc), 503)
    except MySQLError as exc:
        return error_response(f"Failed to create account: {exc}", 500)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'db' in locals():
            db.close()

    return jsonify({"success": True, "message": "Account created successfully"})


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}

    try:
        account = parse_account_number(data.get('account_no'))
        pin = parse_pin(data.get('pin'))
    except ValueError as exc:
        return error_response(str(exc))

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT account_no, name, pin, balance FROM accounts WHERE account_no=%s AND pin=%s",
            (account, pin)
        )
        user = cursor.fetchone()
    except RuntimeError as exc:
        return error_response(str(exc), 503)
    except MySQLError as exc:
        return error_response(f"Login failed: {exc}", 500)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'db' in locals():
            db.close()

    if user:
        return jsonify({"success": True, "account": user})
    return error_response("Invalid account or PIN", 401)


@app.route('/api/deposit', methods=['POST'])
def deposit():
    data = request.get_json(silent=True) or {}

    try:
        account = parse_account_number(data.get('account_no'))
        amount = parse_amount(data.get('amount'))
    except ValueError as exc:
        return error_response(str(exc))

    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("UPDATE accounts SET balance = balance + %s WHERE account_no=%s", (amount, account))
        db.commit()
    except RuntimeError as exc:
        return error_response(str(exc), 503)
    except MySQLError as exc:
        return error_response(f"Deposit failed: {exc}", 500)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'db' in locals():
            db.close()

    return jsonify({"success": True, "message": "Money deposited successfully"})


@app.route('/api/withdraw', methods=['POST'])
def withdraw():
    data = request.get_json(silent=True) or {}

    try:
        account = parse_account_number(data.get('account_no'))
        amount = parse_amount(data.get('amount'))
    except ValueError as exc:
        return error_response(str(exc))

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT balance FROM accounts WHERE account_no=%s", (account,))
        user = cursor.fetchone()

        if not user:
            return error_response("Account not found", 404)

        balance = float(user['balance'])
        if amount > balance:
            return error_response("Insufficient balance", 400)

        cursor.execute("UPDATE accounts SET balance = balance - %s WHERE account_no=%s", (amount, account))
        db.commit()
    except RuntimeError as exc:
        return error_response(str(exc), 503)
    except MySQLError as exc:
        return error_response(f"Withdrawal failed: {exc}", 500)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'db' in locals():
            db.close()

    return jsonify({"success": True, "message": "Withdrawal successful"})


@app.route('/api/details', methods=['POST'])
def details():
    data = request.get_json(silent=True) or {}

    try:
        account = parse_account_number(data.get('account_no'))
    except ValueError as exc:
        return error_response(str(exc))

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT account_no, name, balance FROM accounts WHERE account_no=%s", (account,))
        user = cursor.fetchone()
    except RuntimeError as exc:
        return error_response(str(exc), 503)
    except MySQLError as exc:
        return error_response(f"Details lookup failed: {exc}", 500)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'db' in locals():
            db.close()

    if user:
        return jsonify({"success": True, "account": user})
    return error_response("Account not found", 404)


@app.route('/api/check-balance', methods=['POST'])
def check_balance():
    data = request.get_json(silent=True) or {}

    try:
        account = parse_account_number(data.get('account_no'))
    except ValueError as exc:
        return error_response(str(exc))

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT balance FROM accounts WHERE account_no=%s", (account,))
        user = cursor.fetchone()
    except RuntimeError as exc:
        return error_response(str(exc), 503)
    except MySQLError as exc:
        return error_response(f"Balance check failed: {exc}", 500)
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'db' in locals():
            db.close()

    if user:
        return jsonify({"success": True, "balance": float(user['balance'])})
    return error_response("Account not found", 404)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
