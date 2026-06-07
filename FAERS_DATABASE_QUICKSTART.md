# 🏥 MedSafe FAERS Database Integration - Quick Start Guide

## What's New? 🎉

MedSafe now has a **separate FAERS database** for FDA drug interaction data!

### Changes Made:
✅ **New FAERS Database** (`faers.db`) - Dedicated SQLite database for FDA FAERS data  
✅ **New Module** (`faers_db.py`) - Complete database management for FAERS  
✅ **New CLI Tool** (`db_manage.py`) - Command-line interface for database operations  
✅ **Enhanced Integration** (`app.py`) - Uses FAERS database for analysis  
✅ **Better Tracking** (`check_history.py`) - Shows both databases  
✅ **Full Documentation** (`DATABASE_GUIDE.md`) - Complete technical reference  

---

## 📂 File Structure

```
medsafe project/
├── 🗄️  database.db                 ← Main app database (users, history)
├── 🗄️  faers.db                    ← NEW: FAERS interactions database
├── 📄 faers_interactions.json      ← FAERS data source (JSON)
├── 🐍 faers_db.py                  ← NEW: FAERS database module
├── 🐍 db_manage.py                 ← NEW: CLI management tool
├── 🐍 init_databases.py            ← NEW: Initialization script
├── 🐍 check_history.py             ← UPDATED: Enhanced viewer
├── 🐍 app.py                       ← UPDATED: Uses FAERS DB
└── 📖 DATABASE_GUIDE.md            ← Technical documentation
```

---

## 🚀 Quick Start

### 1. First-Time Setup
```bash
# Initialize both databases
python init_databases.py
```

This will:
- Create `database.db` (if not exists)
- Create `faers.db` with proper schema
- Load FAERS interactions from JSON
- Display statistics
- Verify everything is working

### 2. Start the Application
```bash
# Start Flask server
python app.py

# Then visit: http://localhost:5000
```

### 3. View Database Status
```bash
# See both databases at a glance
python check_history.py
```

---

## 🛠️ Database Management Commands

### FAERS Database Operations

**Show FAERS database info:**
```bash
python db_manage.py faers info
```

**List all interactions:**
```bash
python db_manage.py faers list
```

**List only dangerous interactions:**
```bash
python db_manage.py faers dangerous
```

**Search for specific interaction:**
```bash
python db_manage.py faers search warfarin aspirin
```

**Add new interaction:**
```bash
python db_manage.py faers add ibuprofen lithium 2 88 \
    "Lithium toxicity from reduced renal excretion" \
    "Renal competition" \
    "Avoid NSAIDs with lithium" \
    --alternative "Use paracetamol"
```

**Reinitialize FAERS database:**
```bash
python db_manage.py faers init
```

### Application Database Operations

**Show app statistics:**
```bash
python db_manage.py app stats
```

**List all users:**
```bash
python db_manage.py app users
```

**View analysis history:**
```bash
python db_manage.py app history
```

---

## 📊 Database Architecture

### Two-Database System

```
User Request
    ↓
[/api/analyze]
    ↓
    ├─→ Check FAERS Database (faers.db)
    │   ├─→ FOUND? Return with source "FAERS Database (FDA)"
    │   └─→ NOT FOUND? Continue...
    │
    ├─→ Check Local Rules (drugbank_local.json)
    │   ├─→ FOUND? Return with source "Rule-Based Local DrugBank"
    │   └─→ NOT FOUND? Continue...
    │
    └─→ ML Model Prediction (Ensemble)
        └─→ Return with source "Ensemble ML Model"
    ↓
Save Result to history table
    ↓
Return to User
```

### Database Responsibilities

| Database | Purpose | Tables | Data Type |
|----------|---------|--------|-----------|
| **database.db** | Application logic | users, history, audit_logs | User data, analysis records |
| **faers.db** | Drug data | interactions, metadata | FDA FAERS drug combinations |

---

## 🔍 How It Works

### Example: User Checks Drug Interaction

```
User: "Check Warfarin + Aspirin"
    ↓
System queries: SELECT * FROM faers.db/interactions 
                WHERE (drug_a='warfarin' AND drug_b='aspirin')
    ↓
FAERS Result Found:
    - Severity: 2 (Dangerous)
    - Risk: 95%
    - Source: FAERS Database (FDA)
    ↓
Save to database.db/history:
    - user_id: 1
    - drugs: "Warfarin, Aspirin"
    - severity_level: 2
    - risk_score: 95
    ↓
Display Result to User
```

---

## 💾 Database Files Explained

### database.db
- **Size**: ~100 KB (initial)
- **Tables**: 3 (users, history, audit_logs)
- **Purpose**: User accounts, analysis history, audit trail
- **Backed by**: SQLite
- **Access**: Via app.py functions

### faers.db
- **Size**: ~50 KB (initial)
- **Tables**: 2 (interactions, metadata)
- **Purpose**: FDA FAERS drug interaction data
- **Backed by**: SQLite
- **Access**: Via faers_db.py functions
- **Data Source**: faers_interactions.json

