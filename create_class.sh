#!/bin/bash
# Wrapper script for creating NAV classification tree content
#
# Usage:
#   ./create_class.sh NAV_1              # Create all content for NAV_1
#   ./create_class.sh NAV_9 --force      # Force overwrite
#   ./create_class.sh NAV_15 --help      # Show help

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 not found${NC}"
    exit 1
fi

# Check if virtual environment exists
if [ -d ".venv" ]; then
    echo -e "${BLUE}Activating virtual environment...${NC}"
    source .venv/bin/activate
fi

# Run the Python script
echo -e "${GREEN}Creating NAV classification tree content...${NC}"
python3 create_nav_class.py "$@"

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo -e "${GREEN}✅ Success!${NC}"
else
    echo -e "${RED}❌ Failed with exit code $exit_code${NC}"
fi

exit $exit_code
