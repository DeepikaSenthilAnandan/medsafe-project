import sqlite3
from faers_db import get_faers_connection, get_statistics, get_db_info, get_all_interactions

def print_app_history():
    # Connect to main application database
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("\n" + "="*80)
    print("🏥 MEDSAFE DATABASE MANAGEMENT")
    print("="*80)

    # Users History
    print("\n--- 👤 REGISTERED USERS ---")
    try:
        cursor.execute("SELECT id, email, first_name, last_name, role, verified, created_at FROM users")
        users = cursor.fetchall()
        if users:
            print(f"Total Users: {len(users)}")
            for row in users:
                verified = "✅" if row['verified'] else "⏳"
                print(f"  ID: {row['id']} | {row['first_name']} {row['last_name']} | Role: {row['role']} | {verified} | Email: {row['email']}")
        else:
            print("No users registered yet")
    except sqlite3.OperationalError as e:
        print(f"Error: Users table not found - {e}")

    # Drug Analysis History
    print("\n--- 💊 DRUG INTERACTION ANALYSIS HISTORY ---")
    try:
        cursor.execute("""
            SELECT id, user_id, drugs, severity_level, risk_score, analysis_date FROM history 
            ORDER BY analysis_date DESC
        """)
        history = cursor.fetchall()
        if history:
            print(f"Total Analyses: {len(history)}")
            for row in history:
                severity = ["Safe ✅", "Caution ⚠️", "Dangerous 🔴"][row['severity_level']]
                print(f"  Analysis: {row['id']} | User: {row['user_id']} | {row['drugs']} | {severity} | Risk: {row['risk_score']}% | {row['analysis_date']}")
        else:
            print("No analyses recorded yet")
    except sqlite3.OperationalError as e:
        print(f"Error: History table not found - {e}")

    # Audit Logs Summary
    print("\n--- 📋 AUDIT LOGS SUMMARY ---")
    try:
        cursor.execute("""
            SELECT action, COUNT(*) as count FROM audit_logs 
            GROUP BY action ORDER BY count DESC
        """)
        logs = cursor.fetchall()
        if logs:
            for row in logs:
                print(f"  {row['action']}: {row['count']} events")
        else:
            print("No audit logs recorded yet")
    except sqlite3.OperationalError as e:
        print(f"Error: Audit logs not found - {e}")

    conn.close()

    # FAERS Database Statistics
    print("\n--- 🗄️  FAERS DATABASE STATISTICS ---")
    try:
        stats = get_statistics()
        info = get_db_info()
        
        print(f"Database Location: {info['database_file']}")
        print(f"Database Size: {info['size_mb']:.2f} MB")
        print(f"Last Updated: {info['last_update']}")
        print(f"\nInteraction Records:")
        print(f"  ✅ Safe (Level 0): {stats['safe']}")
        print(f"  ⚠️  Caution (Level 1): {stats['caution']}")
        print(f"  🔴 Dangerous (Level 2): {stats['dangerous']}")
        print(f"  📊 Total: {stats['total']}")
    except Exception as e:
        print(f"Error reading FAERS database: {e}")

    # Sample FAERS Interactions
    print("\n--- 📌 TOP FAERS INTERACTIONS ---")
    try:
        interactions = get_all_interactions()
        if interactions:
            print(f"Showing top 5 interactions (out of {len(interactions)}):")
            for i, interaction in enumerate(interactions[:5], 1):
                severity_label = ["Safe", "Caution", "Dangerous"][interaction['severity']]
                print(f"  {i}. {interaction['drug_a'].title()} + {interaction['drug_b'].title()}")
                print(f"     Severity: {severity_label} | Risk: {interaction['risk_score']}%")
                print(f"     Reason: {interaction['reason']}")
        else:
            print("No interactions in FAERS database")
    except Exception as e:
        print(f"Error reading FAERS interactions: {e}")

    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    print_app_history()