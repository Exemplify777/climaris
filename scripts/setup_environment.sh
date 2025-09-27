#!/bin/bash
# Climaris Environment Setup Script
# This script sets up the environment for Climaris development

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

# Detect shell
SHELL_RC=""
if [ -n "$ZSH_VERSION" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -n "$BASH_VERSION" ]; then
    SHELL_RC="$HOME/.bashrc"
else
    SHELL_RC="$HOME/.profile"
fi

print_status "Setting up Climaris development environment..."

# Create the environment setup
ENV_SETUP='
# Climaris Development Environment Setup
# Start Podman service if not running
if ! pgrep -f "podman system service" > /dev/null; then
    podman system service --time=0 &
fi

# Set Docker host to Podman socket
export DOCKER_HOST=unix:///run/user/1000/podman/podman.sock
'

# Check if setup already exists
if grep -q "Climaris Development Environment Setup" "$SHELL_RC" 2>/dev/null; then
    print_status "Environment setup already exists in $SHELL_RC"
else
    print_status "Adding environment setup to $SHELL_RC"
    echo "$ENV_SETUP" >> "$SHELL_RC"
    print_success "Environment setup added to $SHELL_RC"
fi

# Create a desktop entry for easy access
DESKTOP_ENTRY="$HOME/.local/share/applications/climaris-dev.desktop"
mkdir -p "$(dirname "$DESKTOP_ENTRY")"

cat > "$DESKTOP_ENTRY" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Climaris Dev Environment
Comment=Start Climaris Development Environment
Exec=gnome-terminal --working-directory=$(pwd) -- bash -c './scripts/start_climaris_dev.sh; exec bash'
Icon=applications-development
Terminal=true
Categories=Development;
EOF

print_success "Created desktop entry: $DESKTOP_ENTRY"

# Create a quick alias
print_status "Creating quick alias 'climaris'..."
echo "alias climaris='cd $(pwd) && ./scripts/start_climaris_dev.sh'" >> "$SHELL_RC"

print_success "Environment setup completed!"
echo ""
echo "To apply the changes, run:"
echo "  source $SHELL_RC"
echo ""
echo "Or restart your terminal session."
echo ""
echo "You can now use:"
echo "  climaris start    - Start the development environment"
echo "  climaris stop     - Stop all services"
echo "  climaris status   - Check service status"
echo "  climaris logs     - View logs"
