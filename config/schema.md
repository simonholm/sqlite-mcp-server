# Schema Documentation for SQLite MCP Server

This document describes the data schemas and formats used by the SQLite MCP Server for audit logging, session state management, and data export.

## Audit Log Schema

The audit log uses JSONL (JSON Lines) format where each line is a valid JSON object representing a single operation.

### Required Fields

```json
{
  "timestamp": "2025-07-24T22:57:51Z",
  "operation": "query_sql",
  "database": "inventory",
  "status": "success"
}
```

### Complete Schema

```json
{
  "timestamp": "ISO 8601 timestamp with timezone",
  "operation": "One of: create_database, execute_sql, query_sql, list_tables, describe_table, import_csv, export_csv, backup_database",
  "database": "Database name (string)",
  "table": "Table name (string, optional)",
  "query": "SQL query executed (string, optional)",
  "query_hash": "Hash of the query for privacy (string, optional)",
  "parameters": "SQL parameters array (optional)",
  "rows_affected": "Number of rows modified (integer, optional)",
  "rows_returned": "Number of rows returned (integer, optional)",
  "rows_imported": "Number of rows imported (integer, optional)",
  "execution_time_ms": "Query execution time in milliseconds (number)",
  "status": "success, error, or warning",
  "error_message": "Error description if status is error (string, optional)",
  "user_context": "Context identifier (string, optional)",
  "file_path": "File path for import/export operations (string, optional)",
  "agent_type": "Type of agent making the request (string, optional)"
}
```

### Operation-Specific Fields

#### create_database
- `database`: Database name being created
- `overwrite`: Whether existing database was overwritten (boolean)

#### execute_sql / query_sql
- `query`: SQL statement executed
- `parameters`: Parameters passed to the query
- `rows_affected`: Number of rows modified (execute_sql)
- `rows_returned`: Number of rows returned (query_sql)

#### import_csv
- `table`: Target table name
- `file_path`: Path to CSV file
- `rows_imported`: Number of rows successfully imported
- `has_header`: Whether CSV had header row (boolean)

#### export_csv
- `query`: SQL query used for export
- `file_path`: Output file path
- `rows_exported`: Number of rows exported

## Session State Schema

Session state is stored as a single JSON object describing the current state of all databases.

```json
{
  "version": "1.0.0",
  "timestamp": "2025-07-24T22:57:51Z",
  "database_directory": "/path/to/databases",
  "databases": {
    "inventory": {
      "path": "/path/to/inventory.db",
      "size_bytes": 1048576,
      "modified_at": "2025-07-24T20:00:00Z",
      "tables": ["products", "suppliers", "sales"],
      "table_count": 3,
      "total_records": 1247,
      "last_backup": "2025-07-24T18:00:00Z",
      "integrity_check": "ok",
      "audit_entries": 150,
      "recent_operations": [
        {
          "operation": "query_sql",
          "timestamp": "2025-07-24T22:55:00Z",
          "status": "success"
        }
      ],
      "validation_errors": []
    }
  },
  "total_databases": 1,
  "total_tables": 3,
  "total_records": 1247,
  "validation_errors": []
}
```

### Database Object Fields

- `path`: Full path to database file
- `size_bytes`: File size in bytes
- `modified_at`: Last modification timestamp
- `tables`: Array of table names
- `table_count`: Number of tables
- `total_records`: Total number of records across all tables
- `last_backup`: Timestamp of most recent backup (optional)
- `integrity_check`: Result of PRAGMA integrity_check ("ok", "corrupted", "unknown")
- `audit_entries`: Number of audit log entries (if audit table exists)
- `recent_operations`: Array of recent operations (optional)
- `validation_errors`: Array of validation error messages

## Export Data Schema

### JSON Export Format

```json
{
  "export_metadata": {
    "exported_at": "2025-07-24T22:57:51Z",
    "export_type": "database_summary",
    "database": "inventory",
    "format_version": "1.0.0"
  },
  "database_info": {
    "name": "inventory",
    "path": "/path/to/inventory.db",
    "size_bytes": 1048576,
    "tables": ["products", "suppliers", "sales"]
  },
  "data": {
    "products": [
      {"id": 1, "name": "Laptop", "price": 999.99},
      {"id": 2, "name": "Mouse", "price": 29.99}
    ]
  },
  "query_metadata": {
    "query": "SELECT * FROM products LIMIT 100",
    "execution_time_ms": 15.3,
    "row_count": 2
  }
}
```

### CSV Export Schema

CSV exports include:
- Header row with column names (unless disabled)
- Data rows with proper escaping
- UTF-8 encoding
- Standard CSV format (RFC 4180 compliant)

## Configuration Schema

### Server Configuration

```json
{
  "server": {
    "name": "sqlite-mcp-server",
    "version": "1.0.0",
    "protocol_version": "2024-11-05"
  },
  "database": {
    "directory": "./databases",
    "max_connections": 10,
    "timeout_seconds": 30,
    "pragma_settings": {
      "journal_mode": "WAL",
      "synchronous": "NORMAL"
    }
  },
  "security": {
    "validate_names": true,
    "validate_paths": true,
    "max_query_results": 1000
  },
  "logging": {
    "level": "INFO",
    "audit_log": "./audit.jsonl"
  }
}
```

## MCP Protocol Schema

### Tool Call Request

```json
{
  "jsonrpc": "2.0",
  "id": "request_id",
  "method": "tools/call",
  "params": {
    "name": "query_sql",
    "arguments": {
      "db_name": "inventory",
      "sql": "SELECT * FROM products",
      "parameters": [],
      "limit": 100
    }
  }
}
```

### Tool Call Response

```json
{
  "jsonrpc": "2.0",
  "id": "request_id",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Query returned 2 rows:\n\nid | name | price\n-----------------\n1 | Laptop | 999.99\n2 | Mouse | 29.99"
      }
    ]
  }
}
```

## Validation Rules

### Name Validation
- Database and table names must match: `^[a-zA-Z][a-zA-Z0-9_-]*$`
- Maximum length: 64 characters
- Cannot start with a number or special character

### Path Validation
- All file paths must be within the configured base directory
- No directory traversal attempts (`../`) allowed
- Paths are resolved and validated before use

### SQL Validation
- All queries use parameterized statements
- No string concatenation for user input
- Query timeouts enforced
- Result set size limits enforced

This schema documentation ensures consistent data formats across all components of the SQLite MCP Server.
