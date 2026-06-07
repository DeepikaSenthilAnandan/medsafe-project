"""
MedSafe Database Initialization Script
Initializes both main application database and FAERS database
"""

import os
import sys
from app import init_db, get_db_connection
from faers_db import init_faers_db, load_faers_from_json, get_statistics, get_db_info


def print_banner(title):
    """Print formatted banner"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def initialize_databases():
    """Initialize all databases"""
    print_banner("🏥 MEDSAFE DATABASE INITIALIZATION")
    
    # Initialize main application database
    print("\n[1/3] Initializing Application Database (database.db)...")
    try:
        init_db()
        print("      ✅ Application database initialized successfully")
    except Exception as e:
        print(f"      ❌ Error: {e}")
        return False
    
    # Initialize FAERS database
    print("\n[2/3] Initializing FAERS Database (faers.db)...")
    try:
        init_faers_db()
        print("      ✅ FAERS database schema created successfully")
    except Exception as e:
        print(f"      ❌ Error: {e}")
        return False
    
    # Load FAERS data
    print("\n[3/3] Loading FAERS Interactions from JSON...")
    try:
        success = load_faers_from_json()
        if success:
            print("      ✅ FAERS data loaded successfully")
        else:
            print("      ⚠️  Warning: Could not load FAERS data")
    except Exception as e:
        print(f"      ❌ Error: {e}")
        return False
    
    return True


def display_statistics():
    """Display database statistics"""
    print_banner("📊 DATABASE STATISTICS")
    
    # FAERS Statistics
    print("\n📁 FAERS Database (faers.db):")
    try:
        info = get_db_info()
        stats = get_statistics()
        
        print(f"   Location: {info['database_file']}")
        print(f"   Size: {info['size_mb']:.2f} MB")
        print(f"   Last Updated: {info['last_update']}")
        
        print(f"\n   Interaction Breakdown:")
        print(f"      ✅ Safe (Level 0): {stats['safe']} interactions")
        print(f"      ⚠️  Caution (Level 1): {stats['caution']} interactions")
        print(f"      🔴 Dangerous (Level 2): {stats['dangerous']} interactions")
        print(f"      📊 Total: {stats['total']} interactions")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Application Database Statistics
    print("\n📁 Application Database (database.db):")
    try:
        conn = get_db_connection()
        
        # User count
        users = conn.execute("SELECT COUNT(*) as count FROM users").fetchone()
        print(f"   Users: {users['count']} registered")
        
        # Analysis history count
        history = conn.execute("SELECT COUNT(*) as count FROM history").fetchone()
        print(f"   Analysis History: {history['count']} records")
        
        # Audit logs count
        logs = conn.execute("SELECT COUNT(*) as count FROM audit_logs").fetchone()
        print(f"   Audit Logs: {logs['count']} entries")
        
        conn.close()
    except Exception as e:
        print(f"   Error: {e}")


def verify_databases():
    """Verify that both databases are properly initialized"""
    print_banner("✅ VERIFICATION CHECK")
    
    all_ok = True
    
    # Check database.db
    if os.path.exists("database.db"):
        print("\n✅ database.db exists")
    else:
        print("\n❌ database.db not found")
        all_ok = False
    
    # Check faers.db
    if os.path.exists("faers.db"):
        print("✅ faers.db exists")
    else:
        print("❌ faers.db not found")
        all_ok = False
    
    # Check JSON
    if os.path.exists("faers_interactions.json"):
        print("✅ faers_interactions.json exists")
    else:
        print("⚠️  faers_interactions.json not found (may load from database)")
    
    # Check module
    try:
        from faers_db import get_interaction
        interaction = get_interaction("warfarin", "aspirin")
        if interaction:
            print(f"✅ FAERS database queries working")
            print(f"   Sample: {interaction['drug_a'].title()} + {interaction['drug_b'].title()} = Level {interaction['severity']}")
        else:
            print("⚠️  FAERS database empty or interaction not found")
    except Exception as e:
        print(f"❌ Error testing FAERS queries: {e}")
        all_ok = False
    
    return all_ok


def main():
    """Main initialization function"""
    print("\n" + " "*80)
    print("  🏥 MEDSAFE AI - Database Initialization System")
    print("  Version 2.0 - With FAERS Database Support")
    print(" "*80)
    
    # Initialize databases
    if not initialize_databases():
        print("\n❌ Initialization failed!")
        return False
    
    # Display statistics
    display_statistics()
    
    # Verify setup
    if not verify_databases():
        print("\n⚠️  Some checks failed - please review above")
    else:
        print("\n✅ All checks passed!")
    
    print_banner("✨ INITIALIZATION COMPLETE")
    print("""
Ready to start MedSafe! Run:
    
    python app.py        # Start Flask development server
    python check_history.py   # View database statistics
    python faers_db.py   # Manage FAERS database
    
Features:
    ✅ Dual database system (Application + FAERS)
    ✅ Session-based authentication
    ✅ FDA FAERS data integration
    ✅ Drug interaction analysis
    ✅ Complete audit logging
    ✅ Role-based access control
    """)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
