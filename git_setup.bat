@echo off
REM Git setup script for Windows
REM SQLite MCP Server Repository Setup

echo 🚀 SQLite MCP Server - Git Repository Setup (Windows)
echo =====================================================

REM Check if we're in the right directory
if not exist "sqlite_mcp_server.py" (
    echo ❌ Error: Please run this script from the sqlite-mcp-backup directory
    pause
    exit /b 1
)

REM Check if git is installed
git --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ❌ Git is not installed. Please install Git for Windows first.
    echo Download from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo 📁 Current directory: %CD%
echo.

REM Initialize git repository if needed
if not exist ".git" (
    echo 🔧 Initializing Git repository...
    git init
    echo ✅ Git repository initialized
) else (
    echo ✅ Git repository already exists
)

REM Add all files
echo.
echo 📦 Adding files to repository...
git add .

REM Check if there are staged changes
git diff --staged --quiet
if %ERRORLEVEL% neq 0 (
    echo 💾 Creating initial commit...
    git commit -m "Initial commit - SQLite MCP Server v1.0.0

    🎉 Features:
    - Production-ready SQLite MCP server
    - Multi-agent AI integration (Claude Desktop, ChatGPT, Codex, GitHub Copilot)
    - Enterprise security with audit trails
    - Cross-platform automated setup
    - Comprehensive documentation and testing
    - Docker deployment support
    - CI/CD pipeline with security scanning
    
    🛠️ Components:
    - Core MCP server implementation
    - CLI interface and Python SDK
    - Memory export and session validation tools
    - Multi-agent integration guides
    - Production configuration and monitoring
    
    🔒 Security:
    - SQL injection prevention
    - Input validation and sanitization
    - Comprehensive audit logging
    - Path traversal protection
    - Role-based access control
    
    📚 Documentation:
    - Complete setup guides (QUICKSTART.md)
    - Technical specifications (TECHNICAL_SPEC.md)
    - Security policy (SECURITY.md)
    - Agent integration guide (AGENTS.md)
    - Example workflows and use cases"
    
    echo ✅ Initial commit created
) else (
    echo ℹ️  No changes to commit (repository might already be up to date)
)

REM Set main branch
echo.
echo 🌿 Setting main branch...
git branch -M main

REM Create tag for v1.0.0
echo 🏷️  Creating version tag...
git tag | findstr "v1.0.0" >nul
if %ERRORLEVEL% neq 0 (
    git tag -a v1.0.0 -m "Release v1.0.0 - Enterprise-Ready SQLite MCP Server"
    echo ✅ Tag v1.0.0 created
) else (
    echo ✅ Tag v1.0.0 already exists
)

echo.
echo 🌐 Next steps to connect to GitHub:
echo 1. Create a new repository on GitHub (don't initialize with README)
echo 2. Copy the repository URL
echo 3. Run these commands:
echo.
echo    git remote add origin ^<your-repository-url^>
echo    git push -u origin main
echo    git push --tags
echo.
echo 📋 Example:
echo    git remote add origin https://github.com/yourusername/sqlite-mcp-server.git
echo    git push -u origin main
echo    git push --tags
echo.

echo 🎉 Git repository setup complete!
echo.
echo 💡 Pro Tips:
echo    • Create GitHub repository at: https://github.com/new
echo    • Use README_GITHUB.md for your GitHub repository description
echo    • Enable GitHub Actions for automated CI/CD
echo.
pause
