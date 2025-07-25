#!/usr/bin/env python3
"""
Command Line Interface for SQLite MCP Server
Provides easy access to database operations via CLI
"""

import argparse
import sys
import json
import asyncio
from pathlib import Path
import sqlite3
import csv
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from sqlite_mcp_server import MCPServer
except ImportError:
    print("Error: Could not import SQLite MCP Server. Ensure sqlite_mcp_server.py is in the parent directory.")
    sys.exit(1)

class SQLiteMCPCLI:
    """Command line interface for SQLite MCP operations"""
    
    def __init__(self, db_directory: str):
        self.server = MCPServer(db_directory)
        self.db_directory = Path(db_directory)
    
    async def create_database(self, name: str, overwrite: bool = False) -> str:
        """Create a new database"""
        response = await self.server.call_tool({
            "name": "create_database",
            "arguments": {"db_name": name, "overwrite": overwrite}
        }, "cli_request")
        
        if "error" in response:
            raise Exception(response["error"]["message"])
        
        return response["result"]["content"][0]["text"]
    
    async def execute_sql(self, db_name: str, sql: str, parameters: list = None) -> str:
        """Execute SQL statement"""
        response = await self.server.call_tool({
            "name": "execute_sql",
            "arguments": {
                "db_name": db_name,
                "sql": sql,
                "parameters": parameters or []
            }
        }, "cli_request")
        
        if "error" in response:
            raise Exception(response["error"]["message"])
        
        return response["result"]["content"][0]["text"]
    
    async def query_sql(self, db_name: str, sql: str, parameters: list = None, limit: int = 100) -> str:
        """Execute SQL query"""
        response = await self.server.call_tool({
            "name": "query_sql",
            "arguments": {
                "db_name": db_name,
                "sql": sql,
                "parameters": parameters or [],
                "limit": limit
            }
        }, "cli_request")
        
        if "error" in response:
            raise Exception(response["error"]["message"])
        
        return response["result"]["content"][0]["text"]
    
    async def import_csv(self, db_name: str, table_name: str, csv_path: str, 
                        has_header: bool = True, overwrite: bool = False) -> str:
        """Import CSV file"""
        response = await self.server.call_tool({
            "name": "import_csv",
            "arguments": {
                "db_name": db_name,
                "table_name": table_name,
                "csv_path": csv_path,
                "has_header": has_header,
                "overwrite_table": overwrite
            }
        }, "cli_request")
        
        if "error" in response:
            raise Exception(response["error"]["message"])
        
        return response["result"]["content"][0]["text"]
    
    def list_databases(self) -> list:
        """List available databases"""
        return [f.stem for f in self.db_directory.glob("*.db")]

async def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="SQLite MCP Server CLI")
    parser.add_argument("--db-dir", default="./databases", help="Database directory")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Create database
    create_parser = subparsers.add_parser("create", help="Create a new database")
    create_parser.add_argument("name", help="Database name")
    create_parser.add_argument("--overwrite", action="store_true", help="Overwrite if exists")
    
    # Execute SQL
    exec_parser = subparsers.add_parser("exec", help="Execute SQL statement")
    exec_parser.add_argument("database", help="Database name")
    exec_parser.add_argument("sql", help="SQL statement")
    exec_parser.add_argument("--params", nargs="*", help="SQL parameters")
    
    # Query SQL
    query_parser = subparsers.add_parser("query", help="Execute SQL query")
    query_parser.add_argument("database", help="Database name")
    query_parser.add_argument("sql", help="SQL query")
    query_parser.add_argument("--params", nargs="*", help="SQL parameters")
    query_parser.add_argument("--limit", type=int, default=100, help="Result limit")
    
    # Import CSV
    import_parser = subparsers.add_parser("import", help="Import CSV file")
    import_parser.add_argument("database", help="Database name")
    import_parser.add_argument("table", help="Table name")
    import_parser.add_argument("file", help="CSV file path")
    import_parser.add_argument("--no-header", action="store_true", help="CSV has no header")
    import_parser.add_argument("--overwrite", action="store_true", help="Overwrite table")
    
    # List databases
    list_parser = subparsers.add_parser("list", help="List available databases")
    
    # Backup database
    backup_parser = subparsers.add_parser("backup", help="Create database backup")
    backup_parser.add_argument("database", help="Database name")
    backup_parser.add_argument("--name", help="Backup name (optional)")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = SQLiteMCPCLI(args.db_dir)
    
    try:
        if args.command == "create":
            result = await cli.create_database(args.name, args.overwrite)
            print(f"✅ {result}")
        
        elif args.command == "exec":
            result = await cli.execute_sql(args.database, args.sql, args.params)
            print(f"✅ {result}")
        
        elif args.command == "query":
            result = await cli.query_sql(args.database, args.sql, args.params, args.limit)
            print(result)
        
        elif args.command == "import":
            result = await cli.import_csv(
                args.database, 
                args.table, 
                args.file, 
                not args.no_header, 
                args.overwrite
            )
            print(f"✅ {result}")
        
        elif args.command == "list":
            databases = cli.list_databases()
            if databases:
                print("📁 Available databases:")
                for db in databases:
                    print(f"   • {db}")
            else:
                print("📁 No databases found")
        
        elif args.command == "backup":
            result = await cli.backup_database(args.database, args.name)
            print(f"✅ {result}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    
    finally:
        # Clean up connections
        for conn in cli.server.connections.values():
            conn.close()

if __name__ == "__main__":
    asyncio.run(main())
