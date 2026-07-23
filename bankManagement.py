import mysql.connector

# ---------------- DATABASE CONNECTION ---------------- #

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="svishal511",
    database="bank_system"
)

cursor = db.cursor()


# ---------------- CREATE ACCOUNT ---------------- #

def create_account():

    print("\n----- Create Account -----")

    account = int(input("Enter Account Number : "))
    cursor.execute("SELECT * FROM accounts WHERE account_no=%s", (account,))
    if cursor.fetchone():
        print("Account already exists!")
        return

    name = input("Enter Name : ")

    pin = int(input("Create 4 Digit PIN : "))

    amount = float(input("Initial Deposit : "))

    sql = """INSERT INTO accounts
            (account_no,name,pin,balance)
            VALUES(%s,%s,%s,%s)"""

    values = (account, name, pin, amount)

    cursor.execute(sql, values)
    db.commit()

    print("Account Created Successfully")


# ---------------- LOGIN ---------------- #

def login():

    account = int(input("\nAccount Number : "))
    pin = int(input("PIN : "))

    sql = """SELECT * FROM accounts
             WHERE account_no=%s AND pin=%s"""

    cursor.execute(sql, (account, pin))

    user = cursor.fetchone()

    if user:
        print("\nLogin Successful")
        account_menu(account)

    else:
        print("Invalid Account or PIN")


# ---------------- ACCOUNT MENU ---------------- #

def account_menu(account):

    while True:

        print("\n------ BANK MENU ------")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Check Balance")
        print("4. View Details")
        print("5. Logout")

        choice = input("Choose : ")

        if choice == "1":
            deposit(account)

        elif choice == "2":
            withdraw(account)

        elif choice == "3":
            check_balance(account)

        elif choice == "4":
            view_details(account)

        elif choice == "5":
            print("Logged Out")
            break

        else:
            print("Invalid Choice")


# ---------------- DEPOSIT ---------------- #

def deposit(account):

    amount = float(input("Deposit Amount : "))

    sql = """
    UPDATE accounts
    SET balance = balance + %s
    WHERE account_no=%s
    """

    cursor.execute(sql, (amount, account))
    db.commit()

    print("Money Deposited Successfully")


# ---------------- WITHDRAW ---------------- #

def withdraw(account):

    amount = float(input("Withdraw Amount : "))

    cursor.execute(
        "SELECT balance FROM accounts WHERE account_no=%s",
        (account,)
    )

    balance = cursor.fetchone()[0]

    if amount > balance:
        print("Insufficient Balance")

    else:

        sql = """
        UPDATE accounts
        SET balance=balance-%s
        WHERE account_no=%s
        """

        cursor.execute(sql, (amount, account))
        db.commit()

        print("Withdrawal Successful")


# ---------------- CHECK BALANCE ---------------- #

def check_balance(account):

    cursor.execute(
        "SELECT balance FROM accounts WHERE account_no=%s",
        (account,)
    )

    balance = cursor.fetchone()[0]

    print(f"Current Balance : ₹{balance}")


# ---------------- VIEW DETAILS ---------------- #

def view_details(account):

    cursor.execute(
        "SELECT account_no,name,balance FROM accounts WHERE account_no=%s",
        (account,)
    )

    data = cursor.fetchone()

    print("\nAccount Number :", data[0])
    print("Name :", data[1])
    print("Balance : ₹", data[2])


# ---------------- MAIN MENU ---------------- #

while True:

    print("\n====== BANK MANAGEMENT SYSTEM ======")
    print("1. Create Account")
    print("2. Login")
    print("3. Exit")

    option = input("Enter Choice : ")

    if option == "1":
        create_account()

    elif option == "2":
        login()

    elif option == "3":
        print("Thank You")
        break

    else:
        print("Invalid Choice")