# Quick Start Guide

This guide will get you up and running with the SQLite MCP Server in just a few minutes.

## Prerequisites

- Python 3.7+ installed on your system
- Claude Desktop installed
- Basic familiarity with command line/terminal

## Installation Methods

### Method 1: Automated Setup (Recommended)

#### Windows:
1. Download or clone this repository
2. Open Command Prompt or PowerShell in the repository folder
3. Run: `setup.bat`
4. Restart Claude Desktop

#### Linux/Mac:
1. Download or clone this repository
2. Open terminal in the repository folder
3. Run: `chmod +x setup.sh && ./setup.sh`
4. Restart Claude Desktop

### Method 2: Manual Setup

1. **Create directories:**
   ```bash
   # Windows
   mkdir %USERPROFILE%\mcp-servers\sqlite
   mkdir %USERPROFILE%\databases
   
   # Linux/Mac  
   mkdir -p ~/mcp-servers/sqlite
   mkdir -p ~/databases
   ```

2. **Copy the server:**
   ```bash
   # Copy sqlite_mcp_server.py to your mcp-servers/sqlite/ directory
   ```

3. **Update Claude Desktop config:**
   Edit `~/.claude/claude_desktop_config.json` (Linux/Mac) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):
   
   ```json
   {
     "mcpServers": {
       "filesystem": {
         "command": "npx",
         "args": ["-y", "@modelcontextprotocol/server-filesystem", "/your/home/directory"]
       },
       "sqlite": {
         "command": "python",
         "args": ["/path/to/sqlite_mcp_server.py", "/path/to/databases"]
       }
     }
   }
   ```

4. **Restart Claude Desktop**

## First Test

After installation, test your setup:

1. **Open Claude Desktop**
2. **Create a test database:**
   ```
   Create a new database called "test" and confirm it works.
   ```
3. **List available tools:**
   ```
   Show me all the SQLite tools available.
   ```

If you see the SQLite tools listed and can create a database, you're all set! 🎉

## Quick Examples

### Create and Query
```
Create a database called "inventory", add a products table with name, price, and quantity columns, then insert a few sample products.
```

### Import CSV Data
```
Create a CSV file with product data, then import it into the inventory database.
```

### Export Results
```
Query all products with price > $50 and export the results to a CSV file.
```

## Troubleshooting

### Python Not Found
- **Windows**: Install Python from python.org, make sure "Add to PATH" is checked
- **Linux**: `sudo apt install python3` (Ubuntu/Debian) or use your package manager
- **Mac**: `brew install python3` or install from python.org

### Configuration Issues
- Check that file paths are correct (use forward slashes in JSON, even on Windows)
- Ensure Claude Desktop has been restarted after config changes
- Verify Python can be run from command line: `python --version`

### Permission Errors
- **Windows**: Run Command Prompt as Administrator
- **Linux/Mac**: Ensure you have write permissions to your home directory

## What's Next?

- 📚 Read the full [README.md](README.md) for comprehensive documentation
- 🎯 Check out [examples/workflows.md](examples/workflows.md) for advanced use cases
- 🔧 Run [examples/create_sample_data.py](examples/create_sample_data.py) to create test data
- 💡 Start building your own data workflows!

## Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Review the full documentation in README.md
3. Look at the example configurations provided
4. Make sure all prerequisites are installed correctly

Happy data processing! 🚀
