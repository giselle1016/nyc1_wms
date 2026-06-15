#!/bin/bash
echo "Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "Starting Warehouse WMS..."
python3 main.py
