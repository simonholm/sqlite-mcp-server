# SQLite MCP Server

A Model Context Protocol (MCP) server that provides SQLite database operations, designed to work seamlessly alongside Anthropic's filesystem MCP for complete file + database workflows.

## Features

### Core Database Operations
- **create_database**: Create new SQLite databases
- **execute_sql**: Run CREATE, INSERT, UPDATE, DELETE statements  
- **query_sql**: Execute SELECT queries with formatted table results
- **list_tables**: Show all tables in a database
- **describe_table**: Get detailed table schema information
- **backup_database**: Create timestamped database backups

### Integration with Filesystem MCP
- **import_csv**: Import CSV files (created/managed by filesystem MCP) into database tables
- **export_csv**: Export query results to CSV files (accessible via filesystem MCP)
- Works with the same directory structure as your filesystem MCP
- Seamless data flow between file operations and database operations

## Installation

### Requirements
- Python 3.7+
- SQLite3 (included with Python)
- Claude Desktop with MCP support

### Setup Steps

1. **Save the MCP server**:
   ```bash
   # Create directory for the server
   mkdir -p /path/to/your/mcp-servers/sqlite
   
   # Copy the server file
   cp sqlite_mcp_server.py /path/to/your/mcp-servers/sqlite/
   
   # Make it executable (Linux/Mac)
   chmod +x /path/to/your/mcp-servers/sqlite/sqlite_mcp_server.py
   ```

2. **Create database directory**:
   ```bash
   mkdir -p /path/to/your/databases
   ```

3. **Update Claude Desktop configuration**:
   Edit your `claude_desktop_config.json`:

   ```json
   {
     "mcpServers": {
       "filesystem": {
         "command": "npx",
         "args": ["-y", "@modelcontextprotocol/server-filesystem", "/your/workspace/path"]
       },
       "sqlite": {
         "command": "python",
         "args": ["/path/to/your/mcp-servers/sqlite/sqlite_mcp_server.py", "/path/to/your/databases"]
       }
     }
   }
   ```

4. **Restart Claude Desktop**

## Directory Structure

```
your-workspace/
├── files/                    # Regular files (filesystem MCP)
├── data/                     # CSV files for import/export
├── databases/                # SQLite databases (SQLite MCP)
│   ├── inventory.db
│   ├── sales.db
│   └── backups/
└── reports/                  # Generated reports
```

## Usage Examples

### Basic Database Operations
```
Create a database called "inventory" and set up a products table with columns for id, name, price, and quantity.
```

### File + Database Integration
```
Check if there's a products.csv file in the data folder. If there is, import it into the inventory database, then show me the top 10 most expensive products.
```

### Data Analysis Workflows
```
Query the sales database for all transactions this month, export the results to a CSV file, then create a summary report and save it as a text file.
```

### Database Management
```
Show me all tables in the customer database, describe the structure of the orders table, and create a backup of the database.
```

## Configuration Options

### Windows Example
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\Users\\YourName\\workspace"]
    },
    "sqlite": {
      "command": "python",
      "args": ["C:\\Users\\YourName\\mcp-servers\\sqlite\\sqlite_mcp_server.py", "C:\\Users\\YourName\\databases"]
    }
  }
}
```

### Linux/Mac Example
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx", 
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/home/username/workspace"]
    },
    "sqlite": {
      "command": "python3",
      "args": ["/home/username/mcp-servers/sqlite/sqlite_mcp_server.py", "/home/username/databases"]
    }
  }
}
```

## Technical Details

- **Protocol**: Implements MCP (Model Context Protocol) 2024-11-05
- **Database**: SQLite with WAL (Write-Ahead Logging) mode for better concurrent access
- **Dependencies**: Uses only Python standard library (no external packages needed)
- **Security**: Uses parameterized queries to prevent SQL injection
- **Error Handling**: Comprehensive error handling and logging

## Integration Benefits

1. **Seamless Workflows**: Both MCPs work with the same file system, enabling smooth data workflows
2. **Data Import/Export**: Easy CSV import from files managed by filesystem MCP  
3. **Backup and Recovery**: Database backups are saved as files accessible via filesystem MCP
4. **Report Generation**: Query results can be exported and processed as files
5. **Concurrent Access**: Uses WAL mode for better performance when both systems access files

## Troubleshooting

### Common Issues

1. **Permission Errors**: Ensure the database directory exists and is writable
2. **Path Issues**: Use absolute paths in the configuration file
3. **Python Not Found**: Ensure Python is in your system PATH
4. **Import Errors**: Check that CSV file paths are correct relative to workspace

### Testing the Setup

After configuration, restart Claude Desktop and try:
```
List all available tools and resources. Then create a test database and show me it works.
```

You should see both filesystem tools and SQLite tools available.

