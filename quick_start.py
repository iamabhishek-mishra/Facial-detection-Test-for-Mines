#!/usr/bin/env python3
"""Quick Start - Sleepiness Detection System"""
import os
import sys

print("\n" + "=" * 60)
print("SLEEPINESS & FATIGUE DETECTION SYSTEM")
print("=" * 60)
print("\nStarting application...")
print("=" * 60 + "\n")

try:
    os.system("python windows_app.py")
except KeyboardInterrupt:
    print("\nExiting...")
    sys.exit(0)
