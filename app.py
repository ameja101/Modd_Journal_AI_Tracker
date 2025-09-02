from flask import Flask, request, jsonify, session
import mysql.connector
from mysql.connector import pooling, Error as MySQLError
import requests
import os
import sys

# Ensure we can import sibling config module from parent directory
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from config import DB_CONFIG, HUGGINGFACE_API_URL, HUGGINGFACE_API_KEY
from supabase import create_client, Client
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = "supersecretkey"
CORS(app)

# MySQL connection pool (lazy init)
connection_pool = None

# Database connection
def get_db_connection():
    global connection_pool
    try:
        if connection_pool is None:
            connection_pool = pooling.MySQLConnectionPool(
                pool_name="mood_pool",
                pool_size=5,
                pool_reset_session=True,
                **DB_CONFIG
            )
        conn = connection_pool.get_connection()
        # Ensure connection is alive
        conn.ping(reconnect=True, attempts=1, delay=0)
        return conn
    except MySQLError as e:
        raise e

@app.route('/db-health', methods=['GET'])
def db_health():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        cur.close()
        conn.close()
        return jsonify({"status": "ok"})
    except Exception as exc:
        return jsonify({"status": "error", "message": str(exc)}), 500

# Analyze text using Hugging Face API
def analyze_mood(text):
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    response = requests.post(HUGGINGFACE_API_URL, headers=headers, json={"inputs": text})
    result = response.json()[0][0]
    return result["label"], round(result["score"] * 100, 2)

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    entry = data["entry"]
    mood, score = analyze_mood(entry)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO journal (entry, mood, score) VALUES (%s, %s, %s)", (entry, mood, score))
    conn.commit()
    created_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"id": created_id, "entry": entry, "mood": mood, "score": score}), 201

# Journal endpoints
@app.route('/journal', methods=['POST'])
def create_journal_entry():
    data = request.get_json(force=True)
    entry = data.get('entry', '').strip()
    if not entry:
        return jsonify({"error": "'entry' is required"}), 400

    mood, score = analyze_mood(entry)

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO journal (entry, mood, score) VALUES (%s, %s, %s)",
            (entry, mood, score)
        )
        conn.commit()
        created_id = cursor.lastrowid
    finally:
        cursor.close()
        conn.close()

    return jsonify({"id": created_id, "entry": entry, "mood": mood, "score": score}), 201

@app.route('/journal', methods=['GET'])
def list_journal_entries():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, entry, mood, score, created_at FROM journal ORDER BY created_at DESC")
        rows = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    entries = [
        {
            "id": row[0],
            "entry": row[1],
            "mood": row[2],
            "score": row[3],
            "created_at": row[4].isoformat() if hasattr(row[4], 'isoformat') else row[4],
        }
        for row in rows
    ]
    return jsonify(entries)

@app.route('/journal/<int:entry_id>', methods=['GET'])
def get_journal_entry(entry_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, entry, mood, score, created_at FROM journal WHERE id = %s",
            (entry_id,)
        )
        row = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    if not row:
        return jsonify({"error": "Not found"}), 404

    entry = {
        "id": row[0],
        "entry": row[1],
        "mood": row[2],
        "score": row[3],
        "created_at": row[4].isoformat() if hasattr(row[4], 'isoformat') else row[4],
    }
    return jsonify(entry)
# Payment integration routes

import os, requests

INTASEND_API_KEY = os.getenv("INTASEND_API_KEY")
INTASEND_SECRET_KEY = os.getenv("INTASEND_SECRET_KEY")

@app.route('/subscribe', methods=['POST'])
def subscribe():
    data = request.json
    payload = {
        "public_key": INTASEND_API_KEY,
        "amount": data.get("amount", 5),  # e.g., $5
        "currency": "USD",
        "email": data["email"]
    }
    # Create checkout session
    response = requests.post(
        "https://sandbox.intasend.com/api/v1/checkout/",
        json=payload,
        auth=(INTASEND_API_KEY, INTASEND_SECRET_KEY)
    )
    return jsonify(response.json())

@app.route('/payment-webhook', methods=['POST'])
def payment_webhook():
    payment_data = request.json
    if payment_data.get("status") == "PAID":
        user_email = payment_data["email"]
        # Update user in DB → users.plan = "pro"
        print(f"User {user_email} upgraded to PRO!")
    return "OK", 200


# Supabase configuration

# Supabase connection
SUPABASE_URL = "https://hnnnhxelvlesuzwuheav.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imhubm5oeGVsdmxlc3V6d3VoZWF2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTY3NDgxMTAsImV4cCI6MjA3MjMyNDExMH0.5q0-7fNpqaR9cqTrNa_v52Q7Ju7MLO-c6OnLBFwfWY4"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    # Check user in Supabase
    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    if response.user:
        # Retrieve user plan
        user_data = supabase.table('users').select('plan').eq('email', email).single().execute()
        plan = user_data.data['plan'] if user_data.data else "free"

        session['user'] = {"email": email, "plan": plan}
        return jsonify({"status": "success", "plan": plan})
    else:
        return jsonify({"status": "error", "message": "Invalid credentials"}), 401

@app.route('/user', methods=['GET'])
def get_user():
    if 'user' in session:
        return jsonify(session['user'])
    return jsonify({"status": "error", "message": "Not logged in"}), 401


if __name__ == "__main__":
    app.run(debug=True)