## License

MIT License - Feel free to use, modify, and distribute.

## Contributing

This is a single-file implementation designed for simplicity and reliability. For contributions:

1. Test thoroughly with various SQLite operations
2. Ensure compatibility with the official filesystem MCP
3. Maintain the single-file design for easy deployment
4. Add comprehensive error handling for edge cases

## MCP Performance Optimization

### Problem: Claude Desktop Slow Response Times

When using filesystem MCP with large directory monitoring, Claude Desktop can experience severe performance issues including word-by-word typing delays.

### Root Cause Analysis
Filesystem MCP monitoring directories with high file counts creates massive I/O overhead:
- User profile directories (50,000+ files)  
- Cloud sync folders (OneDrive, Dropbox, Google Drive)
- Development tool caches (.vscode, .cursor, node_modules)
- Package manager directories (scoop, npm, pip caches)

### Diagnostic Process

#### Step 1: Measure Current File Count
```powershell
# Count files in currently monitored directory
$fileCount = (Get-ChildItem -Path "C:\Users\[username]" -Recurse -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Host "Total files being monitored: $fileCount"

# Identify largest subdirectories causing overhead
Get-ChildItem -Path "C:\Users\[username]" -Directory -ErrorAction SilentlyContinue | 
    ForEach-Object {
        $dirFileCount = (Get-ChildItem -Path $_.FullName -Recurse -ErrorAction SilentlyContinue | Measure-Object).Count
        [PSCustomObject]@{
            Directory = $_.Name
            FileCount = $dirFileCount
        }
    } | Sort-Object FileCount -Descending | Select-Object -First 10
```

#### Step 2: Test Performance Without MCP
```json
{
  "mcpServers": {}
}
```
Apply this configuration, restart Claude Desktop, and test typing speed.

#### Step 3: Implement Targeted Configuration
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-filesystem", "C:\\Users\\[username]\\specific_project_directory"]
    },
    "sqlite": {
      "command": "python",
      "args": ["C:\\path\\to\\sqlite_mcp_server.py", "C:\\path\\to\\databases"]
    }
  }
}
```

### Performance Optimization Guidelines

#### Best Practices
1. **Never monitor entire user directories** - Contains too many files
2. **Exclude cloud sync folders** - High file counts and constant changes  
3. **Avoid development tool directories** - Frequent file operations
4. **Limit to specific project directories** - <1,000 files recommended
5. **Test incrementally** - Add MCP servers one at a time

#### Configuration File Locations
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

#### Troubleshooting Steps
1. Disable all MCP servers to establish baseline performance
2. Enable SQLite MCP only (minimal I/O impact)
3. Add filesystem MCP with restricted directory scope
4. Monitor file counts in watched directories
5. Restart Claude Desktop completely after configuration changes

#### Example Performance Results
- **Before Optimization**: ~49,000 files monitored, severe typing delays
- **After Optimization**: ~100 files monitored, normal performance
- **Performance Improvement**: 99%+ reduction in filesystem overhead

### Diagnostic Script
Save as `claude_mcp_diagnostic.ps1` for future troubleshooting:
```powershell
$logFile = "claude_mcp_diagnostic_log.csv"

if (-not (Test-Path $logFile)) {
    "Timestamp,Test,ProcessName,CPU_Usage,Memory_MB,Handles,Status" | Out-File -Encoding UTF8 -FilePath $logFile
}

function Log-Performance {
    param($testName, $status = "")
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss.fff"
    $claudeProcess = Get-Process | Where-Object { $_.ProcessName -like "*claude*" }
    
    foreach ($proc in $claudeProcess) {
        $cpu = try { [math]::Round($proc.CPU, 2) } catch { 0 }
        $mem = try { [math]::Round($proc.WorkingSet64 / 1MB, 1) } catch { 0 }
        $handles = try { $proc.HandleCount } catch { 0 }
        
        "$timestamp,$testName,$($proc.ProcessName),$cpu,$mem,$handles,$status" | Out-File -Append -FilePath $logFile
    }
}

# Run diagnostic
Log-Performance "Baseline" "Started"
$fileCount = (Get-ChildItem -Path "C:\Users\[username]" -Recurse -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Host "Files being monitored by filesystem MCP: $fileCount"
Log-Performance "FileCount" "TotalFiles:$fileCount"
Write-Host "Diagnostic complete. Check $logFile for results."
```

---
*Performance optimization guide added 2025-08-04 - Based on successful resolution of 49K+ file monitoring overhead*

## Version History

- **v1.0.0**: Initial release with all core features
  - Complete MCP protocol implementation
  - All 8 SQLite tools (create, query, import, export, etc.)
  - Seamless integration with filesystem MCP
  - WAL mode support for concurrent access
  - Comprehensive error handling
