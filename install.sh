#!/bin/bash
# Installation script for Medical Dictation Tool

echo "========================================"
echo "Medical Dictation Tool - Installation"
echo "========================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or later."
    echo "   Visit: https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

echo "✅ pip3 found"
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
echo "This may take a few minutes..."
echo ""

pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Dependencies installed successfully!"
else
    echo ""
    echo "❌ Failed to install dependencies."
    echo "   Try running: pip3 install -r requirements.txt manually"
    exit 1
fi

echo ""
echo "========================================"
echo "Installation Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Grant Accessibility permissions:"
echo "   System Preferences → Security & Privacy → Privacy → Accessibility"
echo "   Add your Terminal app and Python"
echo ""
echo "2. Grant Microphone permissions:"
echo "   System Preferences → Security & Privacy → Privacy → Microphone"
echo "   Check your Terminal app"
echo ""
echo "3. Run the application:"
echo "   python3 medical_dictation.py"
echo ""
echo "The first run will download the Whisper model (~3GB)."
echo ""
echo "See README.md for detailed instructions."
echo ""
