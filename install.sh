#!/bin/bash

echo "🚀 Installing Mercadona Ticket Analyzer..."
echo "=========================================="

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3 and try again."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed."
    echo "Please install pip3 and try again."
    exit 1
fi

echo "✅ pip3 found"

# Install dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Run test
echo "🧪 Running installation test..."
python3 test_installation.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Installation completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Set up Gmail API credentials:"
    echo "   - Go to https://console.cloud.google.com/"
    echo "   - Create a project and enable Gmail API"
    echo "   - Create OAuth 2.0 credentials (Desktop Application)"
    echo "   - Download and rename to 'credentials.json'"
    echo "   - Place in this directory"
    echo ""
    echo "2. Run the application:"
    echo "   python3 run.py"
    echo ""
    echo "3. Open your browser:"
    echo "   http://localhost:5000"
else
    echo ""
    echo "❌ Installation test failed. Please check the errors above."
    exit 1
fi

