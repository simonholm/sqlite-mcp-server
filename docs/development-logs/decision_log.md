# MCP Server Decision Log

## 2025-07-26 (Post-Outage)

### Action: Switched to `sqlite_mcp_server_fixed.py`
- **Reason**: Conservative approach recommended by ChatGPT
- **Previous**: `sqlite_mcp_server_logged.py` showing as "failed"
- **Current**: `sqlite_mcp_server_fixed.py` (minimal, validated version)

### Rationale
1. ChatGPT validated all three server versions during Claude outage
2. Logged version may have dependency issues (psutil)
3. Fixed version is minimal and has fewer failure points
4. Better to establish working baseline first

### Next Steps
1. Restart Claude Desktop
2. Check if SQLite server shows as "connected"
3. Test basic functionality
4. Diagnose logged version issues separately
5. Upgrade back to logged version once stable

### Rollback Plan
If fixed version also fails:
- Try `sqlite_mcp_server.py` (original full version)
- Check Python environment
- Verify `C:\Users\simon\databases` permissions

## 2025-07-27 (Schema Validation Recurrence)

### Issue: Schema validation errors returned after reboot
- **Problem**: MCP server showing validation errors despite working previously
- **Root Cause**: Claude Desktop sending null IDs after restart, but server expected numbers
- **Evidence**: Zod validation errors for "Expected number, received null" on ID field

### Solution: Created `sqlite_mcp_server_id_fixed.py`
- **ID Handling**: Flexible handling of null/number/string IDs
- **Schema Updates**: Added `additionalProperties: false` for stricter validation
- **Method Coverage**: Implemented all required MCP methods (resources/list, resources/read)
- **Version**: Bumped to v1.0.1 to track this fix

### Key Learning
MCP servers must be robust to client implementation variations. Claude Desktop may send different request formats after restarts or updates. Always implement:
- Flexible input validation
- Type coercion for protocol fields
- Comprehensive error handling
- All required MCP methods

### Files Created
- `sqlite_mcp_server_id_fixed.py` - Production version with ID flexibility
- Updated configurations to use new version
- Logged in code_projects.db for tracking
