#!/usr/bin/env python3
"""
Session State Validator for SQLite MCP Server
Validates and manages session state data
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlite_identifier import validate_sql_identifier

def validate_session_state(db_directory: str) -> dict:
    """
    Validate current session state of SQLite MCP server
    
    Returns:
        dict: Session state information
    """
    db_dir = Path(db_directory)
    if not db_dir.exists():
        return {"error": f"Database directory not found: {db_directory}"}
    
    session_state = {
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat() + "Z",
        "database_directory": str(db_dir.absolute()),
        "databases": {},
        "total_databases": 0,
        "total_tables": 0,
        "total_records": 0,
        "validation_errors": []
    }
    
    # Find all database files
    db_files = list(db_dir.glob("*.db"))
    session_state["total_databases"] = len(db_files)
    
    for db_file in db_files:
        db_name = db_file.stem
        db_info = {
            "path": str(db_file),
            "size_bytes": db_file.stat().st_size,
            "modified_at": datetime.fromtimestamp(db_file.stat().st_mtime).isoformat(),
            "tables": [],
            "table_count": 0,
            "total_records": 0,
            "integrity_check": "unknown",
            "validation_errors": []
        }
        
        try:
            # Connect and analyze database
            conn = sqlite3.connect(str(db_file))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Check integrity
            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()[0]
            db_info["integrity_check"] = "ok" if integrity_result == "ok" else "corrupted"
            
            # Get tables
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            tables = [row[0] for row in cursor.fetchall()]
            db_info["tables"] = tables
            db_info["table_count"] = len(tables)
            
            # Count total records
            total_records = 0
            for table in tables:
                try:
                    table = validate_sql_identifier(table, "table name")
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    total_records += count
                except Exception as e:
                    db_info["validation_errors"].append(f"Error counting {table}: {str(e)}")
            
            db_info["total_records"] = total_records
            session_state["total_records"] += total_records
            session_state["total_tables"] += len(tables)
            
            # Check for audit log table
            if "audit_log" in tables:
                try:
                    cursor.execute("SELECT COUNT(*) FROM audit_log")
                    audit_count = cursor.fetchone()[0]
                    db_info["audit_entries"] = audit_count
                    
                    # Get recent audit entries
                    cursor.execute("""
                        SELECT operation, timestamp, status 
                        FROM audit_log 
                        ORDER BY timestamp DESC 
                        LIMIT 5
                    """)
                    db_info["recent_operations"] = [dict(row) for row in cursor.fetchall()]
                except Exception as e:
                    db_info["validation_errors"].append(f"Error reading audit log: {str(e)}")
            
            conn.close()
            
        except Exception as e:
            db_info["validation_errors"].append(f"Database connection error: {str(e)}")
            session_state["validation_errors"].append(f"{db_name}: {str(e)}")
        
        session_state["databases"][db_name] = db_info
    
    return session_state

def generate_session_report(session_state: dict) -> str:
    """Generate a human-readable session report"""
    report = []
    report.append("# SQLite MCP Server Session Report")
    report.append(f"**Generated:** {session_state['timestamp']}")
    report.append(f"**Directory:** {session_state['database_directory']}")
    report.append("")
    
    # Summary
    report.append("## Summary")
    report.append(f"- **Databases:** {session_state['total_databases']}")
    report.append(f"- **Tables:** {session_state['total_tables']}")
    report.append(f"- **Total Records:** {session_state['total_records']:,}")
    report.append("")
    
    # Validation status
    if session_state["validation_errors"]:
        report.append("## ⚠️ Validation Issues")
        for error in session_state["validation_errors"]:
            report.append(f"- {error}")
        report.append("")
    else:
        report.append("## ✅ Validation Status")
        report.append("All databases passed validation checks.")
        report.append("")
    
    # Database details
    report.append("## Database Details")
    for db_name, db_info in session_state["databases"].items():
        report.append(f"### {db_name}")
        report.append(f"- **Size:** {db_info['size_bytes']:,} bytes")
        report.append(f"- **Modified:** {db_info['modified_at']}")
        report.append(f"- **Tables:** {db_info['table_count']} ({', '.join(db_info['tables'])})")
        report.append(f"- **Records:** {db_info['total_records']:,}")
        report.append(f"- **Integrity:** {db_info['integrity_check']}")
        
        if "audit_entries" in db_info:
            report.append(f"- **Audit Entries:** {db_info['audit_entries']:,}")
        
        if db_info["validation_errors"]:
            report.append("- **Issues:**")
            for error in db_info["validation_errors"]:
                report.append(f"  - {error}")
        
        report.append("")
    
    return "\n".join(report)

def main():
    """CLI entry point for session validation"""
    parser = argparse.ArgumentParser(description="Validate SQLite MCP Server session state")
    parser.add_argument("--db-dir", default="./databases", help="Database directory")
    parser.add_argument("--output", "-o", help="Output file for session state JSON")
    parser.add_argument("--report", "-r", help="Output file for human-readable report")
    parser.add_argument("--format", choices=["json", "report", "both"], default="both", help="Output format")
    
    args = parser.parse_args()
    
    print("🔍 Validating SQLite MCP Server session state...")
    session_state = validate_session_state(args.db_dir)
    
    if "error" in session_state:
        print(f"❌ {session_state['error']}")
        return 1
    
    # Output results
    if args.format in ["json", "both"]:
        json_output = args.output or f"session_state_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(json_output, 'w') as f:
            json.dump(session_state, f, indent=2)
        print(f"✅ Session state saved to: {json_output}")
    
    if args.format in ["report", "both"]:
        report = generate_session_report(session_state)
        report_output = args.report or f"session_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(report_output, 'w') as f:
            f.write(report)
        print(f"✅ Session report saved to: {report_output}")
    
    # Print summary
    print(f"\n📊 Session Summary:")
    print(f"   Databases: {session_state['total_databases']}")
    print(f"   Tables: {session_state['total_tables']}")
    print(f"   Records: {session_state['total_records']:,}")
    
    if session_state["validation_errors"]:
        print(f"   Issues: {len(session_state['validation_errors'])}")
        return 1
    else:
        print(f"   Status: ✅ All healthy")
        return 0

if __name__ == "__main__":
    exit(main())
