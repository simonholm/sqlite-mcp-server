#!/bin/bash
# Setup script for SQLite MCP Server on Unix/Linux/Mac

set -e

echo "🚀 SQLite MCP Server Setup"
echo "=========================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.7+ and try again."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Get user's home directory and setup paths
HOME_DIR="$HOME"
MCP_DIR="$HOME_DIR/mcp-servers/sqlite"
DB_DIR="$HOME_DIR/databases"
CONFIG_FILE="$HOME_DIR/.claude/claude_desktop_config.json"

echo ""
echo "📁 Setting up directories:"
echo "   MCP Server: $MCP_DIR"
echo "   Databases:  $DB_DIR"

# Create directories
mkdir -p "$MCP_DIR"
mkdir -p "$DB_DIR"
mkdir -p "$(dirname "$CONFIG_FILE")"

# Copy server file
echo ""
echo "📋 Copying SQLite MCP server..."
cp sqlite_mcp_server.py "$MCP_DIR/"
chmod +x "$MCP_DIR/sqlite_mcp_server.py"

# Create or update Claude Desktop config
echo ""
echo "⚙️ Setting up Claude Desktop configuration..."

if [ -f "$CONFIG_FILE" ]; then
    echo "   Backing up existing config..."
    cp "$CONFIG_FILE" "${CONFIG_FILE}.backup.$(date +%Y%m%d_%H%M%S)"
fi

# Create config template
cat > "$CONFIG_FILE" << EOF
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "$HOME_DIR"]
    },
    "sqlite": {
      "command": "python3",
      "args": ["$MCP_DIR/sqlite_mcp_server.py", "$DB_DIR"]
    }
  }
}
EOF

echo "✅ Configuration written to: $CONFIG_FILE"

# Copy examples
echo ""
echo "📚 Setting up examples..."
cp -r examples "$MCP_DIR/"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Summary:"
echo "   • SQLite MCP Server installed in: $MCP_DIR"
echo "   • Database directory created: $DB_DIR" 
echo "   • Claude Desktop config updated: $CONFIG_FILE"
echo "   • Examples available in: $MCP_DIR/examples"
echo ""
echo "🚀 Next steps:"
echo "   1. Restart Claude Desktop"
echo "   2. Test with: 'Create a database called test'"
echo "   3. Check out examples in: $MCP_DIR/examples"
echo ""
echo "📖 Documentation: see README.md for detailed usage"
