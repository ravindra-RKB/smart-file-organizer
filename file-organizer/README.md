# Smart CLI File Organizer

A clean, modular, production-quality Python command-line tool designed to automatically sort your messy directories, locate duplicate files, and keep a reliable history of all changes.

## Features

- **Rule-Based File Organization**: Sort files automatically based on extensions or minimum sizes.
- **Duplicate Detection**: Safely identify matching files using SHA-256 hashing.
- **Dry-Run Mode**: Preview what files will be moved before actually altering your directory structure.
- **Undo Functionality**: Maintain a persistent history and revert the last organization run instantly.
- **Smart Renaming**: Prevent conflicts by renaming files cleanly to `folder_YYYYMMDD_sequence.ext`.
- **Ignore Rules**: Specify exact extensions that the sorter should skip entirely.
- **Watch Mode**: Run the tool continuously in the background to seamlessly organize files the moment they enter a folder.
- **Logging System**: A rich, beautifully formatted terminal output and a robust `app.log` persistent file.

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repository-url>
   cd file-organizer
   ```

2. **Install requirements**:
   We recommend installing in a virtual environment. The only external dependency is `rich` for formatted CLI outputs!
   ```bash
   pip install -r requirements.txt
   ```

## Configuration (rules.json)

The core brain of the organizer is the `config/rules.json` file. 

```json
{
  "rules": [
    {"extension": ".pdf", "destination": "Documents/PDFs"},
    {"min_size_mb": 100, "destination": "LargeFiles"}
  ],
  "ignore": [".exe", ".sys", ".tmp"]
}
```
- **`extension`**: The file extension to target.
- **`min_size_mb`**: Will match any file larger than this size, regardless of extension.
- **`destination`**: The relative target directory where the matched files will be sent.
- **`ignore`**: A simple array of extensions that the system will completely bypass.

## Usage 

### 1. Organize Files
Organize files in `./test` according to your rules configuration:
```bash
python main.py organize --path ./test
```

**Advanced Organization options:**
```bash
# Preview what would happen without actually modifying files, and project how files would be renamed
python main.py organize --path ./test --dry-run --rename

# Constantly watch the directory for new files
python main.py organize --path ./test --watch
```

### 2. Detect Duplicates
Scan your directory to find identical duplicate files:
```bash
# Print duplicates to the console
python main.py duplicates --path ./test

# Move duplicates out of the way into a /Duplicates folder
python main.py duplicates --path ./test --action move
```

### 3. Undo
Made a mistake? Easily restore the files to their original directories:
```bash
python main.py undo
```

## Project Structure

```text
file-organizer/
├── main.py                 # The central CLI entrypoint handling arguments
├── organizer/              # The core modular logic
│   ├── sorter.py           # Evaluates rules, moves files, handles Watch Mode
│   ├── rules.py            # Parses and deeply validates JSON configurations
│   ├── duplicates.py       # Handles SHA-256 hashing and duplicate detection
│   ├── logger.py           # Manages Rich CLI output and persistent logging
│   └── undo.py             # Stores operation history and reverts moves
├── config/
│   └── rules.json          # Main configuration file
├── logs/                   # (Generated automatically) Holds app.log and history.json
├── requirements.txt        # Python dependencies
└── README.md
```

## Sample Testing Instructions

To test this safely without using your real files, create a mock `test` folder:

1. Create a `test` folder in the root directory.
2. Inside `test`, create a few empty dummy files like `document.pdf`, `image.jpg`, and an ignored file like `app.exe`.
3. Run `python main.py organize --path ./test --dry-run` to see the expected behavior!
