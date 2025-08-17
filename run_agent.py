#!/usr/bin/env python3
"""
Simple script to run the agent - use this for testing!
"""
import os
import sys

# Ensure we're using the virtual environment
activate_this = os.path.join(os.path.dirname(__file__), 'venv', 'bin', 'activate_this.py')
if os.path.exists(activate_this):
    exec(open(activate_this).read(), {'__file__': activate_this})

# Run the main CLI
from src.cli.main import main

if __name__ == "__main__":
    main()