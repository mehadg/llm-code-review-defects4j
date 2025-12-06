#!/bin/bash

# This script automates the extraction of buggy code and related files from Defects4J.

# Define the paths
RAW_DATA_DIR="data/defects4j/raw"
EXTRACTED_DATA_DIR="data/defects4j/extracted"
METADATA_DIR="data/metadata"

# Create necessary directories if they do not exist
mkdir -p "$RAW_DATA_DIR"
mkdir -p "$EXTRACTED_DATA_DIR"
mkdir -p "$METADATA_DIR"

# Function to extract buggy code and related files
extract_defects4j() {
    # Loop through each bug in Defects4J
    for bug_id in $(defects4j bugs); do
        # Checkout the bug
        defects4j checkout -p "$bug_id" -w "$RAW_DATA_DIR/$bug_id"

        # Copy the buggy code and test cases to the extracted directory
        cp -r "$RAW_DATA_DIR/$bug_id/src" "$EXTRACTED_DATA_DIR/$bug_id/"
        cp -r "$RAW_DATA_DIR/$bug_id/tests" "$EXTRACTED_DATA_DIR/$bug_id/"

        # Store metadata
        echo "Bug ID: $bug_id" >> "$METADATA_DIR/metadata.txt"
    done
}

# Execute the extraction function
extract_defects4j

echo "Extraction completed."