# MedSafe Database Architecture

## Overview
MedSafe uses a dual-database architecture:
1. **database.db** - Application data (users, history, audit logs)
2. **faers.db** - FDA FAERS drug interaction data

## Database Files

### 1. database.db (Main Application Database)
**Location**: `d:\Deepika\medsafe project\database.db`  
**Purpose**: Stores user profiles, analysis history, and audit logs

#### Schema:

**users table**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    role TEXT NOT NULL,              -- 'patient', 'doctor', 'guest'
    doctor_code TEXT,                -- Unique code for doctors
    specialization TEXT,              -- Medical specialization
    experience INTEGER,               -- Years of experience
    verified INTEGER DEFAULT 0,       -- 1=verified, 0=not verified
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**history table**
```sql
CREATE TABLE history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    drugs TEXT NOT NULL,              -- Drug combination analyzed
    severity_level INTEGER NOT NULL,  -- 0=Safe, 1=Caution, 2=Dangerous
    risk_score INTEGER NOT NULL,      -- 0-100 percentage
    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**audit_logs table**
```sql
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,             -- 'login', 'register', 'drug_analysis', etc
    detail TEXT,                      -- Additional details
    ip_address TEXT,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. faers.db (FAERS Database)
**Location**: `d:\Deepika\medsafe project\faers.db`  
**Purpose**: Stores FDA FAERS drug interaction data

#### Schema:

**interactions table**
```sql
CREATE TABLE interactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    drug_a TEXT NOT NULL,             -- First drug name (lowercase)
    drug_b TEXT NOT NULL,             -- Second drug name (lowercase)
    severity INTEGER NOT NULL,        -- 0=Safe, 1=Caution, 2=Dangerous
    risk_score INTEGER NOT NULL,      -- 0-100 percentage
    reason TEXT NOT NULL,             -- FDA reason for interaction
    mechanism TEXT NOT NULL,          -- Biological mechanism
    precaution TEXT NOT NULL,         -- Recommended precautions
    alternative TEXT,                 -- Alternative medications
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(drug_a, drug_b)            -- Prevent duplicates
);
```

**Indexes**:
```sql
CREATE INDEX idx_drug_pair ON interactions(drug_a, drug_b);
CREATE INDEX idx_severity ON interactions(severity);
```

**metadata table**
```sql
CREATE TABLE metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT UNIQUE NOT NULL,         -- Metadata key
    value TEXT NOT NULL,              -- Metadata value
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Data Sources

### FAERS Data
- **Source**: `faers_interactions.json` (FDA Adverse Event Reporting System)
- **Records**: 20+ critical drug interactions
- **Update Frequency**: Can be updated manually or via script

### Local Rules
- **Source**: `drugbank_local.json`
- **Purpose**: Backup rule-based verification system
- **Format**: Rule-based drug interaction patterns

### ML Models
- **LightGBM Model**: `models/lightgbm_model.txt`
- **Logistic Regression**: `models/logistic_model.pkl`
- **Purpose**: Fallback predictive model for unknown interactions

## Risk Assessment Priority

The system checks interactions in this order:

```
1. FAERS Database (faers.db)
    ↓ [Found → Return FAERS result]
2. Local DrugBank Rules (drugbank_local.json)
    ↓ [Found → Return rule-based result]
3. ML Model Ensemble
    ↓ [Always returns prediction]
```

## Module Usage

### faers_db.py
Main module for FAERS database operations

**Key Functions**:
```python
from faers_db import (
    get_interaction,           # Get interaction between two drugs
    search_interactions_by_severity,  # Find all interactions at level
    get_dangerous_interactions,       # Level 2 only
    get_statistics,           # Database statistics
    add_interaction,          # Add new interaction
    init_faers_db,           # Initialize database
    load_faers_from_json,    # Load from JSON
)
```

**Example**:
```python
from faers_db import get_interaction

# Find interaction
result = get_interaction("warfarin", "aspirin")
if result:
    print(f"Severity: {result['severity']}")
    print(f"Risk Score: {result['risk_score']}%")
    print(f"Precaution: {result['precaution']}")
