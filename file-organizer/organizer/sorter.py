import os
import shutil
import time
from datetime import datetime
from organizer.logger import log
from organizer.rules import load_rules, match_file_to_rule
from organizer.undo import record_move

def generate_smart_name(dest_dir: str, original_filename: str) -> str:
    """
    Generates a smart name in the format: [dest_folder]_[YYYYMMDD]_[sequence].[ext]
    Ensures no filename collisions.
    """
    folder_name = os.path.basename(dest_dir).lower()
    _, ext = os.path.splitext(original_filename)
    date_str = datetime.now().strftime("%Y%m%d")
    
    counter = 1
    while True:
        # e.g. image_20260501_001.jpg
        new_name = f"{folder_name}_{date_str}_{counter:03d}{ext}"
        final_dest_path = os.path.join(dest_dir, new_name)
        if not os.path.exists(final_dest_path):
            return final_dest_path
        counter += 1

def organize_files(target_dir: str, config_path: str, dry_run: bool = False, rename: bool = False) -> dict:
    """
    Scans the target directory, applies rules to each file, and moves them.
    Records successful moves for undo functionality.
    
    Returns:
        dict: Statistics of the operation (scanned, moved, errors).
    """
    stats = {"scanned": 0, "moved": 0, "errors": 0}

    if not os.path.exists(target_dir):
        log.error(f"Target directory does not exist: {target_dir}")
        return stats
        
    if not os.path.isdir(target_dir):
        log.error(f"Target path is not a directory: {target_dir}")
        return stats

    rules, ignore_list = load_rules(config_path)
    if not rules:
        log.warning("No valid rules found. Aborting organization.")
        return stats

    log.info(f"Starting organization in {target_dir}")
    if dry_run:
        log.info("DRY RUN MODE ENABLED. No files will actually be moved.")

    try:
        entries = os.listdir(target_dir)
    except PermissionError:
        log.error(f"Permission denied to read directory: {target_dir}")
        stats["errors"] += 1
        return stats

    for entry in entries:
        source_path = os.path.join(target_dir, entry)
        
        # Only process files, skip directories
        if not os.path.isfile(source_path):
            continue
            
        stats["scanned"] += 1

        # Check Ignore List
        _, ext = os.path.splitext(entry)
        if ext.lower() in ignore_list:
            log.info(f"Skipping ignored file: {entry}")
            continue

        dest_dir = match_file_to_rule(source_path, rules, target_dir)
        if not dest_dir:
            continue

        dest_path = os.path.join(dest_dir, entry)

        # Handle filename collisions (if file already in correct place)
        if os.path.exists(dest_path) and os.path.samefile(source_path, dest_path):
            continue 

        if rename:
            final_dest_path = generate_smart_name(dest_dir, entry)
        else:
            final_dest_path = dest_path
            # Handle collision by appending a number if the file already exists in dest
            counter = 1
            while os.path.exists(final_dest_path):
                name, ext = os.path.splitext(entry)
                final_dest_path = os.path.join(dest_dir, f"{name}_{counter}{ext}")
                counter += 1

        if dry_run:
            log.info(f"[DRY-RUN] Would move: {entry} -> {final_dest_path}")
            stats["moved"] += 1
            continue

        try:
            # Create destination folder if not present
            os.makedirs(dest_dir, exist_ok=True)
            shutil.move(source_path, final_dest_path)
            record_move(source_path, final_dest_path)
            log.info(f"Moved: {entry} -> {final_dest_path}")
            stats["moved"] += 1
        except PermissionError:
            log.error(f"Permission denied moving {entry} (File might be in use).")
            stats["errors"] += 1
        except OSError as e:
            log.error(f"OS Error moving {entry}: {e}")
            stats["errors"] += 1
        except Exception as e:
            log.error(f"Unexpected error moving {entry}: {e}")
            stats["errors"] += 1

    log.info(f"Organization complete. Moved: {stats['moved']}, Errors: {stats['errors']}.")
    return stats

def watch_directory(target_dir: str, config_path: str, rename: bool = False, poll_interval: int = 5):
    """
    Continuously monitors a directory and organizes new files.
    """
    log.info(f"Starting WATCH MODE on {target_dir}. Polling every {poll_interval} seconds...")
    log.info("Press Ctrl+C to stop.")
    
    try:
        while True:
            # We don't want to spam the console with logs if nothing is happening,
            # so we could silence the main logs or just let it run. 
            # We'll just run organize_files. If it moves things, it will log them.
            organize_files(target_dir, config_path, dry_run=False, rename=rename)
            time.sleep(poll_interval)
    except KeyboardInterrupt:
        log.info("Watch mode stopped by user.")
