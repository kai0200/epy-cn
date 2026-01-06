#!/bin/bash
# Build script for Linux installation packages

set -e

echo "Building epy-reader for Linux..."

# Check if poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "Error: Poetry is not installed. Please install it first:"
    echo "  curl -sSL https://install.python-poetry.org | python3 -"
    exit 1
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist/ build/ *.egg-info

# Build the package using Poetry
echo "Building package with Poetry..."
poetry build

# The built packages will be in dist/ directory
echo ""
echo "Build completed! Packages are in dist/ directory:"
ls -lh dist/

echo ""
echo "To install on Linux, use one of these methods:"
echo ""
echo "1. Install from wheel (recommended):"
echo "   pip3 install dist/epy_reader-*.whl"
echo ""
echo "2. Install from source distribution:"
echo "   pip3 install dist/epy_reader-*.tar.gz"
echo ""
echo "3. Install directly from source:"
echo "   pip3 install ."
echo ""
echo "4. Install in development mode:"
echo "   pip3 install -e ."
echo ""