### faers_interactions.json
- **Size**: ~20 KB
- **Format**: JSON array of interaction objects
- **Purpose**: Source data for FAERS database
- **Use**: Loaded into faers.db during init

---

## 📈 Database Statistics

### Current FAERS Data
```
Total Interactions: 20+
├─ Dangerous (Level 2): 8
├─ Caution (Level 1): 6
└─ Safe (Level 0): 6+
```

### Severity Levels
- **0** = Safe ✅ (No known interaction)
- **1** = Caution ⚠️ (Monitoring required)
- **2** = Dangerous 🔴 (Contraindicated)

---

## 🔗 Integration Points

### app.py Uses FAERS
```python
from faers_db import get_interaction

# In hybrid_risk_assessment()
interaction = get_interaction("warfarin", "aspirin")
if interaction:
    return {
        "level": interaction["severity"],
        "score": interaction["risk_score"],
        "source": "FAERS Database (FDA)"
    }
```

### check_history.py Uses FAERS
```python
from faers_db import get_statistics, get_all_interactions

# Display FAERS statistics
stats = get_statistics()
print(f"Total: {stats['total']}, Dangerous: {stats['dangerous']}")
```

### Frontend Sees FAERS
```javascript
// Result shows:
{
    "source": "FAERS Database (FDA)",
    "level": 2,
    "score": 95,
    "mechanism": "Pharmacodynamic synergy"
}
```

---

## 🛡️ Data Security

### Constraints
- Email is unique (users table)
- Drug pairs are unique (interactions table)
- Severity is 0-2 only
- Risk score is 0-100 only

### Indexes for Performance
```sql
CREATE INDEX idx_drug_pair ON interactions(drug_a, drug_b);
CREATE INDEX idx_severity ON interactions(severity);
```

### SQL Injection Prevention
- ✅ All queries use parameterized statements
- ✅ No string concatenation for SQL

---

## 📝 Example Operations

### Add Custom Interaction
```python
from faers_db import add_interaction

add_interaction(
    drug_a="metformin",
    drug_b="contrast_dye",
    severity=1,
    risk_score=72,
    reason="Lactic acidosis if contrast causes kidney injury",
    mechanism="Renal impairment",
    precaution="Hold metformin 48h before/after contrast",
    alternative="Ensure adequate hydration"
)
```

### Query All Dangerous Interactions
```python
from faers_db import get_dangerous_interactions

dangers = get_dangerous_interactions()
for interaction in dangers:
    print(f"{interaction['drug_a']} + {interaction['drug_b']} "
          f"(Risk: {interaction['risk_score']}%)")
```

### Get Database Info
```python
from faers_db import get_db_info

info = get_db_info()
print(f"Last updated: {info['last_update']}")
print(f"Size: {info['size_mb']:.2f} MB")
```

---

## 🔄 Updating FAERS Data

### Option 1: Reload from JSON
```bash
python init_databases.py
```

### Option 2: Add via Python
```python
python db_manage.py faers add drug1 drug2 2 90 \
    "Reason here" "Mechanism here" "Precaution here"
```

### Option 3: Add programmatically
```python
from faers_db import add_interaction

add_interaction(...all parameters...)
```

---

## ⚙️ Configuration

### Database File Locations
```python
# faers_db.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAERS_DB_FILE = os.path.join(BASE_DIR, "faers.db")
FAERS_JSON_FILE = os.path.join(BASE_DIR, "faers_interactions.json")
```

### To change locations, edit:
1. `faers_db.py` - `FAERS_DB_FILE` path
2. `app.py` - imports and initialization

---

## 🐛 Troubleshooting

### "Database not found"
```bash
python init_databases.py
```

### "No interactions found"
```bash
# Check if data was loaded
python db_manage.py faers info

# If empty, load it
python init_databases.py
```

### "Connection refused"
```bash
# Make sure databases are initialized
python init_databases.py

# Check file permissions
ls -l faers.db database.db
```

### Test a query
```python
python
>>> from faers_db import get_interaction
>>> result = get_interaction("warfarin", "aspirin")
>>> print(result)
```

---

## 📚 More Information

For complete technical details, see:
- **DATABASE_GUIDE.md** - Full schema documentation
- **faers_db.py** - Source code with docstrings
- **db_manage.py** - CLI tool source

---

## 🎯 Next Steps

1. ✅ Run `init_databases.py` to set up
2. ✅ Run `python app.py` to start server
3. ✅ Register and test drug interactions
4. ✅ View history with `check_history.py`
5. ✅ Manage data with `db_manage.py`

---

## 📞 Support

### Check database status:
```bash
python check_history.py
```

### View FAERS interactions:
```bash
python db_manage.py faers list
```

### View app data:
```bash
python db_manage.py app stats
python db_manage.py app users
python db_manage.py app history
```

---

**Version**: 2.0 - Dual Database System  
**Last Updated**: June 7, 2026  
**Status**: Production Ready ✅
