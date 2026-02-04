from flask import Flask, request, jsonify
from database import get_db_connection
import mysql.connector

app = Flask(__name__)

# ---------------------------------------------------------
# 1. WALLET TOP-UP (Requirement 1)
# ---------------------------------------------------------
@app.route('/topup', methods=['POST'])
def topup():
    data = request.json
    user_id = data.get('user_id')
    amount = data.get('amount')
    txn_id = data.get('transaction_id') # Idempotency Key

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        conn.start_transaction()
        
        # Get user's wallet ID
        cursor.execute("SELECT id FROM wallets WHERE owner_id = %s AND owner_type = 'user'", (user_id,))
        wallet = cursor.fetchone()
        if not wallet:
            return jsonify({"error": "User wallet not found"}), 404
        
        wallet_id = wallet[0]

        # Record in Ledger (Idempotency check: unique transaction_id will fail if repeated)
        cursor.execute(
            "INSERT INTO ledger_entries (transaction_id, wallet_id, amount, description) VALUES (%s, %s, %s, %s)",
            (txn_id, wallet_id, amount, "Top-up: Credit Purchase")
        )
        
        # Update Balance
        cursor.execute("UPDATE wallets SET balance = balance + %s WHERE id = %s", (amount, wallet_id))
        
        conn.commit()
        return jsonify({"message": "Top-up successful"}), 200
    except mysql.connector.Error as err:
        conn.rollback()
        # If txn_id exists, MySQL throws error 1062 (Duplicate entry)
        if err.errno == 1062:
            return jsonify({"error": "Duplicate transaction detected"}), 409
        return jsonify({"error": str(err)}), 400
    finally:
        cursor.close()
        conn.close()

# ---------------------------------------------------------
# 2. BONUS / INCENTIVE (Requirement 2)
# ---------------------------------------------------------
@app.route('/bonus', methods=['POST'])
def issue_bonus():
    data = request.json
    user_id = data.get('user_id')
    amount = data.get('amount')
    txn_id = data.get('transaction_id')

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        conn.start_transaction()
        
        cursor.execute("SELECT id FROM wallets WHERE owner_id = %s", (user_id,))
        wallet = cursor.fetchone()
        
        # Record Bonus in Ledger
        cursor.execute(
            "INSERT INTO ledger_entries (transaction_id, wallet_id, amount, description) VALUES (%s, %s, %s, %s)",
            (txn_id, wallet[0], amount, "Bonus: Referral/Incentive")
        )
        
        # Update Balance
        cursor.execute("UPDATE wallets SET balance = balance + %s WHERE owner_id = %s", (amount, user_id))
        
        conn.commit()
        return jsonify({"message": "Bonus issued"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()

# ---------------------------------------------------------
# 3. PURCHASE / SPEND (Requirement 3 + Concurrency Control)
# ---------------------------------------------------------
@app.route('/spend', methods=['POST'])
def spend_credits():
    data = request.json
    user_id = data.get('user_id')
    amount = data.get('amount')
    txn_id = data.get('transaction_id')

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        conn.start_transaction()
        
        # CONCURRENCY CONTROL: Lock the row so no one else can read/write it yet
        cursor.execute("SELECT id, balance FROM wallets WHERE owner_id = %s FOR UPDATE", (user_id,))
        wallet = cursor.fetchone()

        if not wallet or wallet[1] < amount:
            return jsonify({"error": "Insufficient funds"}), 400

        wallet_id = wallet[0]

        # Record Spend in Ledger
        cursor.execute(
            "INSERT INTO ledger_entries (transaction_id, wallet_id, amount, description) VALUES (%s, %s, %s, %s)",
            (txn_id, wallet_id, -amount, "Spend: In-game purchase")
        )
        
        # Update Balance
        cursor.execute("UPDATE wallets SET balance = balance - %s WHERE id = %s", (amount, wallet_id))
        
        conn.commit()
        return jsonify({"message": "Purchase successful"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()

# ---------------------------------------------------------
# 4. GET BALANCE (Requirement B)
# ---------------------------------------------------------
@app.route('/balance/<int:user_id>', methods=['GET'])
def get_balance(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT balance FROM wallets WHERE owner_id = %s", (user_id,))
        result = cursor.fetchone()
        if result:
            return jsonify(result), 200
        return jsonify({"error": "User not found"}), 404
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(debug=True,port=8080)