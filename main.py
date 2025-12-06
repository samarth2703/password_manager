#!/usr/bin/env python3
"""
main.py
CLI entry point for the Password Manager.
"""

import sys
import os
import argparse
import getpass
from pathlib import Path

# Attempt to import project modules; if not present, show helpful message.
try:
    from core import config
    from core import db as db_mod
    from core import crypto
    from core import generator
    from utils import helpers

    # ⭐ GUI SUPPORT IMPORTED HERE
    from gui import run_gui

except Exception as e:
    print("Error importing project modules. Make sure the folder structure and modules exist.")
    print("Import error:", e)
    sys.exit(1)


APP_NAME = "Personal Password Manager"


def prompt_master_password():
    """Prompt for master password without echo."""
    return getpass.getpass("Enter master password: ")


def show_entry(entry):
    """Nicely print an entry dict returned from db_mod."""
    print(f"[{entry['id']}] {entry['website']} | {entry['username']} | {entry['password']}")


def cmd_add(cipher):
    website = input("Website/App: ").strip()
    username = input("Username/Email: ").strip()
    pw_choice = input("Password (leave empty to generate, or type to use custom): ").strip()

    if not pw_choice:
        try:
            length = int(input("Generated password length (default 16): ") or 16)
        except ValueError:
            length = 16
        use_symbols = input("Include symbols? (y/N): ").strip().lower() == "y"
        use_numbers = input("Include numbers? (Y/n): ").strip().lower() != "n"
        password = generator.generate_password(length=length, use_symbols=use_symbols, use_numbers=use_numbers)
        print("Generated password:", password)
    else:
        password = pw_choice

    db_mod.add_entry(cipher, website, username, password)
    print("Saved.")


def cmd_list(cipher):
    entries = db_mod.list_entries(cipher)
    if not entries:
        print("No entries found.")
        return
    for e in entries:
        show_entry(e)


def cmd_view(cipher, entry_id):
    entry = db_mod.get_entry_by_id(cipher, entry_id)
    if not entry:
        print("Entry not found.")
        return
    show_entry(entry)
    try:
        if input("Copy password to clipboard? (y/N): ").strip().lower() == "y":
            helpers.copy_to_clipboard(entry["password"])
            print("Copied to clipboard.")
    except Exception:
        print("Clipboard not available on this platform.")


def cmd_update(cipher, entry_id):
    entry = db_mod.get_entry_by_id(cipher, entry_id)
    if not entry:
        print("Entry not found.")
        return

    print("Press enter to keep current value.")
    website = input(f"Website/App [{entry['website']}]: ").strip() or entry["website"]
    username = input(f"Username/Email [{entry['username']}]: ").strip() or entry["username"]

    pw_choice = input("Password (leave empty to keep, 'gen' to generate, or type new): ").strip()
    if pw_choice == "gen":
        try:
            length = int(input("Generated password length (default 16): ") or 16)
        except ValueError:
            length = 16
        use_symbols = input("Include symbols? (y/N): ").strip().lower() == "y"
        use_numbers = input("Include numbers? (Y/n): ").strip().lower() != "n"
        password = generator.generate_password(length=length, use_symbols=use_symbols, use_numbers=use_numbers)
        print("Generated password:", password)
    elif pw_choice == "":
        password = entry["password"]
    else:
        password = pw_choice

    db_mod.update_entry(cipher, entry_id, website, username, password)
    print("Updated.")


def cmd_delete(entry_id):
    confirm = input(f"Are you sure you want to delete entry {entry_id}? (type 'yes' to confirm): ")
    if confirm == "yes":
        db_mod.delete_entry(entry_id)
        print("Deleted.")
    else:
        print("Canceled.")


def ensure_data_dir():
    data_dir = Path(config.DATA_DIR)
    data_dir.mkdir(parents=True, exist_ok=True)


def main_cli():
    parser = argparse.ArgumentParser(description=APP_NAME)
    parser.add_argument("--init", action="store_true", help="Initialize local database and exit")
    parser.add_argument("--add", action="store_true", help="Add new password entry")
    parser.add_argument("--list", action="store_true", help="List all entries")
    parser.add_argument("--view", type=int, metavar="ID", help="View a single entry by ID")
    parser.add_argument("--update", type=int, metavar="ID", help="Update entry by ID")
    parser.add_argument("--delete", type=int, metavar="ID", help="Delete entry by ID")

    # ⭐ NEW GUI ARGUMENT
    parser.add_argument("--gui", action="store_true", help="Launch the GUI version")

    args = parser.parse_args()
    ensure_data_dir()

    # ⭐ IF GUI FLAG -> LAUNCH GUI AND EXIT CLI LOGIC
    if args.gui:
        run_gui()
        return

    if args.init:
        db_mod.init_db()
        print("Database initialized at:", config.DB_PATH)
        return

    # For any CLI operations, we require master password
    master = prompt_master_password()
    try:
        cipher = crypto.get_cipher(master)
    except Exception as e:
        print("Incorrect master password:", e)
        return

    db_mod.init_db()

    # Dispatch CLI actions
    if args.add:
        cmd_add(cipher)
    elif args.list:
        cmd_list(cipher)
    elif args.view is not None:
        cmd_view(cipher, args.view)
    elif args.update is not None:
        cmd_update(cipher, args.update)
    elif args.delete is not None:
        cmd_delete(args.delete)
    else:
        # Interactive CLI menu
        while True:
            print("\n=== Menu ===")
            print("1) Add entry")
            print("2) List entries")
            print("3) View entry")
            print("4) Update entry")
            print("5) Delete entry")
            print("6) Exit")

            choice = input("Choose: ").strip()

            if choice == "1":
                cmd_add(cipher)
            elif choice == "2":
                cmd_list(cipher)
            elif choice == "3":
                try:
                    eid = int(input("Entry ID: ").strip())
                    cmd_view(cipher, eid)
                except ValueError:
                    print("Invalid id.")
            elif choice == "4":
                try:
                    eid = int(input("Entry ID: ").strip())
                    cmd_update(cipher, eid)
                except ValueError:
                    print("Invalid id.")
            elif choice == "5":
                try:
                    eid = int(input("Entry ID: ").strip())
                    cmd_delete(eid)
                except ValueError:
                    print("Invalid id.")
            elif choice == "6":
                print("Bye.")
                break
            else:
                print("Invalid option.")


if __name__ == "__main__":
    try:
        main_cli()
    except KeyboardInterrupt:
        print("\nInterrupted. Bye.")
