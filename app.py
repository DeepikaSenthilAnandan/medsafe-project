import os
import json
import sqlite3
import pickle
import numpy as np
import lightgbm as lgb
from functools import wraps
from flask import Flask, request, jsonify, render_template, session
from werkzeug.security import generate_password_hash, check_password_hash
from faers_db import get_faers_connection, init_faers_db, load_faers_from_json, get_interaction

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "replace-with-secure-secret")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "database.db")
DRUGBANK_FILE = os.path.join(BASE_DIR, "drugbank_local.json")
FAERS_FILE = os.path.join(BASE_DIR, "faers_interactions.json")
LOGISTIC_MODEL_PATH = os.path.join(BASE_DIR, "models", "logistic_model.pkl")
LIGHTGBM_MODEL_PATH = os.path.join(BASE_DIR, "models", "lightgbm_model.txt")

# Initialize FAERS Database
try:
    init_faers_db()
    load_faers_from_json()
except Exception as e:
    print(f"Warning: Failed to initialize FAERS database: {e}")

# Helper function to get SQLite connection
def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize Database Schema
def init_db():
    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                role TEXT NOT NULL,
                doctor_code TEXT,
                specialization TEXT,
                experience INTEGER,
                verified INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                drugs TEXT NOT NULL,
                severity_level INTEGER NOT NULL,
                risk_score INTEGER NOT NULL,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                detail TEXT,
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

# Ensure the database tables exist before handling requests
init_db()


