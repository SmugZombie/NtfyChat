#!/bin/bash

# NTFY Chat Installer
# This script installs NTFY Chat locally

set -e

echo "🚀 NTFY Chat Installer"
echo "======================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3 and try again."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Found Python $PYTHON_VERSION"

# Check Python version (3.7+)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 7 ]); then
    echo "❌ Python 3.7 or higher is required. Found Python $PYTHON_VERSION"
    exit 1
fi

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
python3 -m pip install --user -q -r "$SCRIPT_DIR/requirements.txt"

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"

# Make the main script executable
chmod +x "$SCRIPT_DIR/ntfychat.py"

# Create a symlink or wrapper script in a location that's in PATH
INSTALL_DIR="$HOME/.local/bin"
mkdir -p "$INSTALL_DIR"

# Create a wrapper script
WRAPPER_SCRIPT="$INSTALL_DIR/ntfychat"
cat > "$WRAPPER_SCRIPT" << EOF
#!/bin/bash
cd "$SCRIPT_DIR"
python3 "$SCRIPT_DIR/ntfychat.py" "\$@"
EOF

chmod +x "$WRAPPER_SCRIPT"

# Check if ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$INSTALL_DIR:"* ]]; then
    echo ""
    echo "⚠️  Warning: $INSTALL_DIR is not in your PATH"
    echo "Add this line to your ~/.zshrc or ~/.bashrc:"
    echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
    echo ""
    echo "Then run: source ~/.zshrc (or source ~/.bashrc)"
    echo ""
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "You can now run NTFY Chat with:"
echo "  ntfychat"
echo ""
echo "Or directly with:"
echo "  python3 $SCRIPT_DIR/ntfychat.py"
echo ""

