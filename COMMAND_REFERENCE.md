# 🚀 MedSafe FAERS Integration - COMMAND REFERENCE CARD

**Print this page and keep it handy!**

---

## 🎯 FIRST-TIME SETUP

```bash
cd "d:\Deepika\medsafe project"
python init_databases.py
```

**What it does:**
- ✅ Creates `database.db` (if not exists)
- ✅ Creates `faers.db` with schema
- ✅ Loads 20 FAERS interactions
- ✅ Verifies setup is correct

---

## ▶️ START THE APPLICATION

```bash
python app.py
```

**Then open in browser:**
```
http://localhost:5000
```

**Features:**
- User registration (Patient/Doctor)
- Login & session persistence
- Drug interaction analysis
- History tracking

---

## 📊 DATABASE MANAGEMENT - FAERS

### Show Database Info
```bash
python db_manage.py faers info
```
**Shows:** Total interactions, Safe/Caution/Dangerous counts, database size, last updated

### List All Interactions
```bash
python db_manage.py faers list
```
**Shows:** All 20 interactions with details

### List Only Dangerous Interactions
```bash
python db_manage.py faers dangerous
```
**Shows:** 10 dangerous (Level 2) interactions

### Search Specific Drugs
```bash
python db_manage.py faers search warfarin aspirin
```
**Shows:** Details if interaction found

### Add New Interaction
```bash
python db_manage.py faers add drug1 drug2 severity risk_score reason mechanism precaution --alternative "alt_drugs"
```

**Example:**
```bash
python db_manage.py faers add metoprolol verapamil 2 92 "AV block risk" "Dual AV conduction inhibition" "Avoid combination" --alternative "Use beta-blocker or CCB separately"
```

**Parameters:**
- `drug1`, `drug2` = Drug names (string)
- `severity` = 0 (Safe), 1 (Caution), 2 (Dangerous)
- `risk_score` = 0-100 percentage
- `reason` = Why it's dangerous
- `mechanism` = How it works
- `precaution` = What to do
- `--alternative` = Recommended alternatives (optional)

### Reinitialize FAERS Database
```bash
python db_manage.py faers init
```
**Use when:** You've updated `faers_interactions.json`

---

## 👤 DATABASE MANAGEMENT - APPLICATION

### Show Application Statistics
```bash
python db_manage.py app stats
```
**Shows:** User count, analysis count, audit log summary

### List All Users
```bash
python db_manage.py app users
```
**Shows:** All registered users with role and verification status

### View Analysis History
```bash
python db_manage.py app history
```
**Shows:** Last 20 analyses with user, drugs, risk score, date

---

## 📈 GENERAL DATABASE TOOLS

### View Complete Database Status
```bash
python check_history.py
```
**Shows:**
- User count & details
- Analysis history
- FAERS statistics
- Top 5 dangerous interactions

### Diagnose Database Issues
```bash
python diagnose_db.py
```
**Shows:** Database file info, tables, schema verification

---

## 🧪 TESTING & VERIFICATION

### Test Python Module Imports
```bash
python -c "import faers_db; print('✅ FAERS module OK')"
python -c "import app; print('✅ App module OK')"
```

### Test Database Connection
```bash
python -c "from faers_db import get_faers_connection; conn = get_faers_connection(); print('✅ Database connected')"
```

### List Database Files
```bash
# PowerShell (Windows)
Get-ChildItem -Filter "*.db" -File

# Or check in Explorer
# Look for: database.db, faers.db
```

### Check FAERS Data Loaded
```bash
python db_manage.py faers info
# Should show: Total: 20
```

---

## 📁 FILE LOCATIONS

```
d:\Deepika\medsafe project\
├── database.db              ← Main application database
├── faers.db                 ← FAERS drug data
├── faers_interactions.json  ← FAERS source data
├── app.py                   ← Flask server
├── faers_db.py             ← FAERS module
├── db_manage.py            ← CLI tool
├── init_databases.py       ← Setup script
├── check_history.py        ← Database viewer
└── templates/
    └── index.html          ← Web interface
```

---

## 🔑 API ENDPOINTS (From index.html)

### User Authentication
```
POST /api/auth/register  - Create new user
POST /api/auth/login     - Login user
POST /api/auth/logout    - Logout user
GET  /api/auth/me        - Get current user
```

### Drug Analysis
```
POST /api/analyze
Input:  {"drugs": "drug1, drug2", "context": {...}}
Output: {"status": "success", "result": {...}}
```

### User History
```
GET /api/history
Output: {"status": "success", "history": [...]}
```

---

## 💊 SAMPLE DRUG COMBINATIONS TO TEST

### Dangerous (Level 2)
```bash
python db_manage.py faers search warfarin aspirin
python db_manage.py faers search ssri maoi
python db_manage.py faers search nitrates sildenafil
python db_manage.py faers search alcohol benzodiazepines
```

### Caution (Level 1)
```bash
python db_manage.py faers search metformin ibuprofen
python db_manage.py faers search lisinopril potassium
```

### Safe (Level 0)
```bash
python db_manage.py faers search paracetamol ibuprofen
python db_manage.py faers search vitamin mineral
```

---

## 🛠️ TROUBLESHOOTING COMMANDS

### Database Not Found?
```bash
python init_databases.py
```

### Want to Update FAERS Data?
```bash
# Edit faers_interactions.json, then:
python init_databases.py
```

