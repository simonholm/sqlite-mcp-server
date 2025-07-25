# AGENTS.md – AI Agent Integration Guide for SQLite MCP Repository

## 🧠 Agent Authorization & Scope

This repository supports multiple AI agents with specific task definitions:

### Supported Agents
- **Claude Desktop**: Direct MCP integration for real-time database operations
- **GitHub Copilot**: Code analysis, SQL generation, schema suggestions
- **Cursor/VSCode**: Database queries, schema inspection via MCP extension
- **Codex Agent**: File ingestion, audit validation, memory export, deployment
- **ChatGPT**: Analysis of exported JSON/CSV data (via file upload)
- **Custom Agents**: Programmatic access via Python SDK or CLI wrappers

## 📁 Directory Conventions

| Path | Purpose | Agent Access |
|------|---------|--------------|
| `/data/example_documents/` | Input data for ingestion or testing | Codex, Custom |
| `/config/` | Configuration files and environment variants | All |
| `/workflows/` | JSONL examples and canonical event flows | All |
| `/tools/` | Python helpers for parsing, exporting, validating | Codex, Custom |
| `/tests/` | Unit tests and validation scripts | All |
| `/examples/` | Sample workflows and data generators | All |
| `/hooks/` | Claude Desktop MCP hooks | Claude Desktop |

## 🧪 Task Definitions for Codex Agent

### 🔍 `validate_audit_log`

**Trigger:** `python tools/schema_validator.py --audit-log <path>`  
**Input:** Path to `audit.jsonl`  
**Expected Output:** Validation report with success/failure + field coverage  
**Agent Rule:** Ensure every entry has `timestamp`, `operation`, `database`, `status`

**Example:**
```bash
python tools/schema_validator.py --audit-log data/audit.jsonl
```

---

### 📦 `export_memory`

**Trigger:** `python tools/memory_export.py --database <db> --format <json|md|csv>`  
**Input:** SQLite database path and export format  
**Output:** Memory summary, optionally compressed or filtered  
**Agent Rule:** Only export records from the last 30 days unless `--all` flag used

**Example:**
```bash
python tools/memory_export.py --database inventory.db --format json --days 30
```

---

### 🔁 `ingest_document`

**Trigger:** `python cli.py ingest --file <path> --database <db> --table <table>`  
**Input:** Document path (CSV/JSON), target database and table  
**Output:** New rows in SQLite and success audit log entry  
**Agent Rule:** Use `source='ingest_document'`, ensure rollback on failure

**Example:**
```bash
python cli.py ingest --file data/products.csv --database inventory --table products
```

---

### 🧯 `verify_schema`

**Trigger:** `python tools/schema_validator.py --verify-database <db>`  
**Input:** Database path  
**Output:** Schema compliance report  
**Agent Rule:** Compare DB schema with expected format, report discrepancies

**Example:**
```bash
python tools/schema_validator.py --verify-database inventory.db
```

---

### 🚀 `deploy_setup`

**Trigger:** `./setup.sh` (Unix) or `setup.bat` (Windows)  
**Input:** Target directory and configuration preferences  
**Output:** Fully configured SQLite MCP server installation  
**Agent Rule:** Backup existing configs, validate Python dependencies

---

### 📊 `generate_report`

**Trigger:** `python tools/report_generator.py --database <db> --type <summary|performance|audit>`  
**Input:** Database and report type  
**Output:** Formatted report in markdown or JSON  
**Agent Rule:** Include timestamps, row counts, and performance metrics

## 🔌 MCP Integration Patterns

### Claude Desktop Direct Integration
```json
{
  "operation": "query_sql",
  "database": "inventory", 
  "sql": "SELECT * FROM products WHERE price > ?",
  "parameters": [100],
  "agent_context": "claude_desktop"
}
```

### External Agent File-Based Integration
```json
{
  "export_format": "agent_compatible",
  "timestamp": "2025-07-24T22:57:51Z",
  "database": "inventory",
  "query_results": [
    {"id": 1, "name": "Laptop", "price": 999.99},
    {"id": 2, "name": "Monitor", "price": 299.99}
  ],
  "metadata": {
    "row_count": 2,
    "query_hash": "abc123"
  }
}
```

## ⚠️ Agent Workflow Rules

### For Codex Agent (Automated Tasks)
- **Audit Logging**: All operations must generate audit log entries
- **Error Handling**: Failed operations must rollback and log errors
- **Data Validation**: Validate inputs before database operations
- **Resource Limits**: Respect query timeouts and memory limits
- **Backup Protocol**: Create backups before destructive operations

### For Manual Integration (ChatGPT, etc.)
- **Export First**: Generate JSON/CSV exports for analysis
- **No Direct DB Access**: Use exported files, not direct database connections
- **Version Control**: Track changes to exported data
- **Documentation**: Include context and metadata in exports

## 🛡️ Security & Access Control

### Agent Permissions Matrix

| Agent Type | Database Read | Database Write | File System | Configuration |
|------------|---------------|----------------|-------------|---------------|
| Claude Desktop | ✅ | ✅ | ✅ | ✅ |
| Codex Agent | ✅ | ✅ | ✅ | ❌ |
| GitHub Copilot | ✅ | ❌ | ✅ | ❌ |
| ChatGPT | ❌ | ❌ | ❌ | ❌ |
| Custom Agents | ✅ | ✅ | ✅ | ⚠️ |

### Security Guidelines
- **Input Validation**: All agents must validate inputs before processing
- **SQL Injection Prevention**: Use parameterized queries only
- **Path Traversal Protection**: Validate file paths within allowed directories
- **Audit Trail**: Log all agent operations for security monitoring
- **Resource Limits**: Implement timeouts and memory limits for long operations

## 📋 Manual Workflow for Solo Development

Since you've opted out of automated PRs:

1. **Codex Agent** submits diffs and recommendations
2. **Manual Review** of proposed changes via CLI or editor
3. **Manual Application** of approved changes
4. **Manual Commit** via `git commit` with appropriate messages
5. **Testing** using provided test suites

## 🔧 Agent Development Kit

### Python SDK Example
```python
from sqlite_mcp_client import SQLiteMCPClient

client = SQLiteMCPClient("sqlite_mcp_server.py", "databases")
result = client.query("inventory", "SELECT COUNT(*) FROM products")
print(result)
```

### CLI Wrapper Pattern
```bash
# Standard operations
./mcp_cli.sh create inventory
./mcp_cli.sh query inventory "SELECT * FROM products LIMIT 5"
./mcp_cli.sh import inventory products data/products.csv

# Agent-specific operations
./mcp_cli.sh agent-export inventory --format json --agent chatgpt
./mcp_cli.sh agent-validate audit.jsonl
./mcp_cli.sh agent-report inventory --type summary
```

## 📈 Performance Monitoring for Agents

### Metrics Tracked
- Query execution times
- Memory usage during operations
- Number of concurrent agent connections
- Error rates by agent type
- Data transfer volumes

### Monitoring Commands
```bash
# Check agent performance
python tools/monitor.py --agent-stats

# Audit agent operations
python tools/audit_analyzer.py --agent-filter codex --last-24h

# Generate agent usage report
python tools/report_generator.py --type agent-usage --format md
```

This comprehensive agent integration guide ensures all AI tools can effectively collaborate with your SQLite MCP server while maintaining security and operational integrity.
