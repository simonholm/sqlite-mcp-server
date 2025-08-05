# SQLite MCP Server - Development Workflow

## Repository Structure

### Branches
- **main**: Production-ready code (GitHub synchronized)
- **development**: Active development work
- **feature/***: Specific feature development branches
- **experimental/***: Testing and experimental branches

### Directories
- **versions/**: Development iterations and working versions
- **experimental/**: Experimental features and tests
- **docs/development-logs/**: Development decisions and documentation
- **configs/testing/**: Configuration variations for testing

## Current Development Status

### Working Versions
- **sqlite_mcp_server_v1.0_working.py**: Latest working iteration
- **sqlite_mcp_server_fixed.py**: Minimal stable version

### Key Issues Resolved
- ID validation flexibility (null/number/string handling)
- Schema validation compliance
- Performance monitoring integration

### Development Process
1. Work in **development** branch for active development
2. Create **feature/** branches for specific enhancements
3. Test configurations in **configs/testing/**
4. Document decisions in **docs/development-logs/**
5. Merge stable changes to **main** for production

## Next Steps
1. Consolidate experimental features into development branch
2. Create proper test suite
3. Establish CI/CD pipeline
4. Clean up configuration management
