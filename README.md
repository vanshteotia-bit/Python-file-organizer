# File Organizer

A simple Python automation tool that scans a folder (e.g. your Downloads
folder) and automatically sorts every file into category subfolders —
`Images/`, `Documents/`, `Videos/`, `Audio/`, `Archives/`, `Code/`,
`Installers/`, and `Other/` — based on file extension.

## Features

- Sorts files automatically based on a configurable extension map (`config.json`)
- `--dry-run` mode to preview changes before anything is moved
- Avoids overwriting files — automatically renames duplicates (`file (1).pdf`)
- Logs every action to both the console and `organizer.log`
- No external dependencies — pure Python standard library

## Project Structure

```
file-organizer/
├── main.py           # CLI entry point
├── organizer.py       # Core logic (scanning, moving, logging)
├── config.json        # Extension -> folder mapping (easy to customize)
├── requirements.txt    # No external deps, kept for convention
├── .gitignore
└── README.md
```

## Requirements

- Python 3.8 or newer (no external packages needed)

## Usage

Organize the current folder:
```bash
python3 main.py
```

Organize a specific folder:
```bash
python3 main.py ~/Downloads
```

Preview what would happen without moving anything:
```bash
python3 main.py ~/Downloads --dry-run
```

Use a custom config file:
```bash
python3 main.py ~/Downloads --config my_config.json
```

## Customizing categories

Edit `config.json` to add, remove, or change file categories:

```json
{
  "Images": [".jpg", ".jpeg", ".png"],
  "Documents": [".pdf", ".docx"]
}
```

Any extension not listed in the config gets moved into an `Other/` folder.

## How it works

1. `main.py` parses CLI arguments (folder path, dry-run flag, config path).
2. `organizer.py` loads the extension map from `config.json`.
3. It scans the target folder (top-level only, not subfolders).
4. Each file is matched to a category based on its extension.
5. Files are moved into a subfolder named after that category, with
   duplicate-name protection.
6. A summary of what was moved is printed to the console.

## License

MIT License — feel free to use and modify.
