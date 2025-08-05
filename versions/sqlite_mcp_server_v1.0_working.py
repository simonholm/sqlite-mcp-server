#!/usr/bin/env python3
"""
SQLite MCP Server - Schema-compliant version
WORKING VERSION - Created 2025-07-26
Status: Production-ready, schema-validated, all tools functional
"""

import asyncio
import json
import sqlite3
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
import logging

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MCPServer:
    def __init__(self, db_directory: str = None):
        self.db_directory = Path(db_directory) if db_directory else Path.cwd()
        self.db_directory.mkdir(exist_ok=True)
        logger.info(f"SQLite MCP Server initialized with directory: {self.db_directory}")
        
    def get_db_path(self, db_name: str) -> Path:
        """Get full path for database file"""
        if not db_name.endswith('.db'):
            db_name += '.db'
        return self.db_directory / db_name
    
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
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601, 
                        "message": f"Method not found: {method}"
                    }
                }
        except Exception as e:
            logger.error(f"Error handling request: {e}")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32603, 
                    "message": f"Internal error: {str(e)}"
                }
            }
    
    async def initialize(self, params: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        """Initialize the MCP server"""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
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
                        "db_name": {
                            "type": "string", 
                            "description": "Name of the database file (without .db extension)"
                        },
                        "overwrite": {
                            "type": "boolean", 
                            "description": "Whether to overwrite if exists",
                            "default": False
                        }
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
                        "db_name": {
                            "type": "string", 
                            "description": "Database name"
                        },
                        "sql": {
                            "type": "string", 
                            "description": "SQL statement to execute"
                        }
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
                        "db_name": {
                            "type": "string", 
                            "description": "Database name"
                        },
                        "sql": {
                            "type": "string", 
                            "description": "SELECT query to execute"
                        },
                        "limit": {
                            "type": "integer", 
                            "description": "Maximum number of results to return",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000
                        }
                    },
                    "required": ["db_name", "sql"]
                }
            }
        ]
        
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": tools
            }
        }
    
    async def call_tool(self, params: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        """Execute a tool call"""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        try:
            if tool_name == "create_database":
                result = await self.create_database(
                    arguments.get("db_name"),
                    arguments.get("overwrite", False)
                )
            elif tool_name == "execute_sql":
                result = await self.execute_sql(
                    arguments.get("db_name"),
                    arguments.get("sql")
                )
            elif tool_name == "query_sql":
                result = await self.query_sql(
                    arguments.get("db_name"),
                    arguments.get("sql"),
                    arguments.get("limit", 100)
                )
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32602, 
                        "message": f"Unknown tool: {tool_name}"
                    }
                }
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": str(result)
                        }
                    ]
                }
            }
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32603, 
                    "message": f"Tool execution failed: {str(e)}"
                }
            }
    
    async def create_database(self, db_name: str, overwrite: bool = False) -> str:
        """Create a new SQLite database"""
        if not db_name:
            raise ValueError("Database name is required")
            
        db_path = self.get_db_path(db_name)
        
        if db_path.exists() and not overwrite:
            return f"Database {db_name} already exists. Use overwrite=true to replace."
        
        try:
            conn = sqlite3.connect(str(db_path))
            conn.close()
            return f"Database {db_name} created successfully at {db_path}"
        except Exception as e:
            raise Exception(f"Failed to create database: {e}")
    
    async def execute_sql(self, db_name: str, sql: str) -> str:
        """Execute SQL statement"""
        if not db_name:
            raise ValueError("Database name is required")
        if not sql:
            raise ValueError("SQL statement is required")
            
        db_path = self.get_db_path(db_name)
        if not db_path.exists():
            raise Exception(f"Database {db_name} not found")
        
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            cursor.execute(sql)
            conn.commit()
            
            affected_rows = cursor.rowcount
            conn.close()
            
            return f"SQL executed successfully. {affected_rows} rows affected."
        except Exception as e:
            raise Exception(f"SQL execution failed: {e}")
    
    async def query_sql(self, db_name: str, sql: str, limit: int = 100) -> str:
        """Execute SELECT query"""
        if not db_name:
            raise ValueError("Database name is required")
        if not sql:
            raise ValueError("SQL query is required")
            
        db_path = self.get_db_path(db_name)
        if not db_path.exists():
            raise Exception(f"Database {db_name} not found")
        
        # Ensure limit is within bounds
        limit = max(1, min(limit, 1000))
        
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            cursor.execute(sql)
            
            # Get column names
            columns = [description[0] for description in cursor.description] if cursor.description else []
            
            # Fetch results with limit
            rows = cursor.fetchmany(limit)
            conn.close()
            
            if not rows:
                return "No results found."
            
            # Format results as table
            result = f"Query returned {len(rows)} rows:\n\n"
            if columns:
                result += " | ".join(columns) + "\n"
                result += "-" * (len(" | ".join(columns))) + "\n"
                
                for row in rows:
                    result += " | ".join(str(value) if value is not None else "NULL" for value in row) + "\n"
            else:
                result += str(rows)
            
            if len(rows) == limit:
                result += f"\n(Limited to {limit} rows)"
            
            return result
        except Exception as e:
            raise Exception(f"Query execution failed: {e}")


async def main():
    """Main server loop"""
    try:
        # Get database directory from command line argument
        db_directory = sys.argv[1] if len(sys.argv) > 1 else "."
        logger.info(f"Starting SQLite MCP Server with db_directory: {db_directory}")
        
        server = MCPServer(db_directory)
        
        # Read from stdin line by line
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    logger.info("No more input, shutting down")
                    break
                
                line = line.strip()
                if not line:
                    continue
                
                # Parse JSON request
                try:
                    request = json.loads(line)
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON: {e}")
                    continue
                
                # Handle request
                response = await server.handle_request(request)
                
                # Send response
                response_json = json.dumps(response)
                print(response_json)
                sys.stdout.flush()
                
            except KeyboardInterrupt:
                logger.info("Received interrupt signal")
                break
            except Exception as e:
                logger.error(f"Server error: {e}")
                break
    
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        logger.info("SQLite MCP Server shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
