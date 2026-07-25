#!/usr/bin/env python3
"""
Memory Export Tool for SQLite MCP Server
Exports database state and recent activity for external analysis
"""

import argparse
import sqlite3
import json
import csv
from datetime import datetime, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlite_identifier import validate_sql_identifier

class MemoryExporter:
    """Export database state and activity for external agents"""
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {db_path}")
    
    def get_database_summary(self) -> dict:
        """Get comprehensive database summary"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # Get basic info
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [row[0] for row in cursor.fetchall()]
            
            # Get size info
            cursor.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            
            # Get table details
            table_info = {}
            for table in tables:
                table = validate_sql_identifier(table, "table name")
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                row_count = cursor.fetchone()[0]
                
                cursor.execute(f"PRAGMA table_info({table})")
                columns = [dict(row) for row in cursor.fetchall()]
                
                table_info[table] = {
                    "row_count": row_count,
                    "columns": columns
                }
            
            summary = {
                "database_path": str(self.db_path),
                "exported_at": datetime.now().isoformat(),
                "tables": tables,
                "table_count": len(tables),
                "total_size_bytes": page_count * page_size,
                "table_details": table_info
            }
            
            return summary
            
        finally:
            conn.close()
    
    def export_recent_data(self, table_name: str, days: int = 30, limit: int = 1000) -> list:
        """Export recent data from a specific table"""
        table_name = validate_sql_identifier(table_name, "table name")
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # Try to find a timestamp column
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [row[1] for row in cursor.fetchall()]
            
            timestamp_col = None
            for col in ['timestamp', 'created_at', 'updated_at', 'date']:
                if col in columns:
                    timestamp_col = validate_sql_identifier(col, "column name")
                    break
            
            if timestamp_col:
                # Filter by date
                cutoff_date = datetime.now() - timedelta(days=days)
                cursor.execute(f"""
                    SELECT * FROM {table_name} 
                    WHERE {timestamp_col} >= ? 
                    ORDER BY {timestamp_col} DESC 
                    LIMIT ?
                """, (cutoff_date.isoformat(), limit))
            else:
                # Just get recent records by rowid
                cursor.execute(f"""
                    SELECT * FROM {table_name} 
                    ORDER BY rowid DESC 
                    LIMIT ?
                """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
            
        finally:
            conn.close()
    
    def export_to_json(self, output_path: str, days: int = 30) -> str:
        """Export database state to JSON format"""
        summary = self.get_database_summary()
        
        # Add recent data for each table
        conn = sqlite3.connect(str(self.db_path))
        for table_name in summary["tables"]:
            try:
                recent_data = self.export_recent_data(table_name, days, 100)
                summary["table_details"][table_name]["recent_data"] = recent_data
            except Exception as e:
                summary["table_details"][table_name]["export_error"] = str(e)
        
        # Write JSON export
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        return f"Database exported to {output_file} ({output_file.stat().st_size} bytes)"
    
    def export_to_markdown(self, output_path: str, days: int = 30) -> str:
        """Export database state to Markdown format"""
        summary = self.get_database_summary()
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            f.write(f"# Database Export Report\n\n")
            f.write(f"**Database:** {summary['database_path']}\n")
            f.write(f"**Exported:** {summary['exported_at']}\n")
            f.write(f"**Size:** {summary['total_size_bytes']:,} bytes\n\n")
            
            f.write(f"## Tables ({summary['table_count']})\n\n")
            
            for table_name in summary["tables"]:
                table_info = summary["table_details"][table_name]
                f.write(f"### {table_name}\n\n")
                f.write(f"- **Rows:** {table_info['row_count']:,}\n")
                f.write(f"- **Columns:** {len(table_info['columns'])}\n\n")
                
                f.write("| Column | Type | Not Null | Default |\n")
                f.write("|--------|------|----------|----------|\n")
                for col in table_info["columns"]:
                    f.write(f"| {col['name']} | {col['type']} | {'Yes' if col['notnull'] else 'No'} | {col['dflt_value'] or ''} |\n")
                f.write("\n")
                
                # Add recent data sample if available
                try:
                    recent_data = self.export_recent_data(table_name, days, 5)
                    if recent_data:
                        f.write(f"**Recent Data Sample ({len(recent_data)} rows):**\n\n")
                        if recent_data:
                            headers = list(recent_data[0].keys())
                            f.write("| " + " | ".join(headers) + " |\n")
                            f.write("|" + "|".join(["-" * len(h) for h in headers]) + "|\n")
                            for row in recent_data[:3]:  # Show first 3 rows
                                values = [str(row.get(h, '')) for h in headers]
                                f.write("| " + " | ".join(values) + " |\n")
                        f.write("\n")
                except Exception as e:
                    f.write(f"*Error exporting recent data: {e}*\n\n")
        
        return f"Database exported to {output_file} ({output_file.stat().st_size} bytes)"
    
    def export_table_to_csv(self, table_name: str, output_path: str, days: int = None) -> str:
        """Export specific table to CSV"""
        table_name = validate_sql_identifier(table_name, "table name")
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            if days:
                data = self.export_recent_data(table_name, days)
            else:
                cursor.execute(f"SELECT * FROM {table_name}")
                data = [dict(row) for row in cursor.fetchall()]
            
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            if data:
                with open(output_file, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
            
            return f"Table {table_name} exported to {output_file} ({len(data)} rows)"
            
        finally:
            conn.close()

def main():
    parser = argparse.ArgumentParser(description="Export SQLite MCP database state for external analysis")
    parser.add_argument("--database", "-d", required=True, help="Path to SQLite database")
    parser.add_argument("--format", "-f", choices=["json", "md", "csv"], default="json", help="Export format")
    parser.add_argument("--output", "-o", help="Output file path (auto-generated if not provided)")
    parser.add_argument("--days", type=int, default=30, help="Number of days of recent data to include")
    parser.add_argument("--table", "-t", help="Specific table to export (for CSV format)")
    parser.add_argument("--all", action="store_true", help="Export all data (ignore --days limit)")
    
    args = parser.parse_args()
    
    if args.all:
        args.days = None
    
    try:
        exporter = MemoryExporter(args.database)
        
        # Generate output filename if not provided
        if not args.output:
            db_name = Path(args.database).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            args.output = f"export_{db_name}_{timestamp}.{args.format}"
        
        if args.format == "json":
            result = exporter.export_to_json(args.output, args.days or 30)
        elif args.format == "md":
            result = exporter.export_to_markdown(args.output, args.days or 30)
        elif args.format == "csv":
            if not args.table:
                print("Error: --table required for CSV format")
                sys.exit(1)
            result = exporter.export_table_to_csv(args.table, args.output, args.days)
        
        print(f"✅ {result}")
        
    except Exception as e:
        print(f"❌ Export failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
