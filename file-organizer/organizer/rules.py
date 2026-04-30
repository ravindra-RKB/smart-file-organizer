import json
import os
import mimetypes
from typing import Tuple, List, Dict, Optional
from organizer.logger import log

def load_rules(config_path: str) -> Tuple[List[Dict], List[str]]:
    """
    Load and validate sorting rules and ignore list from a JSON config file.
    
    Expected format:
    {
      "rules": [
        {"extension": ".pdf", "destination": "Documents/PDFs"},
        {"min_size_mb": 100, "destination": "LargeFiles"}
      ],
      "ignore": [".exe", ".sys", ".tmp"]
    }

    Returns:
        tuple: (list of rules dictionaries, list of extensions to ignore)
    """
    if not os.path.exists(config_path):
        log.error(f"Config file not found: {config_path}")
        return [], []

    try:
        with open(config_path, "r") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        log.error(f"Invalid JSON format in {config_path}: {e}")
        return [], []
    except PermissionError:
        log.error(f"Permission denied while reading {config_path}.")
        return [], []

    # Config Validation
    if not isinstance(config, dict):
        log.error("Config JSON must be a dictionary at the root.")
        return [], []

    rules = config.get("rules", [])
    ignore = config.get("ignore", [])

    if not isinstance(rules, list):
        log.error("'rules' key must contain a list of rule dictionaries.")
        rules = []
        
    if not isinstance(ignore, list):
        log.warning("'ignore' key must be a list of strings. Ignoring.")
        ignore = []

    valid_rules = []
    for idx, rule in enumerate(rules):
        if not isinstance(rule, dict):
            log.warning(f"Rule at index {idx} is not a dictionary. Skipping.")
            continue
            
        if "destination" not in rule or not isinstance(rule["destination"], str):
            log.warning(f"Rule at index {idx} is missing a valid 'destination' string. Skipping.")
            continue
        
        # Validating rule conditions
        if "extension" not in rule and "min_size_mb" not in rule:
            log.warning(f"Rule at index {idx} must have 'extension' or 'min_size_mb'. Skipping.")
            continue
            
        valid_rules.append(rule)

    # Normalize ignore extensions (ensure they start with a dot and are lowercase)
    normalized_ignore = []
    for ext in ignore:
        if isinstance(ext, str):
            ext = ext.lower()
            if not ext.startswith("."):
                ext = "." + ext
            normalized_ignore.append(ext)

    log.info(f"Loaded {len(valid_rules)} valid rules and {len(normalized_ignore)} ignore rules from {config_path}.")
    return valid_rules, normalized_ignore

def match_file_to_rule(filepath: str, rules: list, target_dir: str) -> Optional[str]:
    """
    Evaluates a file against a list of rules sequentially.
    Uses mimetypes standard library to guess file type if the extension is empty.
    
    Returns the absolute path to the destination folder if a match is found,
    otherwise returns None.
    """
    try:
        file_stat = os.stat(filepath)
        file_size_mb = file_stat.st_size / (1024 * 1024)
    except Exception as e:
        log.error(f"Could not read file stats for {filepath}: {e}")
        return None

    _, ext = os.path.splitext(filepath)
    ext = ext.lower()

    # Improved file type detection: if no extension, try to guess it based on content type mapping
    if not ext:
        # mimetypes.guess_type relies heavily on extension, but if none exists,
        # it might not yield much, but we can attempt basic mapping or default logic.
        mime_type, _ = mimetypes.guess_type(filepath)
        if mime_type:
            # Guess the primary extension for this mime type
            guessed_ext = mimetypes.guess_extension(mime_type)
            if guessed_ext:
                ext = guessed_ext.lower()
                log.info(f"Guessed missing extension for {os.path.basename(filepath)} -> {ext}")

    for rule in rules:
        dest = os.path.join(target_dir, rule["destination"])
        
        # Check size rule first (can override extension rules if placed first in config)
        if "min_size_mb" in rule:
            if file_size_mb >= rule["min_size_mb"]:
                return dest
                
        # Check extension rule
        if "extension" in rule:
            rule_ext = rule["extension"].lower()
            if not rule_ext.startswith("."):
                rule_ext = "." + rule_ext
                
            if ext == rule_ext:
                return dest

    return None
