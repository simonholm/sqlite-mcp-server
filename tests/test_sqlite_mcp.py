#!/usr/bin/env python3
"""
Unit tests for SQLite MCP Server
"""

import unittest
import tempfile
import shutil
import json
import asyncio
from pathlib import Path
import sys
import os

# Add the parent directory to the path to import the server
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlite_mcp_server import MCPServer
from sqlite_identifier import validate_sql_identifier

class TestSQLiteMCPServer(unittest.TestCase):
    
    def setUp(self):
        """Set up test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.server = MCPServer(self.test_dir)
        
    def tearDown(self):
        """Clean up test environment"""
        # Close all connections
        for conn in self.server.connections.values():
            conn.close()
        # Remove test directory
        shutil.rmtree(self.test_dir)
    
    async def _call_tool(self, tool_name: str, arguments: dict):
        """Helper to call tools asynchronously"""
        params = {"name": tool_name, "arguments": arguments}
        response = await self.server.call_tool(params, "test_request")
        return response
    
    def test_database_creation(self):
        """Test database creation"""
        async def run_test():
            response = await self._call_tool("create_database", {"db_name": "test_db"})
            self.assertIn("Database test_db created successfully", 
                         response["result"]["content"][0]["text"])
            
            # Check file exists
            db_path = Path(self.test_dir) / "test_db.db"
            self.assertTrue(db_path.exists())
        
        asyncio.run(run_test())
    
    def test_sql_execution(self):
        """Test SQL statement execution"""
        async def run_test():
            # Create database first
            await self._call_tool("create_database", {"db_name": "test_db"})
            
            # Create table
            create_sql = """
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE
                )
            """
            response = await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": create_sql
            })
            self.assertIn("SQL executed successfully", 
                         response["result"]["content"][0]["text"])
            
            # Insert data
            insert_sql = "INSERT INTO users (name, email) VALUES (?, ?)"
            response = await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": insert_sql,
                "parameters": ["John Doe", "john@example.com"]
            })
            self.assertIn("1 rows affected", 
                         response["result"]["content"][0]["text"])
        
        asyncio.run(run_test())
    
    def test_csv_import_export(self):
        """Test CSV import and export functionality"""
        async def run_test():
            # Create test CSV file
            csv_path = Path(self.test_dir) / "test_data.csv"
            with open(csv_path, 'w') as f:
                f.write("name,price,category\n")
                f.write("Laptop,999.99,Electronics\n")
                f.write("Mouse,29.99,Electronics\n")
                f.write("Chair,199.00,Furniture\n")
            
            # Setup database
            await self._call_tool("create_database", {"db_name": "test_db"})
            
            # Import CSV
            response = await self._call_tool("import_csv", {
                "db_name": "test_db",
                "table_name": "products",
                "csv_path": str(csv_path),
                "has_header": True
            })
            self.assertIn("Successfully imported 3 rows", 
                         response["result"]["content"][0]["text"])
        
        asyncio.run(run_test())

    def test_identifier_validation(self):
        """Test valid and invalid SQLite identifier validation"""
        self.assertEqual(validate_sql_identifier("users"), "users")
        self.assertEqual(validate_sql_identifier("_users_2"), "_users_2")
        
        for identifier in ["1users", "users-name", "users; DROP TABLE users;--", "$(id)", ""]:
            with self.assertRaises(ValueError):
                validate_sql_identifier(identifier)
    
    def test_invalid_database_identifier_rejected(self):
        """Test invalid database names are rejected"""
        async def run_test():
            response = await self._call_tool("create_database", {"db_name": "test; whoami"})
            self.assertIn("error", response)
            self.assertIn("Invalid database name", response["error"]["message"])
        
        asyncio.run(run_test())
    
    def test_table_name_injection_rejected(self):
        """Test attempted SQL injection through table names is rejected"""
        async def run_test():
            csv_path = Path(self.test_dir) / "test_data.csv"
            with open(csv_path, 'w') as f:
                f.write("name\n")
                f.write("Laptop\n")
            
            await self._call_tool("create_database", {"db_name": "test_db"})
            await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": "CREATE TABLE users (name TEXT)"
            })
            
            response = await self._call_tool("import_csv", {
                "db_name": "test_db",
                "table_name": "users; DROP TABLE users;--",
                "csv_path": str(csv_path),
                "has_header": True
            })
            self.assertIn("error", response)
            self.assertIn("Invalid table name", response["error"]["message"])
            
            response = await self._call_tool("query_sql", {
                "db_name": "test_db",
                "sql": "SELECT COUNT(*) FROM users"
            })
            self.assertIn("Query returned 1 rows", response["result"]["content"][0]["text"])
        
        asyncio.run(run_test())
    
    def test_pragma_identifier_injection_rejected(self):
        """Test attempted SQL injection through PRAGMA table identifiers is rejected"""
        async def run_test():
            await self._call_tool("create_database", {"db_name": "test_db"})
            await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": "CREATE TABLE users (name TEXT)"
            })
            
            response = await self._call_tool("describe_table", {
                "db_name": "test_db",
                "table_name": "users); DROP TABLE users;--"
            })
            self.assertIn("error", response)
            self.assertIn("Invalid table name", response["error"]["message"])
            
            response = await self._call_tool("describe_table", {
                "db_name": "test_db",
                "table_name": "users"
            })
            self.assertIn("Schema for table users", response["result"]["content"][0]["text"])
        
        asyncio.run(run_test())
    
    def test_parameterized_values_remain_safe(self):
        """Test SQL payloads in bound values are handled as data"""
        async def run_test():
            await self._call_tool("create_database", {"db_name": "test_db"})
            await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": "CREATE TABLE users (name TEXT)"
            })
            
            payload = "' OR 1=1--"
            await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": "INSERT INTO users (name) VALUES (?)",
                "parameters": [payload]
            })
            
            response = await self._call_tool("query_sql", {
                "db_name": "test_db",
                "sql": "SELECT name FROM users WHERE name = ?",
                "parameters": [payload]
            })
            text = response["result"]["content"][0]["text"]
            self.assertIn("Query returned 1 rows", text)
            self.assertIn(payload, text)
        
        asyncio.run(run_test())
    
    def test_command_payloads_are_data_when_bound(self):
        """Test shell metacharacter payloads are stored as ordinary bound values"""
        async def run_test():
            await self._call_tool("create_database", {"db_name": "test_db"})
            await self._call_tool("execute_sql", {
                "db_name": "test_db",
                "sql": "CREATE TABLE payloads (value TEXT)"
            })
            
            for payload in ["; whoami", "$(id)"]:
                await self._call_tool("execute_sql", {
                    "db_name": "test_db",
                    "sql": "INSERT INTO payloads (value) VALUES (?)",
                    "parameters": [payload]
                })
            
            response = await self._call_tool("query_sql", {
                "db_name": "test_db",
                "sql": "SELECT value FROM payloads ORDER BY value",
                "limit": 10
            })
            text = response["result"]["content"][0]["text"]
            self.assertIn("; whoami", text)
            self.assertIn("$(id)", text)
        
        asyncio.run(run_test())

if __name__ == '__main__':
    unittest.main(verbosity=2)
