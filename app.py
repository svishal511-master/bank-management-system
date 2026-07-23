from flask import Flask, jsonify, request, send_from_directory
import mysql.connector

app = Flask(__name__, static_folder='.', static_url_path='')


def get_db_connection():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="svishal511",
        database="bank_system"
    )
    db.autocommit = False
    return db


@app.route('/')
def home():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/create-account', methods=['POST'])
def create_account():
    data = request.get_json()
    account = int(data.get('account_no'))
    name = data.get('name')
    pin = int(data.get('pin'))
    amount = float(data.get('amount'))

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM accounts WHERE account_no=%s", (account,))
    if cursor.fetchone():
        cursor.close()
        db.close()
        return jsonify({"success": False, "message": "Account already exists"}), 409

    sql = """INSERT INTO accounts (account_no, name, pin, balance)
             VALUES (%s, %s, %s, %s)"""
    cursor.execute(sql, (account, name, pin, amount))
    db.commit()
    cursor.close()
    db.close()

    return jsonify({"success": True, "message": "Account created successfully"})


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    account = int(data.get('account_no'))
    pin = int(data.get('pin'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT account_no, name, pin, balance FROM accounts WHERE account_no=%s AND pin=%s",
        (account, pin)
    )
    user = cursor.fetchone()
    cursor.close()
    db.close()

    if user:
        return jsonify({"success": True, "account": user})
    return jsonify({"success": False, "message": "Invalid account or PIN"}), 401


@app.route('/api/deposit', methods=['POST'])
def deposit():
    data = request.get_json()
    account = int(data.get('account_no'))
    amount = float(data.get('amount'))

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("UPDATE accounts SET balance = balance + %s WHERE account_no=%s", (amount, account))
    db.commit()
    cursor.close()
    db.close()

    return jsonify({"success": True, "message": "Money deposited successfully"})


@app.route('/api/withdraw', methods=['POST'])
def withdraw():
    data = request.get_json()
    account = int(data.get('account_no'))
    amount = float(data.get('amount'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT balance FROM accounts WHERE account_no=%s", (account,))
    user = cursor.fetchone()

    if not user:
        cursor.close()
        db.close()
        return jsonify({"success": False, "message": "Account not found"}), 404

    balance = float(user['balance'])
    if amount > balance:
        cursor.close()
        db.close()
        return jsonify({"success": False, "message": "Insufficient balance"}), 400

    cursor.execute("UPDATE accounts SET balance = balance - %s WHERE account_no=%s", (amount, account))
    db.commit()
    cursor.close()
    db.close()

    return jsonify({"success": True, "message": "Withdrawal successful"})


@app.route('/api/details', methods=['POST'])
def details():
    data = request.get_json()
    account = int(data.get('account_no'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT account_no, name, balance FROM accounts WHERE account_no=%s", (account,))
    user = cursor.fetchone()
    cursor.close()
    db.close()

    if user:
        return jsonify({"success": True, "account": user})
    return jsonify({"success": False, "message": "Account not found"}), 404


@app.route('/api/check-balance', methods=['POST'])
def check_balance():
    data = request.get_json()
    account = int(data.get('account_no'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT balance FROM accounts WHERE account_no=%s", (account,))
    user = cursor.fetchone()
    cursor.close()
    db.close()

    if user:
        return jsonify({"success": True, "balance": float(user['balance'])})
    return jsonify({"success": False, "message": "Account not found"}), 404


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
