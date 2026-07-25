#!/usr/bin/env python3
"""
SQLite MCP Server - Production Ready Implementation
Enhanced with robust error handling, logging, and validation
"""

import asyncio
import json
import sqlite3
import os
import sys
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
import hashlib
from sqlite_identifier import validate_sql_identifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('sqlite_mcp')

class SQLiteConfig:
    """SQLite configuration and optimization settings"""
    
    @staticmethod
    def configure_connection(conn: sqlite3.Connection) -> None:
        """Apply production SQLite settings"""
        pragmas = [
            "PRAGMA journal_mode=WAL",           # Write-Ahead Logging
            "PRAGMA synchronous=NORMAL",         # Balance safety/performance
            "PRAGMA cache_size=10000",           # Memory cache (10MB)
            "PRAGMA foreign_keys=ON",            # Enforce referential integrity
            "PRAGMA temp_store=MEMORY",          # Use memory for temp storage
            "PRAGMA mmap_size=268435456",        # Memory-mapped I/O (256MB)
        ]
        
        for pragma in pragmas:
            try:
                conn.execute(pragma)
                logger.debug(f"Applied: {pragma}")
            except sqlite3.Error as e:
                logger.warning(f"Failed to apply {pragma}: {e}")

class InputValidator:
    """Input validation and sanitization"""
    
    @classmethod
    def validate_name(cls, name: str, max_length: int = 64) -> bool:
        """Validate database/table names"""
        if not name or len(name) > max_length:
            return False
        try:
            validate_sql_identifier(name)
        except ValueError:
            return False
        return True
    
    @classmethod
    def validate_path(cls, path: str, base_dir: Path) -> bool:
        """Validate file paths to prevent directory traversal"""
        try:
            resolved_path = Path(path).resolve()
            base_resolved = base_dir.resolve()
            return resolved_path.is_relative_to(base_resolved)
        except (OSError, ValueError):
            return False

class MCPServer:
    """Enhanced MCP Server with production features"""
    
    def __init__(self, db_directory: str = None):
        self.db_directory = Path(db_directory) if db_directory else Path.cwd()
        self.db_directory.mkdir(exist_ok=True)
        self.connections = {}
        
        logger.info(f"SQLite MCP Server initialized: {self.db_directory}")
        
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP requests with comprehensive error handling"""
        method = request.get("method")
        params = request.get("params", {})
        request_id = request.get("id")
        
        try:
            if method == "initialize":
                result = await self.initialize(params, request_id)
            elif method == "tools/list":
                result = await self.list_tools(request_id)
            elif method == "tools/call":
                result = await self.call_tool(params, request_id)
            elif method == "resources/list":
                result = await self.list_resources(request_id)
            elif method == "resources/read":
                result = await self.read_resource(params, request_id)
            else:
                result = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"}
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Request {method} failed: {e}")
            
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
                "description": "Import CSV file into a table",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "db_name": {"type": "string", "description": "Database name"},
                        "table_name": {"type": "string", "description": "Table name to create/insert into"},
                        "csv_path": {"type": "string", "description": "Path to CSV file"},
                        "has_header": {"type": "boolean", "description": "Whether CSV has header row", "default": True},
                        "overwrite_table": {"type": "boolean", "description": "Whether to drop existing table", "default": False}
                    },
                    "required": ["db_name", "table_name", "csv_path"]
                }
            },
            {
                "name": "export_csv",
                "description": "Export table/query results to CSV",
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
        """Get full path for database file with validation"""
        if not InputValidator.validate_name(db_name.replace('.db', '')):
            raise ValueError(f"Invalid database name: {db_name}")
        
        if not db_name.endswith('.db'):
            db_name += '.db'
        return self.db_directory / db_name
    
    def get_connection(self, db_name: str) -> sqlite3.Connection:
        """Get or create database connection with production settings"""
        db_path = self.get_db_path(db_name)
        
        if db_name not in self.connections:
            try:
                conn = sqlite3.connect(str(db_path), timeout=30.0)
                conn.row_factory = sqlite3.Row
                SQLiteConfig.configure_connection(conn)
                self.connections[db_name] = conn
                logger.debug(f"Created connection to {db_name}")
            except sqlite3.Error as e:
                logger.error(f"Failed to connect to {db_name}: {e}")
                raise
        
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
        
        return f"SQL executed successfully. {cursor.rowcount} rows affected."
    
    async def query_sql(self, db_name: str, sql: str, parameters: List = None, limit: int = 100) -> str:
        """Execute SELECT query and return results"""
        if parameters is None:
            parameters = []
        
        conn = self.get_connection(db_name)
        
        if limit and "LIMIT" not in sql.upper():
            sql += f" LIMIT {limit}"
        
        cursor = conn.execute(sql, parameters)
        rows = cursor.fetchall()
        
        if not rows:
            return "Query executed successfully. No results returned."
        
        columns = [description[0] for description in cursor.description]
        result = f"Query returned {len(rows)} rows:\n\n"
        
        result += " | ".join(columns) + "\n"
        result += "-" * (len(" | ".join(columns))) + "\n"
        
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
        
        cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        result += f"\nRow count: {count}"
        
        return result
    
    async def import_csv(self, db_name: str, table_name: str, csv_path: str, 
                        has_header: bool = True, overwrite_table: bool = False) -> str:
        """Import CSV file into table"""
        import csv
        
        if not os.path.isabs(csv_path):
            csv_path = os.path.join(str(self.db_directory.parent), csv_path)
        
        csv_file = Path(csv_path)
        if not csv_file.exists():
            return f"CSV file not found: {csv_path}"
        
        conn = self.get_connection(db_name)
        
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
        
        if overwrite_table:
            conn.execute(f"DROP TABLE IF EXISTS {table_name}")
        
        column_defs = ", ".join(f'"{col}" TEXT' for col in columns)
        create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({column_defs})"
        conn.execute(create_sql)
        
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            if has_header:
                next(reader)
            
            placeholders = ", ".join("?" for _ in columns)
            insert_sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
            
            rows_imported = 0
            for row in reader:
                while len(row) < len(columns):
                    row.append("")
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
        
        if not os.path.isabs(csv_path):
            csv_path = os.path.join(str(self.db_directory.parent), csv_path)
        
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
    db_directory = sys.argv[1] if len(sys.argv) > 1 else "."
    
    server = MCPServer(db_directory)
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            response = await server.handle_request(request)
            
            print(json.dumps(response))
            sys.stdout.flush()
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Server error: {e}")
            break
    
    for conn in server.connections.values():
        conn.close()


if __name__ == "__main__":
    asyncio.run(main())
