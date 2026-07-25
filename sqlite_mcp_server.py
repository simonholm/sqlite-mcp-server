#!/usr/bin/env python3
"""
SQLite MCP Server - Designed to work alongside Anthropic's filesystem MCP
Provides database operations that complement file system operations
"""

import asyncio
import json
import sqlite3
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import logging
from sqlite_identifier import validate_sql_identifier

# MCP Protocol Implementation
class MCPServer:
    def __init__(self, db_directory: str = None):
        self.db_directory = Path(db_directory) if db_directory else Path.cwd()
        self.db_directory.mkdir(exist_ok=True)
        self.connections = {}
        
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP requests"""
        method = request.get("method")
        params = request.get("params", {})
        request_id = request.get("id")
        
        try:
            if method == "initialize":
                return await self.initialize(params, request_id)
            elif method == "tools/list":
                return await self.list_tools(request_id)
            elif method == "tools/call":
                return await self.call_tool(params, request_id)
            elif method == "resources/list":
                return await self.list_resources(request_id)
            elif method == "resources/read":
                return await self.read_resource(params, request_id)
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"}
                }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32603, "message": f"Internal error: {str(e)}"}
            }
    
    async def initialize(self, params: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        """Initialize the MCP server"""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {},
                    "resources": {}
                },
                "serverInfo": {
                    "name": "sqlite-mcp-server",
                    "version": "1.0.0"
                }
            }
        }
    
    async def list_tools(self, request_id: str) -> Dict[str, Any]:
        """List available SQLite tools"""
        tools = [
            {
                "name": "create_database",
                "description": "Create a new SQLite database file",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Name of the database file (without .db extension)"},
                        "overwrite": {"type": "boolean", "description": "Whether to overwrite if exists", "default": False}
                    },
                    "required": ["db_name"]
                }
            },
            {
                "name": "execute_sql",
                "description": "Execute SQL statement (CREATE, INSERT, UPDATE, DELETE)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"},
                        "sql": {"type": "string", "description": "SQL statement to execute"},
                        "parameters": {"type": "array", "description": "Parameters for prepared statement", "default": []}
                    },
                    "required": ["db_name", "sql"]
                }
            },
            {
                "name": "query_sql",
                "description": "Execute SELECT query and return results",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"},
                        "sql": {"type": "string", "description": "SELECT query to execute"},
                        "parameters": {"type": "array", "description": "Parameters for prepared statement", "default": []},
                        "limit": {"type": "integer", "description": "Limit number of results", "default": 100}
                    },
                    "required": ["db_name", "sql"]
                }
            },
            {
                "name": "list_tables",
                "description": "List all tables in a database",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"}
                    },
                    "required": ["db_name"]
                }
            },
            {
                "name": "describe_table",
                "description": "Get table schema information",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"},
                        "table_name": {"type": "string", "description": "Table name to describe"}
                    },
                    "required": ["db_name", "table_name"]
                }
            },
            {
                "name": "import_csv",
                "description": "Import CSV file into a table (works with filesystem MCP)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"},
                        "table_name": {"type": "string", "description": "Table name to create/insert into"},
                        "csv_path": {"type": "string", "description": "Path to CSV file (relative to filesystem MCP scope)"},
                        "has_header": {"type": "boolean", "description": "Whether CSV has header row", "default": True},
                        "overwrite_table": {"type": "boolean", "description": "Whether to drop existing table", "default": False}
                    },
                    "required": ["db_name", "table_name", "csv_path"]
                }
            },
            {
                "name": "export_csv",
                "description": "Export table/query results to CSV (works with filesystem MCP)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"},
                        "sql": {"type": "string", "description": "SQL query to export"},
                        "csv_path": {"type": "string", "description": "Output CSV file path"},
                        "include_header": {"type": "boolean", "description": "Include column headers", "default": True}
                    },
                    "required": ["db_name", "sql", "csv_path"]
                }
            },
            {
                "name": "backup_database",
                "description": "Create a backup of the database",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name to backup"},
                        "backup_name": {"type": "string", "description": "Backup file name (optional)"}
                    },
                    "required": ["db_name"]
                }
            }
        ]
        
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {"tools": tools}
        }
    
    async def call_tool(self, params: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        """Execute a tool call"""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        try:
            if tool_name == "create_database":
                result = await self.create_database(**arguments)
            elif tool_name == "execute_sql":
                result = await self.execute_sql(**arguments)
            elif tool_name == "query_sql":
                result = await self.query_sql(**arguments)
            elif tool_name == "list_tables":
                result = await self.list_tables_impl(**arguments)
            elif tool_name == "describe_table":
                result = await self.describe_table(**arguments)
            elif tool_name == "import_csv":
                result = await self.import_csv(**arguments)
            elif tool_name == "export_csv":
                result = await self.export_csv(**arguments)
            elif tool_name == "backup_database":
                result = await self.backup_database(**arguments)
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {"content": [{"type": "text", "text": result}]}
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32603, "message": f"Tool execution failed: {str(e)}"}
            }
    
    async def list_resources(self, request_id: str) -> Dict[str, Any]:
        """List available database resources"""
        resources = []
        
        # Find all .db files in the directory
        for db_file in self.db_directory.glob("*.db"):
            resources.append({
                "uri": f"sqlite://{db_file.stem}",
                "name": f"Database: {db_file.stem}",
                "description": f"SQLite database at {db_file}",
                "mimeType": "application/x-sqlite3"
            })
        
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {"resources": resources}
        }
    
    async def read_resource(self, params: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        """Read database resource (schema info)"""
        uri = params.get("uri", "")
        
        if uri.startswith("sqlite://"):
            db_name = uri.replace("sqlite://", "")
            try:
                tables = await self.list_tables_impl(db_name)
                schema_info = f"Database: {db_name}\n\n{tables}"
                
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "contents": [{
                            "uri": uri,
                            "mimeType": "text/plain",
                            "text": schema_info
                        }]
                    }
                }
            except Exception as e:
                raise ValueError(f"Could not read database {db_name}: {str(e)}")
        
        raise ValueError(f"Unknown resource URI: {uri}")
    
    def get_db_path(self, db_name: str) -> Path:
        """Get full path for database file"""
        base_name = db_name[:-3] if db_name.endswith('.db') else db_name
        validate_sql_identifier(base_name, "database name")
        if not db_name.endswith('.db'):
            db_name += '.db'
        return self.db_directory / db_name
    
    def get_connection(self, db_name: str) -> sqlite3.Connection:
        """Get or create database connection"""
        db_path = self.get_db_path(db_name)
        
        if db_name not in self.connections:
            conn = sqlite3.connect(str(db_path))
            conn.row_factory = sqlite3.Row  # Enable column access by name
            # Enable WAL mode for better concurrent access
            conn.execute("PRAGMA journal_mode=WAL")
            self.connections[db_name] = conn
        
        return self.connections[db_name]
    
    async def create_database(self, db_name: str, overwrite: bool = False) -> str:
        """Create a new SQLite database"""
        db_path = self.get_db_path(db_name)
        
        if db_path.exists() and not overwrite:
            return f"Database {db_name} already exists. Use overwrite=True to replace it."
        
        if db_path.exists() and overwrite:
            db_path.unlink()
            if db_name in self.connections:
                self.connections[db_name].close()
                del self.connections[db_name]
        
        # Create new database
        conn = self.get_connection(db_name)
        conn.execute("SELECT 1")  # Test connection
        
        return f"Database {db_name} created successfully at {db_path}"
    
    async def execute_sql(self, db_name: str, sql: str, parameters: List = None) -> str:
        """Execute SQL statement (non-SELECT)"""
        if parameters is None:
            parameters = []
        
        conn = self.get_connection(db_name)
        cursor = conn.execute(sql, parameters)
        conn.commit()
        
        if cursor.rowcount >= 0:
            return f"SQL executed successfully. {cursor.rowcount} rows affected."
        else:
            return "SQL executed successfully."
    
    async def query_sql(self, db_name: str, sql: str, parameters: List = None, limit: int = 100) -> str:
        """Execute SELECT query and return results"""
        if parameters is None:
            parameters = []
        
        conn = self.get_connection(db_name)
        
        # Add LIMIT if not present and limit is specified
        if limit and "LIMIT" not in sql.upper():
            sql += f" LIMIT {limit}"
        
        cursor = conn.execute(sql, parameters)
        rows = cursor.fetchall()
        
        if not rows:
            return "Query executed successfully. No results returned."
        
        # Format results as a table
        columns = [description[0] for description in cursor.description]
        result = f"Query returned {len(rows)} rows:\n\n"
        
        # Header
        result += " | ".join(columns) + "\n"
        result += "-" * (len(" | ".join(columns))) + "\n"
        
        # Data rows
        for row in rows:
            result += " | ".join(str(value) if value is not None else "NULL" for value in row) + "\n"
        
        return result
    
    async def list_tables_impl(self, db_name: str) -> str:
        """List all tables in database"""
        conn = self.get_connection(db_name)
        cursor = conn.execute("""
            SELECT name, sql FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        tables = cursor.fetchall()
        
        if not tables:
            return f"Database {db_name} contains no tables."
        
        result = f"Tables in database {db_name}:\n\n"
        for table in tables:
            result += f"• {table['name']}\n"
        
        return result
    
    async def describe_table(self, db_name: str, table_name: str) -> str:
        """Get table schema information"""
        conn = self.get_connection(db_name)
        table_name = validate_sql_identifier(table_name, "table name")
        
        # Get table info
        cursor = conn.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        if not columns:
            return f"Table {table_name} not found in database {db_name}."
        
        result = f"Schema for table {table_name}:\n\n"
        result += "Column | Type | Not Null | Default | Primary Key\n"
        result += "-" * 50 + "\n"
        
        for col in columns:
            pk = "YES" if col['pk'] else "NO"
            not_null = "YES" if col['notnull'] else "NO"
            default = str(col['dflt_value']) if col['dflt_value'] is not None else ""
            result += f"{col['name']} | {col['type']} | {not_null} | {default} | {pk}\n"
        
        # Get row count
        cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        result += f"\nRow count: {count}"
        
        return result
    
    async def import_csv(self, db_name: str, table_name: str, csv_path: str, 
                        has_header: bool = True, overwrite_table: bool = False) -> str:
        """Import CSV file into table"""
        import csv
        
        # Convert relative path to absolute if needed
        if not os.path.isabs(csv_path):
            # Assume it's relative to the parent directory (where filesystem MCP operates)
            csv_path = os.path.join(str(self.db_directory.parent), csv_path)
        
        csv_file = Path(csv_path)
        if not csv_file.exists():
            return f"CSV file not found: {csv_path}"
        
        conn = self.get_connection(db_name)
        
        # Read CSV to determine structure
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            first_row = next(reader)
            
            if has_header:
                columns = first_row
                sample_row = next(reader, None)
            else:
                columns = [f"col_{i}" for i in range(len(first_row))]
                sample_row = first_row
        
        if sample_row is None:
            return "CSV file is empty or contains only header."
        
        table_name = validate_sql_identifier(table_name, "table name")
        columns = [validate_sql_identifier(col, "column name") for col in columns]
        
        # Create table if it doesn't exist or overwrite
        if overwrite_table:
            conn.execute(f"DROP TABLE IF EXISTS {table_name}")
        
        # Create table with TEXT columns (SQLite will handle type affinity)
        column_defs = ", ".join(f'"{col}" TEXT' for col in columns)
        create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({column_defs})"
        conn.execute(create_sql)
        
        # Import data
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            if has_header:
                next(reader)  # Skip header
            
            placeholders = ", ".join("?" for _ in columns)
            insert_sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
            
            rows_imported = 0
            for row in reader:
                # Pad row if necessary
                while len(row) < len(columns):
                    row.append("")
                # Truncate if too long
                row = row[:len(columns)]
                
                conn.execute(insert_sql, row)
                rows_imported += 1
        
        conn.commit()
        return f"Successfully imported {rows_imported} rows from {csv_path} into table {table_name}"
    
    async def export_csv(self, db_name: str, sql: str, csv_path: str, 
                        include_header: bool = True) -> str:
        """Export query results to CSV"""
        import csv
        
        conn = self.get_connection(db_name)
        cursor = conn.execute(sql)
        rows = cursor.fetchall()
        
        # Convert relative path to absolute if needed
        if not os.path.isabs(csv_path):
            # Assume it's relative to the parent directory (where filesystem MCP operates)
            csv_path = os.path.join(str(self.db_directory.parent), csv_path)
        
        # Create output directory if needed
        output_file = Path(csv_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            if include_header:
                columns = [description[0] for description in cursor.description]
                writer.writerow(columns)
            
            for row in rows:
                writer.writerow(row)
        
        return f"Exported {len(rows)} rows to {csv_path}"
    
    async def backup_database(self, db_name: str, backup_name: str = None) -> str:
        """Create database backup"""
        import shutil
        from datetime import datetime
        
        source_path = self.get_db_path(db_name)
        if not source_path.exists():
            return f"Database {db_name} not found."
        
        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{db_name}_backup_{timestamp}"
        
        backup_path = self.get_db_path(backup_name)
        shutil.copy2(source_path, backup_path)
        
        return f"Database backed up to {backup_path}"


async def main():
    """Main server loop"""
    # Get database directory from command line argument
    db_directory = sys.argv[1] if len(sys.argv) > 1 else "."
    
    server = MCPServer(db_directory)
    
    while True:
        try:
            # Read request from stdin
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            response = await server.handle_request(request)
            
            # Send response to stdout
            print(json.dumps(response))
            sys.stdout.flush()
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            logging.error(f"Server error: {e}")
            break
    
    # Close all connections
    for conn in server.connections.values():
        conn.close()


if __name__ == "__main__":
    asyncio.run(main())