```

## Initialization

### First Time Setup
```bash
python init_databases.py
```

This will:
1. Create both databases
2. Initialize schemas
3. Load FAERS data from JSON
4. Display statistics
5. Verify setup

### Manual Operations

**Check database status**:
```bash
python check_history.py
```

**Manage FAERS data**:
```bash
python faers_db.py
```

**Add new interaction**:
```python
from faers_db import add_interaction

add_interaction(
    drug_a="drug_name_1",
    drug_b="drug_name_2",
    severity=2,
    risk_score=95,
    reason="FDA FAERS: Reason",
    mechanism="Pharmacological mechanism",
    precaution="Recommended action",
    alternative="Alternative drugs"
)
```

## API Endpoints

### Analysis with Database
**POST** `/api/analyze`
```json
{
    "drugs": "warfarin, aspirin",
    "context": {}
}
```

**Response**:
```json
{
    "status": "success",
    "result": {
        "level": 2,
        "score": 95,
        "mechanism": "Pharmacodynamic synergy",
        "precaution": "Avoid combination",
        "alternative": "Use alternative anticoagulant",
        "reason": "FAERS: Severe bleeding risk",
        "source": "FAERS Database (FDA)"
    }
}
```

### History Retrieval
**GET** `/api/history`

**Response**:
```json
{
    "status": "success",
    "history": [
        {
            "id": 1,
            "drugs": "Warfarin, Aspirin",
            "severity_level": 2,
            "risk_score": 95,
            "analysis_date": "2024-01-15 10:30:45"
        }
    ]
}
```

## Database Statistics

### Current Data
- **Total Interactions**: 20+
- **Dangerous (Level 2)**: 8
- **Caution (Level 1)**: 6
- **Safe (Level 0)**: 6+

### Database Sizes
- **database.db**: ~100 KB (initial)
- **faers.db**: ~50 KB (initial)

## Maintenance

### Backup
```bash
# Backup main database
cp database.db database.db.backup

# Backup FAERS database
cp faers.db faers.db.backup
```

### Update FAERS Data
```bash
# Edit faers_interactions.json
# Then reload:
python init_databases.py
```

### Query Examples
```python
from faers_db import get_faers_connection

conn = get_faers_connection()

# Get all dangerous interactions
dangerous = conn.execute(
    "SELECT * FROM interactions WHERE severity = 2"
).fetchall()

# Get interactions by drug
drug_interactions = conn.execute(
    "SELECT * FROM interactions WHERE drug_a = ? OR drug_b = ?",
    ('ibuprofen', 'ibuprofen')
).fetchall()

conn.close()
```

## Data Integrity

### Constraints
- Email must be unique (users)
- Drug pair must be unique (interactions)
- severity must be 0, 1, or 2
- risk_score must be 0-100

### Indexes
- `idx_drug_pair`: Fast lookup for drug combinations
- `idx_severity`: Quick filtering by severity level

## Security

- ✅ Parameterized queries (SQL injection prevention)
- ✅ Password hashing (werkzeug)
- ✅ Session-based auth
- ✅ Audit logging
- ✅ Role-based access

## Troubleshooting

### Database not found
```bash
python init_databases.py
```

### FAERS data not loading
```bash
# Check JSON format
python -m json.tool faers_interactions.json

# Reload data
python faers_db.py
```

### Connection errors
```python
# Test connection
from faers_db import get_faers_connection
conn = get_faers_connection()
print("✅ Connected!")
```

## File Structure
```
medsafe project/
├── database.db                 # Main application database
├── faers.db                   # FAERS drug interactions database
├── faers_interactions.json    # FAERS data source
├── faers_db.py               # FAERS database management
├── init_databases.py         # Initialization script
├── check_history.py          # Database viewer
├── app.py                    # Flask application
└── templates/
    └── index.html            # Frontend
```

---

**Last Updated**: June 7, 2026  
**Version**: 2.0 - Dual Database System
