#!/bin/bash
# Setup script for Sushi UI on Raspberry Pi

echo "====================================="
echo "Sushi UI Setup Script"
echo "====================================="

# Create directory
echo "Creating sushi-ui directory..."
mkdir -p /home/mind/sushi-ui/static
cd /home/mind/sushi-ui

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install flask flask-cors --break-system-packages

# Copy files
echo "Copying UI files..."
# (Files will be copied via scp before running this script)

# Set permissions
echo "Setting permissions..."
chmod +x sushi_ui_backend.py

# Install systemd service
echo "Installing systemd service..."
sudo cp sushi-ui.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable sushi-ui.service

# Start the service
echo "Starting Sushi UI service..."
sudo systemctl start sushi-ui.service

# Check status
sleep 2
sudo systemctl status sushi-ui.service

echo ""
echo "====================================="
echo "Setup complete!"
echo "====================================="
echo "Access the UI at: http://10.0.0.166:5000"
echo ""
echo "Useful commands:"
echo "  sudo systemctl status sushi-ui   - Check status"
echo "  sudo systemctl restart sushi-ui  - Restart service"
echo "  sudo systemctl stop sushi-ui     - Stop service"
echo "  sudo journalctl -u sushi-ui -f   - View logs"
echo "====================================="
