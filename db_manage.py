#!/usr/bin/env python3
"""
MedSafe Database Management CLI
Provides command-line tools for database operations
"""

import sys
import argparse
from faers_db import (
    get_interaction, get_statistics, get_db_info, 
    get_all_interactions, get_dangerous_interactions,
    add_interaction, init_faers_db, load_faers_from_json
)
from app import get_db_connection


def cmd_faers_info():
    """Display FAERS database information"""
    print("\n📊 FAERS Database Information")
    print("-" * 80)
    
    info = get_db_info()
    stats = get_statistics()
    
    print(f"Database File: {info['database_file']}")
    print(f"Database Size: {info['size_mb']:.2f} MB")
    print(f"Last Updated: {info['last_update']}")
    print(f"\nStatistics:")
    print(f"  ✅ Safe (Level 0): {stats['safe']}")
    print(f"  ⚠️  Caution (Level 1): {stats['caution']}")
    print(f"  🔴 Dangerous (Level 2): {stats['dangerous']}")
    print(f"  📊 Total: {stats['total']}")


def cmd_faers_list(level=None):
    """List FAERS interactions"""
    if level == 2:
        interactions = get_dangerous_interactions()
        label = "DANGEROUS"
    else:
        interactions = get_all_interactions()
        label = "ALL"
    
    print(f"\n📋 {label} FAERS INTERACTIONS ({len(interactions)})")
    print("-" * 80)
    
    for i, interaction in enumerate(interactions, 1):
        severity_label = ["Safe ✅", "Caution ⚠️", "Dangerous 🔴"][interaction['severity']]
        print(f"\n{i}. {interaction['drug_a'].upper()} + {interaction['drug_b'].upper()}")
        print(f"   Severity: {severity_label} | Risk: {interaction['risk_score']}%")
        print(f"   Reason: {interaction['reason']}")
        print(f"   Mechanism: {interaction['mechanism']}")
        if interaction['precaution']:
            print(f"   Precaution: {interaction['precaution']}")
        if interaction['alternative']:
            print(f"   Alternative: {interaction['alternative']}")


def cmd_faers_search(drug1, drug2):
    """Search for specific drug interaction"""
    result = get_interaction(drug1, drug2)
    
    print(f"\n🔍 Drug Interaction Search")
    print("-" * 80)
    print(f"Query: {drug1.upper()} + {drug2.upper()}")
    
    if result:
        severity_label = ["Safe ✅", "Caution ⚠️", "Dangerous 🔴"][result['severity']]
        print(f"\n✅ Found in FAERS Database!")
        print(f"\nSeverity: {severity_label}")
        print(f"Risk Score: {result['risk_score']}%")
        print(f"Mechanism: {result['mechanism']}")
        print(f"Reason: {result['reason']}")
        print(f"Precaution: {result['precaution']}")
        if result['alternative']:
            print(f"Alternative: {result['alternative']}")
    else:
        print(f"\n❌ No interaction found in FAERS database")


def cmd_faers_add(drug1, drug2, severity, risk_score, reason, mechanism, precaution, alternative=""):
    """Add new interaction to FAERS database"""
    print(f"\n➕ Adding New Interaction")
    print("-" * 80)
    
    success = add_interaction(
        drug1, drug2, int(severity), int(risk_score),
        reason, mechanism, precaution, alternative
    )
    
    if success:
        print(f"✅ Successfully added {drug1.upper()} + {drug2.upper()}")
        result = get_interaction(drug1, drug2)
        if result:
            print(f"   Severity: {['Safe', 'Caution', 'Dangerous'][result['severity']]}")
            print(f"   Risk Score: {result['risk_score']}%")
    else:
        print(f"❌ Failed to add interaction")


def cmd_faers_init():
    """Initialize FAERS database"""
    print("\n🔄 Initializing FAERS Database")
    print("-" * 80)
    
    print("Creating schema...")
    init_faers_db()
    print("✅ Schema created")
    
    print("Loading FAERS data from JSON...")
    if load_faers_from_json():
        print("✅ Data loaded successfully")
    else:
        print("⚠️  Warning: Could not load data")
    
    cmd_faers_info()


