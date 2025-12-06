#!/bin/bash

# This script checks out specific versions of buggy code from Defects4J and applies patches.

# Usage: ./checkout_and_patch.sh <bug_id>

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <bug_id>"
    exit 1
fi

BUG_ID=$1
DEFECTS4J_HOME="path/to/defects4j"  # Set the path to your Defects4J installation

# Checkout the buggy version
cd "$DEFECTS4J_HOME"
defects4j checkout --bug "$BUG_ID"

# Apply the patch
defects4j patch --bug "$BUG_ID"

echo "Checked out and patched bug $BUG_ID successfully."