### Want to Reset Everything?
```bash
# Delete databases (WARNING: Data loss!)
del database.db faers.db

# Reinitialize
python init_databases.py
```

### Want to Check Database Integrity?
```bash
python check_history.py
python db_manage.py faers info
```

### Want to Export Data?
```bash
python -c "
from faers_db import get_all_interactions
import json

interactions = get_all_interactions()
with open('faers_export.json', 'w') as f:
    json.dump([dict(i) for i in interactions], f, indent=2)
print('✅ Exported to faers_export.json')
"
```

---

## 🎯 TYPICAL WORKFLOW

### Day 1: Initial Setup
```bash
1. python init_databases.py          # Initialize
2. python app.py                     # Start server
3. Visit http://localhost:5000       # Test interface
```

### Daily: Check Status
```bash
python db_manage.py faers info       # FAERS status
python db_manage.py app stats        # App statistics
```

### When Needed: Manage Data
```bash
python db_manage.py faers search drug1 drug2    # Look up
python db_manage.py faers add ... ...           # Add new
python db_manage.py app history                 # View history
```

### When Updating FAERS
```bash
# Edit faers_interactions.json
python init_databases.py
python db_manage.py faers info       # Verify
```

---

## 📚 HELP & DOCUMENTATION

### Available Documents
```
START_HERE.md                    ← You are here!
DATABASE_GUIDE.md               ← Technical reference
FAERS_DATABASE_QUICKSTART.md    ← Quick start guide
IMPLEMENTATION_COMPLETE.md      ← Full details
INTEGRATION_SUMMARY.md          ← Integration info
```

### Quick Help
```bash
# For CLI commands
python db_manage.py -h

# For Python modules
python -c "import faers_db; help(faers_db.get_interaction)"
```

---

## ⌨️ KEYBOARD SHORTCUTS

### In Terminal
```
Ctrl+C          - Stop running command (e.g., stop Flask server)
Ctrl+L          - Clear screen
Up/Down Arrow   - Navigate command history
Tab             - Auto-complete
```

### In Browser (http://localhost:5000)
```
F12             - Open developer console
Ctrl+Shift+I    - Open inspector
Ctrl+R          - Refresh page
Ctrl+Shift+R    - Hard refresh (clear cache)
```

---

## 🔍 QUICK REFERENCE TABLE

| Task | Command |
|------|---------|
| Initialize | `python init_databases.py` |
| Start Server | `python app.py` |
| Check FAERS | `python db_manage.py faers info` |
| Search Drugs | `python db_manage.py faers search drug1 drug2` |
| Add Interaction | `python db_manage.py faers add ...` |
| View History | `python db_manage.py app history` |
| View Users | `python db_manage.py app users` |
| View Stats | `python db_manage.py app stats` |
| Full Status | `python check_history.py` |
| Diagnose | `python diagnose_db.py` |

---

## 📝 IMPORTANT NOTES

✅ **First Time:** Must run `init_databases.py` before anything else

✅ **Databases:** Both `database.db` and `faers.db` must exist

✅ **FAERS Data:** 20 interactions automatically loaded during init

✅ **Drug Names:** Automatically converted to lowercase for searching

✅ **Severity Levels:** 0=Safe, 1=Caution, 2=Dangerous

✅ **Risk Scores:** Always 0-100 percentage

✅ **Results:** Always show source attribution

---

## 🎯 MOST COMMON COMMANDS (Copy & Paste Ready)

```bash
# Setup
python init_databases.py

# Run Server
python app.py

# Check Status
python db_manage.py faers info

# Search Drug
python db_manage.py faers search warfarin aspirin

# View History
python db_manage.py app history

# View Users
python db_manage.py app users
```

---

## 📞 EMERGENCY TROUBLESHOOTING

**Server won't start?**
```bash
python init_databases.py  # Reinitialize
python app.py             # Try again
```

**Can't find interactions?**
```bash
python db_manage.py faers info  # Check if loaded
python init_databases.py        # Reload if needed
```

**Database locked?**
```bash
# Stop Flask server (Ctrl+C)
# Try again
```

**Import errors?**
```bash
# Verify files in correct directory
Get-ChildItem -Filter "*.py" -File
```

---

## ✅ VERIFICATION CHECKLIST

Before going live, verify:
```
☑ python init_databases.py runs without errors
☑ python db_manage.py faers info shows 20 interactions
☑ python app.py starts without errors
☑ http://localhost:5000 loads in browser
☑ Can register new user
☑ Can login with email/password
☑ Can check drug interaction
☑ Result shows FAERS source
☑ History is saved to database
☑ python check_history.py shows all data
```

---

## 🎓 LEARNING PATH

1. **Beginner:** Read START_HERE.md
2. **Intermediate:** Read FAERS_DATABASE_QUICKSTART.md
3. **Advanced:** Read DATABASE_GUIDE.md
4. **Expert:** Read source code (faers_db.py, app.py)

---

## 💾 BACKUP COMMANDS

```bash
# Backup databases
copy database.db database.db.backup
copy faers.db faers.db.backup

# Restore from backup
copy database.db.backup database.db
copy faers.db.backup faers.db

# Export FAERS data
python db_manage.py faers list > faers_export.txt
```

---

**Print This Page For Quick Reference!**

**Last Updated:** June 7, 2026  
**Status:** ✅ Production Ready
