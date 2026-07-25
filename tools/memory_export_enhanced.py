#!/usr/bin/env python3
"""
Enhanced Memory Export Tool for SQLite MCP Server
Production-ready version with advanced database introspection
"""

import argparse
import sqlite3
import json
import csv
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
import sys
import logging

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlite_identifier import validate_sql_identifier

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedMemoryExporter:
    """Enhanced memory export with deep database analysis"""
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {db_path}")
        
        logger.info(f"Initialized exporter for: {self.db_path}")
    
    def get_database_metrics(self) -> dict:
        """Get comprehensive database metrics and statistics"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            metrics = {
                "basic_info": {},
                "storage_metrics": {},
                "performance_info": {},
                "schema_analysis": {},
                "data_distribution": {}
            }
            
            # Basic database information
            cursor.execute("PRAGMA user_version")
            user_version = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA journal_mode")
            journal_mode = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA synchronous")
            sync_mode = cursor.fetchone()[0]
            
            metrics["basic_info"] = {
                "user_version": user_version,
                "journal_mode": journal_mode,
                "synchronous": sync_mode,
                "file_size_bytes": self.db_path.stat().st_size,
                "last_modified": datetime.fromtimestamp(self.db_path.stat().st_mtime).isoformat()
            }
            
            # Storage metrics
            cursor.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA freelist_count")
            freelist_count = cursor.fetchone()[0]
            
            metrics["storage_metrics"] = {
                "page_count": page_count,
                "page_size": page_size,
                "total_size": page_count * page_size,
                "free_pages": freelist_count,
                "free_space_bytes": freelist_count * page_size,
                "utilization_percent": round(((page_count - freelist_count) / page_count) * 100, 2) if page_count > 0 else 0
            }
            
            # Schema analysis
            cursor.execute("""
                SELECT type, name, sql FROM sqlite_master 
                WHERE type IN ('table', 'index', 'view', 'trigger')
                AND name NOT LIKE 'sqlite_%'
                ORDER BY type, name
            """)
            schema_objects = cursor.fetchall()
            
            tables = []
            indexes = []
            views = []
            triggers = []
            
            for obj in schema_objects:
                obj_dict = dict(obj)
                if obj["type"] == "table":
                    table_name = validate_sql_identifier(obj["name"], "table name")
                    # Get table statistics
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                        row_count = cursor.fetchone()[0]
                        obj_dict["row_count"] = row_count
                        
                        # Get column information
                        cursor.execute(f"PRAGMA table_info({table_name})")
                        columns = [dict(row) for row in cursor.fetchall()]
                        obj_dict["columns"] = columns
                        obj_dict["column_count"] = len(columns)
                        
                    except Exception as e:
                        obj_dict["error"] = str(e)
                        obj_dict["row_count"] = 0
                    
                    tables.append(obj_dict)
                elif obj["type"] == "index":
                    indexes.append(obj_dict)
                elif obj["type"] == "view":
                    views.append(obj_dict)
                elif obj["type"] == "trigger":
                    triggers.append(obj_dict)
            
            metrics["schema_analysis"] = {
                "tables": tables,
                "indexes": indexes,
                "views": views,
                "triggers": triggers,
                "total_tables": len(tables),
                "total_indexes": len(indexes),
                "total_views": len(views),
                "total_triggers": len(triggers)
            }
            
            # Data distribution analysis
            total_rows = sum(table.get("row_count", 0) for table in tables)
            largest_table = max(tables, key=lambda t: t.get("row_count", 0)) if tables else None
            
            metrics["data_distribution"] = {
                "total_rows": total_rows,
                "largest_table": largest_table["name"] if largest_table else None,
                "largest_table_rows": largest_table.get("row_count", 0) if largest_table else 0,
                "table_size_distribution": {
                    table["name"]: table.get("row_count", 0) 
                    for table in tables
                }
            }
            
            return metrics
            
        finally:
            conn.close()
    
    def export_for_agent_analysis(self, agent_type: str, days: int = 30) -> dict:
        """Export data optimized for specific agent types"""
        base_export = self.get_database_metrics()
        
        if agent_type.lower() == "chatgpt":
            # ChatGPT-optimized export: summarized, text-heavy
            return {
                "agent_type": "chatgpt",
                "summary": {
                    "database": str(self.db_path.name),
                    "total_tables": base_export["schema_analysis"]["total_tables"],
                    "total_rows": base_export["data_distribution"]["total_rows"],
                    "size_mb": round(base_export["basic_info"]["file_size_bytes"] / 1024 / 1024, 2)
                },
                "schema_summary": [
                    {
                        "table": table["name"],
                        "rows": table.get("row_count", 0),
                        "columns": table.get("column_count", 0)
                    }
                    for table in base_export["schema_analysis"]["tables"]
                ],
                "analysis_notes": self._generate_analysis_notes(base_export)
            }
        
        elif agent_type.lower() == "codex":
            # Codex-optimized: structured, task-oriented
            return {
                "agent_type": "codex",
                "task_context": {
                    "database_path": str(self.db_path),
                    "last_modified": base_export["basic_info"]["last_modified"],
                    "journal_mode": base_export["basic_info"]["journal_mode"]
                },
                "available_operations": [
                    f"query_table:{table['name']}" 
                    for table in base_export["schema_analysis"]["tables"]
                ],
                "schema_definitions": {
                    table["name"]: {
                        "columns": [col["name"] for col in table.get("columns", [])],
                        "row_count": table.get("row_count", 0)
                    }
                    for table in base_export["schema_analysis"]["tables"]
                },
                "suggested_tasks": self._generate_codex_tasks(base_export)
            }
        
        else:
            # Generic agent export
            return {
                "agent_type": agent_type,
                "full_metrics": base_export,
                "export_timestamp": datetime.now().isoformat()
            }
    
    def _generate_analysis_notes(self, metrics: dict) -> list:
        """Generate human-readable analysis notes"""
        notes = []
        
        # Database size analysis
        size_mb = metrics["basic_info"]["file_size_bytes"] / 1024 / 1024
        if size_mb < 1:
            notes.append("This is a small database (< 1MB)")
        elif size_mb < 100:
            notes.append(f"This is a medium-sized database ({size_mb:.1f}MB)")
        else:
            notes.append(f"This is a large database ({size_mb:.1f}MB)")
        
        # Table analysis
        tables = metrics["schema_analysis"]["tables"]
        if len(tables) == 0:
            notes.append("Database contains no user tables")
        elif len(tables) == 1:
            notes.append(f"Database contains 1 table: {tables[0]['name']}")
        else:
            notes.append(f"Database contains {len(tables)} tables")
        
        # Data distribution
        total_rows = metrics["data_distribution"]["total_rows"]
        if total_rows == 0:
            notes.append("Database appears to be empty")
        elif total_rows < 1000:
            notes.append(f"Database contains {total_rows} total records")
        else:
            notes.append(f"Database contains {total_rows:,} total records")
        
        # Performance notes
        util = metrics["storage_metrics"]["utilization_percent"]
        if util < 70:
            notes.append(f"Database has low utilization ({util}%) - consider VACUUM")
        
        return notes
    
    def _generate_codex_tasks(self, metrics: dict) -> list:
        """Generate suggested tasks for Codex agent"""
        tasks = []
        
        tables = metrics["schema_analysis"]["tables"]
        
        for table in tables:
            table_name = table["name"]
            row_count = table.get("row_count", 0)
            
            if row_count == 0:
                tasks.append(f"populate_table:{table_name}")
            elif row_count < 100:
                tasks.append(f"analyze_small_table:{table_name}")
            else:
                tasks.append(f"sample_large_table:{table_name}")
        
        # Schema-based tasks
        if len(tables) > 1:
            tasks.append("analyze_relationships")
        
        if metrics["schema_analysis"]["total_indexes"] == 0:
            tasks.append("suggest_indexes")
        
        return tasks
    
    def export_to_json(self, output_path: str, agent_type: str = None, days: int = 30) -> str:
        """Export database state to JSON format"""
        if agent_type:
            data = self.export_for_agent_analysis(agent_type, days)
        else:
            data = {
                "export_metadata": {
                    "exported_at": datetime.now().isoformat(),
                    "database_path": str(self.db_path),
                    "exporter_version": "2.0.0"
                },
                "metrics": self.get_database_metrics()
            }
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        return f"Enhanced export completed: {output_file} ({output_file.stat().st_size} bytes)"

def main():
    parser = argparse.ArgumentParser(description="Enhanced SQLite MCP database export tool")
    parser.add_argument("--database", "-d", required=True, help="Path to SQLite database")
    parser.add_argument("--format", "-f", choices=["json", "agent"], default="json", help="Export format")
    parser.add_argument("--agent-type", choices=["chatgpt", "codex", "claude", "generic"], help="Optimize for specific agent")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--days", type=int, default=30, help="Days of recent data to analyze")
    parser.add_argument("--metrics-only", action="store_true", help="Export only metrics, no data")
    
    args = parser.parse_args()
    
    try:
        exporter = AdvancedMemoryExporter(args.database)
        
        if not args.output:
            db_name = Path(args.database).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if args.agent_type:
                args.output = f"export_{db_name}_{args.agent_type}_{timestamp}.json"
            else:
                args.output = f"export_{db_name}_{timestamp}.json"
        
        if args.format == "agent" or args.agent_type:
            agent_type = args.agent_type or "generic"
            result = exporter.export_to_json(args.output, agent_type, args.days)
        else:
            result = exporter.export_to_json(args.output, days=args.days)
        
        print(f"✅ {result}")
        
        # Print summary
        if args.agent_type:
            print(f"🤖 Optimized for: {args.agent_type}")
        
    except Exception as e:
        print(f"❌ Export failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
