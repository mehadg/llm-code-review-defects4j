#!/bin/bash

# This script installs the Defects4J framework and sets up the environment.

# Define the installation directory
DEFECTS4J_DIR="$HOME/defects4j"

# Clone the Defects4J repository
if [ ! -d "$DEFECTS4J_DIR" ]; then
    git clone https://github.com/rjust/defects4j.git "$DEFECTS4J_DIR"
fi

# Navigate to the Defects4J directory
cd "$DEFECTS4J_DIR" || exit

# Checkout the latest version
git checkout master

# Install dependencies
if [ -f "install.sh" ]; then
    bash install.sh
else
    echo "Installation script not found."
    exit 1
fi

# Set up environment variables
echo "export DEFECTS4J_HOME=$DEFECTS4J_DIR" >> ~/.bashrc
echo "export PATH=\$PATH:\$DEFECTS4J_HOME/framework/bin" >> ~/.bashrc

# Source the updated .bashrc
source ~/.bashrc

echo "Defects4J installation completed successfully."