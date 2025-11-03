# dupclean

A cross-platform command-line tool for finding and cleaning duplicate files. Helps reclaim disk space by identifying files with identical content.

## Features

- Fast duplicate detection using MD5, SHA1, or SHA256 hashing
- Cross-platform (Linux, Windows, macOS)
- Simple, clean graphical user interface (GUI) with progress bar
- Command-line interface (CLI) for scripting
- Safe operation with dry-run mode
- Automatic, interactive, or manual duplicate removal
- Exclude files by pattern matching
- Export results to file (GUI)
- Shows potential space savings with real-time progress

## Installation

### Option 1: Direct download
1. Ensure Python 3.6+ is installed
2. Download `dupclean.py`
3. Make it executable: `chmod +x dupclean.py`

### Option 2: Install via pip
```bash
pip install .
```
This will install `dupclean` as a command-line tool.

**GUI Requirements:** For graphical interface, ensure Tkinter is installed (usually included with Python, but may require `python3-tk` on Linux).

## Usage

```bash
# Scan directory for duplicates (dry run)
python dupclean.py /path/to/directory

# Show duplicates without deleting
python dupclean.py /path/to/directory --dry-run

# Automatically delete duplicates, keeping first occurrence
python dupclean.py /path/to/directory --auto-delete

# Use SHA256 for more secure hashing
python dupclean.py /path/to/directory --hash-algo sha256

# Exclude certain file types
python dupclean.py /path/to/directory --exclude "*.log" --exclude "*.tmp"

# Interactive deletion mode
python dupclean.py /path/to/directory --interactive

# Launch graphical user interface
python dupclean.py --gui
```

## Examples

```bash
# Scan home directory
./dupclean.py ~/Documents

# Clean duplicates in Downloads folder automatically
./dupclean.py ~/Downloads --auto-delete

# Interactive mode: choose which files to keep
./dupclean.py ~/Pictures --interactive
```

## Safety

- Always review duplicates before deletion
- Use `--dry-run` first to see what would be deleted
- Use `--interactive` for fine-grained control over deletions
- The tool keeps the first occurrence by default in auto mode
- No files are deleted without explicit flags
- GUI shows confirmation dialogs before deletion

## License

MIT License