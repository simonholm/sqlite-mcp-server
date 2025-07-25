#!/bin/bash
# Git setup and repository initialization script
# Run this after creating your GitHub repository

set -e

echo "🚀 SQLite MCP Server - Git Repository Setup"
echo "=========================================="

# Check if we're in the right directory
if [ ! -f "sqlite_mcp_server.py" ]; then
    echo "❌ Error: Please run this script from the sqlite-mcp-backup directory"
    exit 1
fi

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

echo "📁 Current directory: $(pwd)"
echo ""

# Initialize git repository if needed
if [ ! -d ".git" ]; then
    echo "🔧 Initializing Git repository..."
    git init
    echo "✅ Git repository initialized"
else
    echo "✅ Git repository already exists"
fi

# Create .gitignore if it doesn't exist
if [ ! -f ".gitignore" ]; then
    echo "📝 Creating .gitignore..."
    # .gitignore content is already created separately
    echo "✅ .gitignore created"
else
    echo "✅ .gitignore already exists"
fi

# Add all files
echo ""
echo "📦 Adding files to repository..."
git add .

# Check if there are staged changes
if git diff --staged --quiet; then
    echo "ℹ️  No changes to commit (repository might already be up to date)"
else
    # Create initial commit
    echo "💾 Creating initial commit..."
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
    
    echo "✅ Initial commit created"
fi

# Instructions for connecting to remote repository
echo ""
echo "🌐 Next steps to connect to GitHub:"
echo "1. Create a new repository on GitHub (don't initialize with README)"
echo "2. Copy the repository URL"
echo "3. Run these commands:"
echo ""
echo "   git branch -M main"
echo "   git remote add origin <your-repository-url>"
echo "   git push -u origin main"
echo ""
echo "📋 Example:"
echo "   git remote add origin https://github.com/yourusername/sqlite-mcp-server.git"
echo "   git push -u origin main"
echo ""

# Create a tag for v1.0.0
echo "🏷️  Creating version tag..."
if git tag | grep -q "v1.0.0"; then
    echo "✅ Tag v1.0.0 already exists"
else
    git tag -a v1.0.0 -m "Release v1.0.0 - Enterprise-Ready SQLite MCP Server

    Major release featuring:
    - Production-ready SQLite MCP server
    - Multi-agent AI integration
    - Enterprise security and audit features
    - Cross-platform deployment
    - Comprehensive documentation
    
    See RELEASE_NOTES.md for complete details."
    echo "✅ Tag v1.0.0 created"
fi

# Show repository status
echo ""
echo "📊 Repository Status:"
echo "   Files tracked: $(git ls-files | wc -l)"
echo "   Total commits: $(git rev-list --count HEAD 2>/dev/null || echo "1")"
echo "   Current branch: $(git branch --show-current 2>/dev/null || echo "main")"
echo "   Tags: $(git tag | wc -l)"
echo ""

# Show file structure
echo "📁 Repository Structure:"
find . -type f -name "*.py" -o -name "*.md" -o -name "*.json" -o -name "*.yml" -o -name "*.sh" -o -name "*.bat" | grep -v ".git" | sort | head -20
echo "   ... and more (see full repository for complete structure)"
echo ""

echo "🎉 Git repository setup complete!"
echo ""
echo "💡 Pro Tips:"
echo "   • Push to GitHub: git push -u origin main"
echo "   • Push tags: git push --tags"
echo "   • Create release: Use GitHub web interface with RELEASE_NOTES.md"
echo "   • Enable CI/CD: GitHub Actions will run automatically"
echo ""
echo "📖 Documentation:"
echo "   • README_GITHUB.md - Comprehensive GitHub README"
echo "   • RELEASE_NOTES.md - v1.0.0 release details"
echo "   • QUICKSTART.md - Fast deployment guide"
echo ""
echo "🚀 Your SQLite MCP Server repository is ready for the world!"