def log_audit(user_id, action, detail=None):
    ip_address = request.remote_addr if request else None
    user_agent = request.headers.get("User-Agent") if request else None
    with get_db_connection() as conn:
        conn.execute("""
            INSERT INTO audit_logs (user_id, action, detail, ip_address, user_agent)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, action, detail, ip_address, user_agent))
        conn.commit()


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"status": "error", "message": "Authentication required"}), 401
        return fn(*args, **kwargs)
    return wrapper

# Load Rule-Based Local DrugBank System
def load_rules():
    if os.path.exists(DRUGBANK_FILE):
        with open(DRUGBANK_FILE, "r") as f:
            return json.load(f)
    return []

# Enhanced Risk Assessment with FAERS Database
def hybrid_risk_assessment(drugs, medical_context):
    # 1. Check FAERS Database first (from faers.db)
    drugs_lower = [d.lower().strip() for d in drugs]
    
    # Check all drug pairs against FAERS database
    for i in range(len(drugs_lower)):
        for j in range(i+1, len(drugs_lower)):
            interaction = get_interaction(drugs_lower[i], drugs_lower[j])
            if interaction:
                return {
                    "level": interaction["severity"],
                    "score": interaction["risk_score"],
                    "mechanism": interaction["mechanism"],
                    "precaution": interaction["precaution"],
                    "alternative": interaction["alternative"],
                    "reason": interaction["reason"],
                    "source": "FAERS Database (FDA)"
                }
    
    # 2. Check Rule-Based Local DrugBank System
    rules = load_rules()
    for rule in rules:
        if (rule["drug_a"].lower() in drugs_lower and rule["drug_b"].lower() in drugs_lower) or \
           (rule["drug_b"].lower() in drugs_lower and rule["drug_a"].lower() in drugs_lower):
            return {
                "level": rule["severity_level"],
                "score": rule["risk_score"],
                "mechanism": rule["mechanism"],
                "precaution": rule["precaution"],
                "alternative": rule["alternative"],
                "source": "Rule-Based Local DrugBank System"
            }

    # 3. Machine Learning Predictive Check (Failsafe fallback)
    try:
        dosage = medical_context.get("dosage", 250)
        age = medical_context.get("age", 45)
        liver = medical_context.get("liver_impairment", 0)
        kidney = medical_context.get("kidney_impairment", 0)
        tier = 1
        
        input_features = np.array([[dosage, age, liver, kidney, tier]], dtype=float)

        # Predict using Logistic Regression
        with open(LOGISTIC_MODEL_PATH, "rb") as f:
            lr_model = pickle.load(f)
        lr_probs = lr_model.predict_proba(input_features)[0]

        # Predict using LightGBM
        lgb_model = lgb.Booster(model_file=LIGHTGBM_MODEL_PATH)
        lgb_probs = lgb_model.predict(input_features)[0]

        # Ensemble Average Probability Mapping
        combined_probs = (lr_probs + lgb_probs) / 2
        pred_level = int(np.argmax(combined_probs))
        calculated_score = int(combined_probs[pred_level] * 100)

        mechanisms = ["No distinct rules matching molecular properties.", "Minor predictive chemical structure overlay detected.", "High risk structural pattern detected by machine learning model."]
        precautions = ["Follow standard guidelines.", "Monitor physiological symptoms closely.", "Seek doctor advice immediately before mixing these prescriptions."]
        
        return {
            "level": pred_level,
            "score": max(calculated_score, 10 if pred_level > 0 else 2),
            "mechanism": mechanisms[pred_level],
            "precaution": precautions[pred_level],
            "alternative": "Consult a healthcare provider to secure an alternative prescription profile.",
            "source": "Ensemble ML Model (LightGBM + Logistic Regression)"
        }
    except Exception as e:
        return {"level": 0, "score": 0, "mechanism": "Clear", "precaution": "", "alternative": "", "source": "Fallback"}

# --- ROUTES ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()
    first_name = data.get("first_name", "").strip()
    last_name = data.get("last_name", "").strip()
    role = data.get("role", "patient").strip().lower()
    specialization = data.get("specialization")
    experience = data.get("experience", 0)

    if not email or not password or not first_name or not last_name:
        return jsonify({"status": "error", "message": "Email, password, first name and last name are required."}), 400

    password_hash = generate_password_hash(password)
    doc_code = f"DR-{last_name.upper()[:4]}" if role == 'doctor' else None
    verified = 1 if doc_code else 0

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (email, password, first_name, last_name, role, doctor_code, specialization, experience, verified)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (email, password_hash, first_name, last_name, role, doc_code, specialization, experience, verified))
            conn.commit()
            user_id = cursor.lastrowid
        log_audit(user_id, "register", f"role={role}")
        return jsonify({"status": "success", "message": "Account created successfully"}), 201
    except sqlite3.IntegrityError:
        log_audit(None, "failed_register", f"duplicate email {email}")
        return jsonify({"status": "error", "message": "Email already exists"}), 400

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if not email or not password:
        return jsonify({"status": "error", "message": "Email and password are required."}), 400

    with get_db_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

    if user and check_password_hash(user["password"], password):
        session.clear()
        session["user_id"] = user["id"]
        session["email"] = user["email"]
        session["role"] = user["role"]
        log_audit(user["id"], "login", "successful login")
        return jsonify({
            "status": "success",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "first": user["first_name"],
                "last": user["last_name"],
                "role": user["role"],
                "code": user["doctor_code"]
            }
        })

    if user:
        log_audit(user["id"], "failed_login", "invalid password")
    else:
        log_audit(None, "failed_login", f"unknown email {email}")

    return jsonify({"status": "error", "message": "Invalid email or credentials"}), 401

@app.route('/api/auth/me', methods=['GET'])
def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"status": "error", "message": "Not authenticated"}), 401
    with get_db_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404
    return jsonify({
        "status": "success",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "first": user["first_name"],
            "last": user["last_name"],
            "role": user["role"],
            "code": user["doctor_code"],
            "specialization": user["specialization"],
            "verified": user["verified"]
        }
    })

@app.route('/api/auth/logout', methods=['POST'])
@login_required
def logout():
    user_id = session.get("user_id")
    if user_id:
        log_audit(user_id, "logout", "user logged out")
    session.clear()
    return jsonify({"status": "success", "message": "Logged out successfully"}), 200

@app.route('/api/analyze', methods=['POST'])
@login_required
def analyze():
    data = request.get_json() or {}
    drugs_list = [d.strip().lower() for d in data.get("drugs", "").split(",") if d.strip()]

    if len(drugs_list) < 2:
        return jsonify({"status": "error", "message": "Provide at least 2 distinct medications to evaluate interactions."}), 400

    assessment = hybrid_risk_assessment(drugs_list, data.get("context", {}))
    user_id = session["user_id"]

    # Store in database
    with get_db_connection() as conn:
        conn.execute("INSERT INTO history (user_id, drugs, severity_level, risk_score) VALUES (?, ?, ?, ?)",
                     (user_id, ", ".join(drugs_list).title(), assessment["level"], assessment["score"]))
        conn.commit()

    log_audit(user_id, "drug_analysis", f"drugs={', '.join(drugs_list)} level={assessment['level']} score={assessment['score']}")

    return jsonify({"status": "success", "result": assessment})

@app.route('/api/history', methods=['GET'])
@login_required
def get_history():
    user_id = session["user_id"]
    with get_db_connection() as conn:
        rows = conn.execute("SELECT * FROM history WHERE user_id = ? ORDER BY analysis_date DESC", (user_id,)).fetchall()
    history_list = [{"id": r["id"], "drugs": r["drugs"], "severity_level": r["severity_level"], "risk_score": r["risk_score"], "analysis_date": r["analysis_date"]} for r in rows]
    return jsonify({"status": "success", "history": history_list})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)