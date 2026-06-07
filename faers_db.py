"""
FAERS Database Management
Handles all FAERS (FDA Adverse Event Reporting System) data operations
"""

import sqlite3
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAERS_DB_FILE = os.path.join(BASE_DIR, "faers.db")
FAERS_JSON_FILE = os.path.join(BASE_DIR, "faers_interactions.json")


def get_faers_connection():
    """Get connection to FAERS database"""
    conn = sqlite3.connect(FAERS_DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_faers_db():
    """Initialize FAERS database schema"""
    with get_faers_connection() as conn:
        # Interactions table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                drug_a TEXT NOT NULL,
                drug_b TEXT NOT NULL,
                severity INTEGER NOT NULL,
                risk_score INTEGER NOT NULL,
                reason TEXT NOT NULL,
                mechanism TEXT NOT NULL,
                precaution TEXT NOT NULL,
                alternative TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(drug_a, drug_b)
            )
        """)
        
        # Index for fast lookups
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_drug_pair 
            ON interactions(drug_a, drug_b)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_severity 
            ON interactions(severity)
        """)
        
        # Metadata table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()


def load_faers_from_json():
    """Load FAERS interactions from JSON file into database"""
    if not os.path.exists(FAERS_JSON_FILE):
        print(f"FAERS JSON file not found: {FAERS_JSON_FILE}")
        return False
    
    try:
        with open(FAERS_JSON_FILE, 'r') as f:
            interactions = json.load(f)
        
        with get_faers_connection() as conn:
            cursor = conn.cursor()
            
            # Clear existing data
            cursor.execute("DELETE FROM interactions")
            
            # Insert interactions
            for interaction in interactions:
                cursor.execute("""
                    INSERT INTO interactions 
                    (drug_a, drug_b, severity, risk_score, reason, mechanism, precaution, alternative)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    interaction.get('drug_a', '').lower().strip(),
                    interaction.get('drug_b', '').lower().strip(),
                    interaction.get('severity', 0),
                    interaction.get('risk_score', 0),
                    interaction.get('reason', ''),
                    interaction.get('mechanism', ''),
                    interaction.get('precaution', ''),
                    interaction.get('alternative', '')
                ))
            
            # Update metadata
            cursor.execute("DELETE FROM metadata WHERE key = 'last_update'")
            cursor.execute(
                "INSERT INTO metadata (key, value) VALUES (?, datetime('now'))",
                ('last_update',)
            )
            
            conn.commit()
            print(f"Loaded {len(interactions)} FAERS interactions into database")
            return True
    except Exception as e:
        print(f"Error loading FAERS data: {e}")
        return False


def get_interaction(drug_a, drug_b):
    """
    Get interaction between two drugs from FAERS database
    Returns: dict with interaction details or None if not found
    """
    drug_a = drug_a.lower().strip()
    drug_b = drug_b.lower().strip()
    
    with get_faers_connection() as conn:
        # Try both drug orderings
        row = conn.execute("""
            SELECT * FROM interactions 
            WHERE (drug_a = ? AND drug_b = ?) OR (drug_a = ? AND drug_b = ?)
            LIMIT 1
        """, (drug_a, drug_b, drug_b, drug_a)).fetchone()
        
        if row:
            return {
                'id': row['id'],
                'drug_a': row['drug_a'],
                'drug_b': row['drug_b'],
                'severity': row['severity'],
                'risk_score': row['risk_score'],
                'reason': row['reason'],
                'mechanism': row['mechanism'],
                'precaution': row['precaution'],
                'alternative': row['alternative']
            }
    return None


def search_interactions_by_severity(severity_level):
    """Get all interactions at a specific severity level"""
    with get_faers_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM interactions 
            WHERE severity = ? 
            ORDER BY risk_score DESC
        """, (severity_level,)).fetchall()
        
        return [dict(row) for row in rows]


def get_all_interactions():
    """Get all FAERS interactions"""
    with get_faers_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM interactions 
            ORDER BY severity DESC, risk_score DESC
        """).fetchall()
        
        return [dict(row) for row in rows]


def get_dangerous_interactions():
    """Get all dangerous (level 2) interactions"""
    return search_interactions_by_severity(2)


def get_caution_interactions():
    """Get all caution (level 1) interactions"""
    return search_interactions_by_severity(1)


def get_safe_interactions():
    """Get all safe (level 0) interactions"""
    return search_interactions_by_severity(0)


def add_interaction(drug_a, drug_b, severity, risk_score, reason, mechanism, precaution, alternative=""):
    """Add or update an interaction in FAERS database"""
    drug_a = drug_a.lower().strip()
    drug_b = drug_b.lower().strip()
    
    try:
        with get_faers_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO interactions 
                (drug_a, drug_b, severity, risk_score, reason, mechanism, precaution, alternative, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (drug_a, drug_b, severity, risk_score, reason, mechanism, precaution, alternative))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error adding interaction: {e}")
        return False


def get_statistics():
    """Get FAERS database statistics"""
    with get_faers_connection() as conn:
        cursor = conn.cursor()
        
        total = cursor.execute("SELECT COUNT(*) FROM interactions").fetchone()[0]
        dangerous = cursor.execute("SELECT COUNT(*) FROM interactions WHERE severity = 2").fetchone()[0]
        caution = cursor.execute("SELECT COUNT(*) FROM interactions WHERE severity = 1").fetchone()[0]
        safe = cursor.execute("SELECT COUNT(*) FROM interactions WHERE severity = 0").fetchone()[0]
        
        return {
            'total': total,
            'dangerous': dangerous,
            'caution': caution,
            'safe': safe
        }


def get_db_info():
    """Get FAERS database information"""
    with get_faers_connection() as conn:
        cursor = conn.cursor()
        
        # Get last update
        last_update = cursor.execute(
            "SELECT value FROM metadata WHERE key = 'last_update'"
        ).fetchone()
        
        return {
            'database_file': FAERS_DB_FILE,
            'exists': os.path.exists(FAERS_DB_FILE),
            'size_mb': os.path.getsize(FAERS_DB_FILE) / (1024*1024) if os.path.exists(FAERS_DB_FILE) else 0,
            'last_update': last_update[0] if last_update else 'Never'
        }


if __name__ == "__main__":
    # Initialize database
    init_faers_db()
    print("✅ FAERS database initialized")
    
    # Load data from JSON
    load_faers_from_json()
    
    # Print statistics
    stats = get_statistics()
    print(f"\n📊 FAERS Database Statistics:")
    print(f"   Total Interactions: {stats['total']}")
    print(f"   Dangerous (Level 2): {stats['dangerous']}")
    print(f"   Caution (Level 1): {stats['caution']}")
    print(f"   Safe (Level 0): {stats['safe']}")
    
    # Print info
    info = get_db_info()
    print(f"\n📁 Database Info:")
    print(f"   Location: {info['database_file']}")
    print(f"   Size: {info['size_mb']:.2f} MB")
    print(f"   Last Updated: {info['last_update']}")
    
    # Test query
    interaction = get_interaction("warfarin", "aspirin")
    if interaction:
        print(f"\n✅ Sample Query Test:")
        print(f"   {interaction['drug_a'].title()} + {interaction['drug_b'].title()}")
        print(f"   Severity: {interaction['severity']} | Risk: {interaction['risk_score']}%")
        print(f"   Reason: {interaction['reason']}")
