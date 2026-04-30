import json
import os
import shutil
from pathlib import Path
from organizer.logger import log

HISTORY_FILE = "logs/history.json"

def record_move(source: str, destination: str):
    """
    Record a single file move into the history file.
    """
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    
    history = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except json.JSONDecodeError:
            log.warning("History file is corrupted. Starting fresh history.")
            history = []

    history.append({"source": source, "destination": destination})

    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)


def clear_history():
    """
    Clear the history file after a successful undo or when requested.
    """
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
        log.info("History cleared.")


def undo_last_operation(dry_run: bool = False):
    """
    Read the history file and move files back to their original locations.
    """
    if not os.path.exists(HISTORY_FILE):
        log.warning("No history file found. Nothing to undo.")
        return

    try:
        with open(HISTORY_FILE, "r") as f:
            history = json.load(f)
    except json.JSONDecodeError:
        log.error("History file is corrupted. Cannot undo.")
        return

    if not history:
        log.info("History is empty. Nothing to undo.")
        return

    log.info(f"Found {len(history)} operations to undo.")

    # We iterate backwards to undo the most recent moves first
    success_count = 0
    for operation in reversed(history):
        src = operation.get("source")
        dest = operation.get("destination")

        if not src or not dest:
            continue

        # For undo, the current location is 'dest' and we want to move back to 'src'
        if not os.path.exists(dest):
            log.warning(f"File not found at destination: {dest}. Skipping.")
            continue
            
        if dry_run:
            log.info(f"[DRY-RUN] Would move {dest} back to {src}")
            success_count += 1
            continue

        try:
            # Ensure the original directory still exists
            os.makedirs(os.path.dirname(src), exist_ok=True)
            shutil.move(dest, src)
            log.info(f"Restored: {dest} -> {src}")
            success_count += 1
        except Exception as e:
            log.error(f"Failed to restore {dest} to {src}: {e}")

    if not dry_run:
        clear_history()
    
    log.info(f"Undo completed. {success_count} files processed.")
