@echo off
REM Setup script for SQLite MCP Server on Windows

echo 🚀 SQLite MCP Server Setup
echo ==========================

REM Check if Python is available
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ❌ Python is required but not installed.
    echo Please install Python 3.7+ and try again.
    pause
    exit /b 1
)

echo ✅ Python found:
python --version

REM Setup paths
set "HOME_DIR=%USERPROFILE%"
set "MCP_DIR=%HOME_DIR%\mcp-servers\sqlite"
set "DB_DIR=%HOME_DIR%\databases" 
set "CONFIG_FILE=%APPDATA%\Claude\claude_desktop_config.json"

echo.
echo 📁 Setting up directories:
echo    MCP Server: %MCP_DIR%
echo    Databases:  %DB_DIR%

REM Create directories
if not exist "%MCP_DIR%" mkdir "%MCP_DIR%"
if not exist "%DB_DIR%" mkdir "%DB_DIR%"
if not exist "%APPDATA%\Claude" mkdir "%APPDATA%\Claude"

REM Copy server file
echo.
echo 📋 Copying SQLite MCP server...
copy sqlite_mcp_server.py "%MCP_DIR%\" >nul

REM Create or update Claude Desktop config
echo.
echo ⚙️ Setting up Claude Desktop configuration...

if exist "%CONFIG_FILE%" (
    echo    Backing up existing config...
    copy "%CONFIG_FILE%" "%CONFIG_FILE%.backup.%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%" >nul
)

REM Create config template (using forward slashes for JSON)
set "HOME_JSON=%HOME_DIR:\=/%"
set "MCP_JSON=%MCP_DIR:\=/%"
set "DB_JSON=%DB_DIR:\=/%"

(
echo {
echo   "mcpServers": {
echo     "filesystem": {
echo       "command": "npx",
echo       "args": ["-y", "@modelcontextprotocol/server-filesystem", "%HOME_JSON%"]
echo     },
echo     "sqlite": {
echo       "command": "python",
echo       "args": ["%MCP_JSON%/sqlite_mcp_server.py", "%DB_JSON%"]
echo     }
echo   }
echo }
) > "%CONFIG_FILE%"

echo ✅ Configuration written to: %CONFIG_FILE%

REM Copy examples
echo.
echo 📚 Setting up examples...
xcopy examples "%MCP_DIR%\examples" /E /I /Q >nul

echo.
echo 🎉 Setup complete!
echo.
echo 📋 Summary:
echo    • SQLite MCP Server installed in: %MCP_DIR%
echo    • Database directory created: %DB_DIR%
echo    • Claude Desktop config updated: %CONFIG_FILE%
echo    • Examples available in: %MCP_DIR%\examples
echo.
echo 🚀 Next steps:
echo    1. Restart Claude Desktop
echo    2. Test with: 'Create a database called test'
echo    3. Check out examples in: %MCP_DIR%\examples
echo.
echo 📖 Documentation: see README.md for detailed usage
echo.
pause
