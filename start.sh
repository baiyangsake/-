#!/bin/bash
echo "===================================="
echo "  Xingzhewujiang Website Server"
echo "===================================="
echo ""
echo "Checking Python..."
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "[ERROR] Python not found. Please install Python 3 first."
        exit 1
    fi
    PYTHON=python
else
    PYTHON=python3
fi
echo "Python is ready."
echo ""
echo "Installing dependencies..."
$PYTHON -m pip install -r requirements.txt 2>/dev/null || pip install -r requirements.txt
echo "Dependencies installed."
echo ""
echo "Starting server..."
echo ""
echo "  Website: http://localhost:5000"
echo "  Admin:   http://localhost:5000/admin"
echo "  Account: admin / admin123"
echo ""
echo "Press Ctrl+C to stop"
echo "===================================="
$PYTHON app.py
