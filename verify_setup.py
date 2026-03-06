#!/usr/bin/env python3
"""
Verification script for Bronze Tier AI Employee setup

Checks that all required components are in place and properly configured.
"""

import sys
from pathlib import Path


def check_vault_structure():
    """Verify the vault directory structure exists."""
    print("Checking vault structure...")

    vault_path = Path("vault")
    if not vault_path.exists():
        print("❌ vault/ directory not found")
        return False

    required_dirs = [
        "Inbox",
        "Needs_Action",
        "Done",
        "Plans",
        "Pending_Approval",
        "Approved",
        "Rejected",
        "Logs"
    ]

    all_exist = True
    for dir_name in required_dirs:
        dir_path = vault_path / dir_name
        if dir_path.exists():
            print(f"[OK] {dir_name}/ exists")
        else:
            print(f"[FAIL] {dir_name}/ missing")
            all_exist = False

    return all_exist


def check_vault_files():
    """Verify required vault files exist."""
    print("\nChecking vault files...")

    vault_path = Path("vault")
    required_files = [
        "Dashboard.md",
        "Company_Handbook.md",
        "Business_Goals.md"
    ]

    all_exist = True
    for file_name in required_files:
        file_path = vault_path / file_name
        if file_path.exists():
            print(f"[OK] {file_name} exists")
        else:
            print(f"[FAIL] {file_name} missing")
            all_exist = False

    return all_exist


def check_scripts():
    """Verify required scripts exist."""
    print("\nChecking scripts...")

    required_scripts = [
        "filesystem_watcher.py",
        "orchestrator.py",
        "requirements.txt"
    ]

    all_exist = True
    for script_name in required_scripts:
        script_path = Path(script_name)
        if script_path.exists():
            print(f"[OK] {script_name} exists")
        else:
            print(f"[FAIL] {script_name} missing")
            all_exist = False

    return all_exist


def check_dependencies():
    """Check if required Python packages are installed."""
    print("\nChecking dependencies...")

    try:
        import watchdog
        print("[OK] watchdog package installed")
        return True
    except ImportError:
        print("[FAIL] watchdog package not installed")
        print("   Run: pip install -r requirements.txt")
        return False


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("Bronze Tier AI Employee - Verification Script")
    print("=" * 60)
    print()

    checks = [
        ("Vault Structure", check_vault_structure),
        ("Vault Files", check_vault_files),
        ("Scripts", check_scripts),
        ("Dependencies", check_dependencies)
    ]

    results = []
    for check_name, check_func in checks:
        result = check_func()
        results.append((check_name, result))
        print()

    print("=" * 60)
    print("Verification Summary")
    print("=" * 60)

    all_passed = True
    for check_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} - {check_name}")
        if not result:
            all_passed = False

    print()
    if all_passed:
        print("SUCCESS: All checks passed! Bronze tier setup is complete.")
        print()
        print("Next steps:")
        print("1. Run the filesystem watcher: python filesystem_watcher.py")
        print("2. Run the orchestrator: python orchestrator.py")
        print("3. Test by dropping files into Drop_Folder/")
        return 0
    else:
        print("WARNING: Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())