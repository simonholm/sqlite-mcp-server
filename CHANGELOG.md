# Changelog

All notable changes to the SQLite MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-07-24

### Added
- Initial release of SQLite MCP Server
- Complete MCP protocol implementation (2024-11-05)
- Core database operations:
  - `create_database` - Create new SQLite databases
  - `execute_sql` - Execute CREATE, INSERT, UPDATE, DELETE statements
  - `query_sql` - Execute SELECT queries with formatted results
  - `list_tables` - List all tables in a database
  - `describe_table` - Get detailed table schema information
  - `backup_database` - Create timestamped database backups
- File integration operations:
  - `import_csv` - Import CSV files into database tables
  - `export_csv` - Export query results to CSV files
- Advanced features:
  - WAL (Write-Ahead Logging) mode for better concurrent access
  - Parameterized queries for SQL injection prevention
  - Comprehensive error handling and logging
  - Resource listing for database discovery
- Integration with Anthropic's filesystem MCP
- Cross-platform support (Windows, Linux, macOS)
- Single-file design for easy deployment
- Complete documentation and examples
- Example workflows and use cases
- Sample data generation script

### Technical Details
- Python 3.7+ compatibility
- Uses only Python standard library (no external dependencies)
- Implements MCP protocol specification 2024-11-05
- SQLite database engine with WAL mode
- Async/await support for non-blocking operations
- JSON-RPC 2.0 protocol compliance

### Documentation
- Comprehensive README with setup instructions
- Example configuration files for different platforms
- Workflow examples and use cases
- API documentation for all tools
- Troubleshooting guide
- Contributing guidelines

## [Unreleased]

### Planned Features
- Database schema migration tools
- Advanced query result formatting options
- Support for multiple database connections
- Transaction management tools
- Performance optimization features
- Enhanced error reporting
- Plugin system for custom operations

---

## Release Notes

### v1.0.0 Release Notes

This is the initial stable release of the SQLite MCP Server. It provides a complete implementation of database operations for the Model Context Protocol, designed to work seamlessly with Anthropic's filesystem MCP.

**Key Highlights:**
- **Complete Integration**: Works perfectly with existing filesystem MCP setups
- **Production Ready**: Comprehensive error handling and WAL mode support
- **Easy Setup**: Single Python file with no external dependencies
- **Rich Features**: 8 powerful tools for database operations
- **Cross-Platform**: Works on Windows, Linux, and macOS
- **Well Documented**: Extensive documentation and examples

**Getting Started:**
1. Download `sqlite_mcp_server.py`
2. Add to your Claude Desktop MCP configuration
3. Restart Claude Desktop
4. Start creating databases and importing data!

**Upgrade Path:**
This is the first release, so no upgrades are needed.

**Breaking Changes:**
None - this is the initial release.

**Known Issues:**
- Large CSV imports may take time (this is expected for big datasets)
- Database locks may occur with very high concurrent access (use WAL mode)

**Community:**
- Report issues via GitHub
- Contribute improvements via pull requests
- Share your workflows and use cases

Thank you for using SQLite MCP Server! 🎉
