import os
import hashlib
import shutil
from collections import defaultdict
from organizer.logger import log

def hash_file(filepath: str, chunk_size: int = 8192) -> str:
    """
    Computes the SHA256 hash of a file.
    """
    hasher = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
        return hasher.hexdigest()
    except PermissionError:
        log.error(f"Permission denied hashing file {filepath} (Might be in use).")
        return None
    except Exception as e:
        log.error(f"Error hashing file {filepath}: {e}")
        return None

def find_and_handle_duplicates(target_dir: str, action: str = "print", dry_run: bool = False) -> dict:
    """
    Finds duplicate files in the target directory using SHA256 hashing.
    action can be "print" or "move" (moves duplicates to a /Duplicates subfolder).
    
    Returns:
        dict: Statistics of the operation (scanned, duplicates_found, moved, errors).
    """
    stats = {"scanned": 0, "duplicates_found": 0, "moved": 0, "errors": 0}

    if not os.path.exists(target_dir):
        log.error(f"Target directory does not exist: {target_dir}")
        return stats

    log.info(f"Scanning for duplicates in {target_dir}")
    if dry_run:
        log.info("DRY RUN MODE ENABLED. No files will actually be moved.")

    hashes = defaultdict(list)
    
    for root, _, files in os.walk(target_dir):
        for filename in files:
            filepath = os.path.join(root, filename)
            
            # Skip checking inside the Duplicates folder
            if "Duplicates" in filepath.split(os.sep):
                continue
                
            stats["scanned"] += 1
            file_hash = hash_file(filepath)
            if file_hash:
                hashes[file_hash].append(filepath)

    duplicates_folder = os.path.join(target_dir, "Duplicates")

    for file_hash, file_paths in hashes.items():
        if len(file_paths) > 1:
            original = file_paths[0]
            dupes = file_paths[1:]
            
            log.info(f"Found duplicates for {original}:")
            for d in dupes:
                log.info(f"  - {d}")
                stats["duplicates_found"] += 1
                
                if action == "move":
                    if dry_run:
                        log.info(f"[DRY-RUN] Would move duplicate {d} to {duplicates_folder}")
                        stats["moved"] += 1
                    else:
                        try:
                            os.makedirs(duplicates_folder, exist_ok=True)
                            dest_path = os.path.join(duplicates_folder, os.path.basename(d))
                            
                            counter = 1
                            final_dest_path = dest_path
                            while os.path.exists(final_dest_path):
                                name, ext = os.path.splitext(os.path.basename(d))
                                final_dest_path = os.path.join(duplicates_folder, f"{name}_{counter}{ext}")
                                counter += 1
                                
                            shutil.move(d, final_dest_path)
                            log.info(f"Moved duplicate to: {final_dest_path}")
                            stats["moved"] += 1
                        except OSError as e:
                            log.error(f"Error moving duplicate {d}: {e}")
                            stats["errors"] += 1

    if stats["duplicates_found"] == 0:
        log.info("No duplicate files found.")
    else:
        log.info(f"Total duplicate files found: {stats['duplicates_found']}")
        
    return stats
