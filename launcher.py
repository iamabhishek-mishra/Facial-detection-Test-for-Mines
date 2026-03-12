#!/usr/bin/env python3
"""
System Launcher - Choose Application Mode
"""

import os
import sys

def print_menu():
    print("\n" + "=" * 70)
    print("WORKER MONITORING SYSTEM - LAUNCHER")
    print("=" * 70)
    print("\n1. Attendance System (NEW!) ⭐")
    print("   - Worker check-in/check-out")
    print("   - Photo capture")
    print("   - Attendance records")
    print("   - Enhanced fatigue detection")
    print("\n2. Personal Monitoring")
    print("   - Individual sleepiness detection")
    print("   - No attendance tracking")
    print("   - Simple interface")
    print("\n3. Exit")
    print("=" * 70)

def main():
    while True:
        print_menu()
        choice = input("\nSelect option (1-3): ").strip()
        
        if choice == '1':
            print("\nStarting Attendance System...")
            print("=" * 70 + "\n")
            os.system("python attendance_system.py")
        elif choice == '2':
            print("\nStarting Personal Monitoring...")
            print("=" * 70 + "\n")
            os.system("python windows_app.py")
        elif choice == '3':
            print("\nExiting... Goodbye!")
            sys.exit(0)
        else:
            print("\nInvalid option. Please try again.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
