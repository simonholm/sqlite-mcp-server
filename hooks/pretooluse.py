# Claude Desktop MCP Hook: PreToolUse
# File: hooks/pretooluse.py

from datetime import datetime
import sqlite3
import os
import json

def run(event):
    """
    Claude Desktop MCP Pre-tool execution hook
    Provides context about recent database operations before tool execution
    """
    db_path = os.getenv("MCP_SQLITE_PATH", "./databases")
    
    if not os.path.exists(db_path):
        return {"status": "error", "reason": f"Database directory not found: {db_path}"}

    try:
        # Find the most recently modified database
        db_files = [f for f in os.listdir(db_path) if f.endswith('.db')]
        if not db_files:
            return {"status": "info", "message": "No databases found"}
        
        # Get the most recent database
        latest_db = max(db_files, key=lambda f: os.path.getmtime(os.path.join(db_path, f)))
        db_full_path = os.path.join(db_path, latest_db)
        
        conn = sqlite3.connect(db_full_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get database info
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get database size
        cursor.execute("PRAGMA page_count")
        page_count = cursor.fetchone()[0]
        cursor.execute("PRAGMA page_size") 
        page_size = cursor.fetchone()[0]
        db_size = page_count * page_size
        
        # Check for recent modifications (if there's an audit table)
        recent_activity = None
        try:
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='audit_log'")
            if cursor.fetchone()[0] > 0:
                cursor.execute("""
                    SELECT operation, database, timestamp 
                    FROM audit_log 
                    ORDER BY timestamp DESC 
                    LIMIT 5
                """)
                recent_activity = [dict(row) for row in cursor.fetchall()]
        except:
            pass  # audit_log table might not exist
        
        conn.close()
        
        context = {
            "status": "success",
            "database_info": {
                "name": latest_db,
                "tables": tables,
                "table_count": len(tables),
                "size_bytes": db_size,
                "size_mb": round(db_size / 1024 / 1024, 2)
            },
            "recent_activity": recent_activity,
            "timestamp": datetime.now().isoformat()
        }
        
        return context
        
    except Exception as e:
        return {"status": "error", "reason": str(e)}

def post_tool_use(event, result):
    """
    Post-tool execution hook to log the operation
    """
    try:
        audit_log_path = os.getenv("MCP_AUDIT_LOG", "./audit.jsonl")
        
        audit_entry = {
            "timestamp": datetime.now().isoformat() + "Z",
            "hook": "post_tool_use",
            "tool_name": event.get("tool_name", "unknown"),
            "success": result.get("status") == "success",
            "execution_context": "claude_desktop_hook"
        }
        
        # Append to audit log
        with open(audit_log_path, 'a') as f:
            f.write(json.dumps(audit_entry) + '\n')
            
    except Exception as e:
        # Don't fail the main operation if logging fails
        print(f"Hook logging failed: {e}")
    
    return result
