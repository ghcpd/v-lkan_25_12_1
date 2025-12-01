#!/bin/bash

# Setup script for Label Conflict Detection System (Unix/Linux/Mac)

echo "=========================================="
echo "Label Conflict Detection System - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
elif command -v python &>/dev/null; then
    PYTHON_CMD=python
else
    echo "Error: Python is not installed. Please install Python 3.7 or higher."
    exit 1
fi

# Verify Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo "Found Python version: $PYTHON_VERSION"

# Check if version is 3.7 or higher
REQUIRED_VERSION="3.7"
if ! $PYTHON_CMD -c "import sys; exit(0 if sys.version_info >= (3, 7) else 1)"; then
    echo "Error: Python 3.7 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✓ Python version is compatible"
echo ""

# Install dependencies (optional, as we don't have required dependencies)
echo "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    $PYTHON_CMD -m pip install --upgrade pip
    $PYTHON_CMD -m pip install -r requirements.txt
    echo "✓ Dependencies installed"
else
    echo "⚠ requirements.txt not found, skipping dependency installation"
fi
echo ""

# Create output directories
echo "Creating output directories..."
mkdir -p output
mkdir -p reports
echo "✓ Output directories created"
echo ""

# Run tests
echo "Running test suite..."
$PYTHON_CMD test_conflict_analyzer.py
TEST_RESULT=$?

if [ $TEST_RESULT -eq 0 ]; then
    echo ""
    echo "✓ All tests passed successfully!"
else
    echo ""
    echo "⚠ Some tests failed. Please review the output above."
fi
echo ""

# Create sample run script
echo "Creating sample run script..."
cat > run_analysis.sh << 'EOF'
#!/bin/bash
# Sample script to run conflict analysis

PYTHON_CMD=${PYTHON_CMD:-python3}

echo "Running conflict analysis on tickets_label.jsonl..."
$PYTHON_CMD conflict_analyzer.py tickets_label.jsonl \
    --output output/analyzed_results.jsonl \
    --conflicts-only output/conflicts_only.jsonl \
    --summary output/analysis_summary.json

echo ""
echo "Analysis complete! Check the output directory for results."
EOF

chmod +x run_analysis.sh
echo "✓ Sample run script created: run_analysis.sh"
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Place your input data in the current directory"
echo "2. Run analysis: ./run_analysis.sh"
echo "   Or manually: $PYTHON_CMD conflict_analyzer.py <input_file>"
echo "3. View results in the output directory"
echo ""
echo "For Docker usage:"
echo "1. Build image: docker build -t conflict-analyzer ."
echo "2. Run analysis: docker run -v \$(pwd):/app/data conflict-analyzer python conflict_analyzer.py /app/data/tickets_label.jsonl"
echo ""