def cmd_app_stats():
    """Display application database statistics"""
    print("\n📊 Application Database Statistics")
    print("-" * 80)
    
    try:
        conn = get_db_connection()
        
        users = conn.execute("SELECT COUNT(*) as count FROM users").fetchone()
        history = conn.execute("SELECT COUNT(*) as count FROM history").fetchone()
        logs = conn.execute("SELECT COUNT(*) as count FROM audit_logs").fetchone()
        
        print(f"Users: {users['count']}")
        print(f"Analysis History: {history['count']}")
        print(f"Audit Logs: {logs['count']}")
        
        # Top actions
        print(f"\nTop Audit Actions:")
        actions = conn.execute("""
            SELECT action, COUNT(*) as count FROM audit_logs 
            GROUP BY action ORDER BY count DESC LIMIT 5
        """).fetchall()
        
        for row in actions:
            print(f"  {row['action']}: {row['count']}")
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_app_users():
    """List all users"""
    print("\n👤 Registered Users")
    print("-" * 80)
    
    try:
        conn = get_db_connection()
        
        users = conn.execute("""
            SELECT id, email, first_name, last_name, role, verified FROM users
            ORDER BY created_at DESC
        """).fetchall()
        
        if users:
            for user in users:
                verified = "✅" if user['verified'] else "⏳"
                print(f"ID: {user['id']:3} | {user['first_name']:15} {user['last_name']:15} | "
                      f"{user['role']:8} | {verified} | {user['email']}")
        else:
            print("No users found")
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")


def cmd_app_history():
    """View analysis history"""
    print("\n💊 Analysis History")
    print("-" * 80)
    
    try:
        conn = get_db_connection()
        
        history = conn.execute("""
            SELECT id, user_id, drugs, severity_level, risk_score, analysis_date 
            FROM history ORDER BY analysis_date DESC LIMIT 20
        """).fetchall()
        
        if history:
            for h in history:
                severity = ["✅", "⚠️", "🔴"][h['severity_level']]
                print(f"ID: {h['id']:3} | User: {h['user_id']:3} | {severity} | "
                      f"Risk: {h['risk_score']:3}% | {h['analysis_date']}")
                print(f"     Drugs: {h['drugs']}")
        else:
            print("No history found")
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main CLI handler"""
    parser = argparse.ArgumentParser(description="MedSafe Database Management CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # FAERS commands
    faers_parser = subparsers.add_parser("faers", help="FAERS database commands")
    faers_sub = faers_parser.add_subparsers(dest="faers_cmd", help="FAERS subcommands")
    
    faers_sub.add_parser("info", help="Show FAERS database info")
    faers_sub.add_parser("list", help="List all FAERS interactions")
    
    dangerous_parser = faers_sub.add_parser("dangerous", help="List dangerous interactions")
    
    search_parser = faers_sub.add_parser("search", help="Search drug interaction")
    search_parser.add_argument("drug1", help="First drug")
    search_parser.add_argument("drug2", help="Second drug")
    
    add_parser = faers_sub.add_parser("add", help="Add new interaction")
    add_parser.add_argument("drug1", help="First drug")
    add_parser.add_argument("drug2", help="Second drug")
    add_parser.add_argument("severity", help="Severity level (0-2)")
    add_parser.add_argument("risk_score", help="Risk score (0-100)")
    add_parser.add_argument("reason", help="Reason/description")
    add_parser.add_argument("mechanism", help="Biological mechanism")
    add_parser.add_argument("precaution", help="Precaution/action")
    add_parser.add_argument("--alternative", help="Alternative drugs", default="")
    
    faers_sub.add_parser("init", help="Initialize FAERS database")
    
    # App commands
    app_parser = subparsers.add_parser("app", help="Application database commands")
    app_sub = app_parser.add_subparsers(dest="app_cmd", help="App subcommands")
    
    app_sub.add_parser("stats", help="Show application statistics")
    app_sub.add_parser("users", help="List all users")
    app_sub.add_parser("history", help="View analysis history")
    
    args = parser.parse_args()
    
    # Route commands
    if args.command == "faers":
        if args.faers_cmd == "info":
            cmd_faers_info()
        elif args.faers_cmd == "list":
            cmd_faers_list()
        elif args.faers_cmd == "dangerous":
            cmd_faers_list(level=2)
        elif args.faers_cmd == "search":
            cmd_faers_search(args.drug1, args.drug2)
        elif args.faers_cmd == "add":
            cmd_faers_add(args.drug1, args.drug2, args.severity, args.risk_score,
                         args.reason, args.mechanism, args.precaution, args.alternative)
        elif args.faers_cmd == "init":
            cmd_faers_init()
        else:
            faers_parser.print_help()
    
    elif args.command == "app":
        if args.app_cmd == "stats":
            cmd_app_stats()
        elif args.app_cmd == "users":
            cmd_app_users()
        elif args.app_cmd == "history":
            cmd_app_history()
        else:
            app_parser.print_help()
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
