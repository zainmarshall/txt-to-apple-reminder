import subprocess
import time
import re
import argparse
import sys
from pathlib import Path

# variety of words for the same stores so heres a mapping
map_keyword_to_list = {
    "Whole Foods": ["whole"],
    "Trader Joes": ["trader"],
    "Walmart": ["walmart", "giant", "giants"],
    "Indian Store": ["indian"],
}


# Run Applescript
def run_applescript(script):
    subprocess.run(["osascript", "-e", script])


# Create a new reminders list with a cretain name if it doesn't exist if that
def create_list(name):
    name = name.replace('"', '\\"')
    script = f"""
    tell application "Reminders"
        if not (exists list "{name}") then
            make new list with properties {{name:"{name}"}}
        end if
    end tell
    """
    run_applescript(script)
    time.sleep(0.3)


# Adds a reminder to a list thingy
def add_reminder(list_name, reminder_text):
    list_name = list_name.replace('"', '\\"')
    reminder_text = reminder_text.replace('"', '\\"')
    script = f"""
    tell application "Reminders"
        set theList to first list whose name is "{list_name}"
        make new reminder at end of reminders of theList with properties {{name:"{reminder_text}"}}
    end tell
    """
    run_applescript(script)


# input file from like python3 main.py <file>


def read_file():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="The file to read from")
    args = parser.parse_args()

    grocery_dict = {}
    current_store = None

    with open(args.file, "r") as f:
        for line in f:
            line = line.strip()
            if not line:  
                continue

            is_store_header = False
            for store, keywords in map_keyword_to_list.items():
                for keyword in keywords:
                    if re.search(keyword, line, re.IGNORECASE):
                        current_store = store
                        if store not in grocery_dict:
                            grocery_dict[store] = []
                        is_store_header = True
                        break
                if is_store_header:
                    break

            if not is_store_header and current_store:
                item = re.sub(r"^\d+\.\s*", "", line)
                if item:  
                    grocery_dict[current_store].append(item)

    return grocery_dict


grocery_dict = read_file()
for store, items in grocery_dict.items():
    print(f"Store: {store}")
    create_list(store)
    for item in items:
        print(f"Item: {item}")
        add_reminder(store, item)
