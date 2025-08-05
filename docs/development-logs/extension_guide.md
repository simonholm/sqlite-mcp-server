# SQLite MCP Server - Experimental Extensions

## Current Working Version
- **File**: `sqlite_mcp_server_schema_fixed.py`
- **Status**: ✅ Production ready
- **Tools**: create_database, execute_sql, query_sql
- **Backup**: `claude_context/mcp_server/versions/sqlite_mcp_server_v1.0_working.py`

## Safe Extension Protocol

### Before Adding New Features:
1. **Copy** working server to experimental version
2. **Test** with `test_sqlite_diagnostics.py`
3. **Validate** schema compliance
4. **Ask Claude** to load experimental version (don't replace working one)

### Potential Extensions to Consider:
- **Advanced SQL Tools**:
  - `list_tables` - Show all tables in database
  - `describe_table` - Get table schema
  - `backup_database` - Create database backups
  
- **CSV Integration**:
  - `import_csv` - Import CSV files to tables
  - `export_csv` - Export query results to CSV
  
- **Query Helpers**:
  - `explain_query` - Show query execution plan
  - `optimize_query` - Suggest query improvements
  
- **Data Analysis**:
  - `table_stats` - Get row counts, column info
  - `find_duplicates` - Identify duplicate records
  - `data_types` - Analyze column data types

### Extension Template:
```python
async def new_tool_name(self, db_name: str, param: str) -> str:
    \"\"\"Tool description\"\"\"
    # Validation
    if not db_name:
        raise ValueError("Database name is required")
    
    db_path = self.get_db_path(db_name)
    if not db_path.exists():
        raise Exception(f"Database {db_name} not found")
    
    try:
        # Implementation
        conn = sqlite3.connect(str(db_path))
        # ... tool logic ...
        conn.close()
        return "Success message"
    except Exception as e:
        raise Exception(f"Tool execution failed: {e}")
```

### Schema Addition Template:
```python
{
    "name": "new_tool_name",
    "description": "Tool description", 
    "inputSchema": {
        "type": "object",
        "properties": {
            "db_name": {
                "type": "string",
                "description": "Database name"
            },
            "param": {
                "type": "string", 
                "description": "Parameter description"
            }
        },
        "required": ["db_name", "param"]
    }
}
```

## Testing Checklist:
- [ ] Schema validation passes
- [ ] Tool responds correctly to test calls
- [ ] Error handling works properly
- [ ] No impact on existing tools
- [ ] Claude Desktop recognizes extension
