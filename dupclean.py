#!/usr/bin/env python3
"""
dupclean - Cross-platform duplicate file finder and cleaner

Usage:
    python dupclean.py <directory> [options]
    python dupclean.py --gui

Options:
    --dry-run       Show duplicates without deleting
    --auto-delete   Automatically delete duplicates, keeping the first occurrence
    --interactive   Interactive mode to choose which duplicates to delete
    --keep-first    When auto-deleting, keep the first file found (default)
    --exclude       Exclude files matching pattern (can be used multiple times)
    --hash-algo     Hash algorithm: md5, sha1, sha256 (default: md5)
    --gui           Launch graphical user interface
"""

import os
import hashlib
import argparse
import fnmatch
from collections import defaultdict

def get_file_hash(filepath, hash_algo='md5'):
    """Compute hash of file content."""
    try:
        hash_func = getattr(hashlib, hash_algo)()
    except AttributeError:
        raise ValueError(f"Unsupported hash algorithm: {hash_algo}")
    
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except (OSError, IOError):
        return None

def find_duplicates(directory, exclude_patterns=None, hash_algo='md5', progress_callback=None):
    """Find duplicate files in directory and subdirectories."""
    file_hashes = defaultdict(list)
    exclude_patterns = exclude_patterns or []
    
    # Count total files for progress
    total_files = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            if not any(fnmatch.fnmatch(file, pattern) for pattern in exclude_patterns):
                total_files += 1
    
    processed = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            # Check exclude patterns
            if any(fnmatch.fnmatch(file, pattern) for pattern in exclude_patterns):
                continue
            filepath = os.path.join(root, file)
            file_hash = get_file_hash(filepath, hash_algo)
            if file_hash:
                file_hashes[file_hash].append(filepath)
            processed += 1
            if progress_callback:
                progress_callback(processed, total_files)
    
    # Filter only duplicates
    duplicates = {hash_val: paths for hash_val, paths in file_hashes.items() if len(paths) > 1}
    return duplicates

def launch_gui():
    """Launch the graphical user interface."""
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
    except ImportError:
        print("Error: Tkinter is not available. Please install Tkinter for GUI support.")
        return
    
    global current_duplicates, current_directory
    current_duplicates = {}
    current_directory = ""
    
    root = tk.Tk()
    root.title("dupclean - Duplicate File Cleaner")
    root.geometry("800x600")
    
    # Directory selection
    dir_frame = ttk.Frame(root)
    dir_frame.pack(pady=10, padx=10, fill=tk.X)
    
    ttk.Label(dir_frame, text="Directory:").pack(side=tk.LEFT)
    dir_entry = ttk.Entry(dir_frame)
    dir_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5,5))
    
    def browse_dir():
        dirname = filedialog.askdirectory()
        if dirname:
            dir_entry.delete(0, tk.END)
            dir_entry.insert(0, dirname)
    
    ttk.Button(dir_frame, text="Browse", command=browse_dir).pack(side=tk.RIGHT)
    
    # Options frame
    options_frame = ttk.Frame(root)
    options_frame.pack(pady=5, padx=10, fill=tk.X)
    
    dry_run_var = tk.BooleanVar()
    ttk.Checkbutton(options_frame, text="Dry Run", variable=dry_run_var).pack(side=tk.LEFT, padx=(0,10))
    
    auto_delete_var = tk.BooleanVar()
    ttk.Checkbutton(options_frame, text="Auto Delete", variable=auto_delete_var).pack(side=tk.LEFT, padx=(0,10))
    
    ttk.Label(options_frame, text="Hash Algorithm:").pack(side=tk.LEFT, padx=(10,5))
    hash_combo = ttk.Combobox(options_frame, values=['md5', 'sha1', 'sha256'], state='readonly')
    hash_combo.set('md5')
    hash_combo.pack(side=tk.LEFT)
    
    ttk.Label(options_frame, text="Exclude:").pack(side=tk.LEFT, padx=(10,5))
    exclude_entry = ttk.Entry(options_frame)
    exclude_entry.pack(side=tk.LEFT, expand=True, fill=tk.X)
    
    # Scan button
    def scan():
        directory = dir_entry.get()
        if not os.path.isdir(directory):
            messagebox.showerror("Error", "Invalid directory")
            return
        
        exclude_patterns = [p.strip() for p in exclude_entry.get().split(',') if p.strip()]
        hash_algo = hash_combo.get()
        
        results_text.delete(1.0, tk.END)
        results_text.insert(tk.END, f"Scanning {directory}...\n")
        progress_var.set(0)
        root.update()
        
        def update_progress(current, total):
            progress_var.set((current / total) * 100)
            root.update_idletasks()
        
        duplicates = find_duplicates(directory, exclude_patterns, hash_algo, update_progress)
        current_duplicates = duplicates
        current_directory = directory
        export_button.config(state=tk.NORMAL)
        
        if not duplicates:
            results_text.insert(tk.END, "No duplicate files found.\n")
            return
        
        total_duplicates = sum(len(paths) - 1 for paths in duplicates.values())
        total_space = 0
        
        results_text.insert(tk.END, f"\nFound {len(duplicates)} groups of duplicates ({total_duplicates} files):\n\n")
        
        for hash_val, paths in duplicates.items():
            results_text.insert(tk.END, f"Duplicate group (hash: {hash_val[:8]}...):\n")
            for i, path in enumerate(paths):
                size = os.path.getsize(path)
                results_text.insert(tk.END, f"  [{i}] {path} ({size} bytes)\n")
                if i > 0:
                    total_space += size
        
        results_text.insert(tk.END, f"\nTotal reclaimable space: {total_space} bytes ({total_space / (1024*1024):.2f} MB)\n")
        
        if dry_run_var.get():
            results_text.insert(tk.END, "Dry run mode - no files deleted.\n")
        elif auto_delete_var.get():
            if messagebox.askyesno("Confirm", f"Delete {total_duplicates} duplicate files?"):
                deleted_count = 0
                for paths in duplicates.values():
                    for i, path in enumerate(paths):
                        if i != 0:  # Keep first
                            try:
                                os.remove(path)
                                results_text.insert(tk.END, f"Deleted: {path}\n")
                                deleted_count += 1
                            except OSError as e:
                                results_text.insert(tk.END, f"Error deleting {path}: {e}\n")
                results_text.insert(tk.END, f"\nDeleted {deleted_count} duplicate files.\n")
    
    # Progress bar
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(root, variable=progress_var, maximum=100)
    progress_bar.pack(pady=5, padx=10, fill=tk.X)
    
    button_frame = ttk.Frame(root)
    button_frame.pack(pady=10)
    
    ttk.Button(button_frame, text="Scan for Duplicates", command=scan).pack(side=tk.LEFT, padx=(0,10))
    
    def export_results():
        if not current_duplicates:
            messagebox.showinfo("Info", "No results to export")
            return
        filename = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if filename:
            with open(filename, 'w') as f:
                f.write(f"Duplicate scan results for {current_directory}\n\n")
                for hash_val, paths in current_duplicates.items():
                    f.write(f"Duplicate group (hash: {hash_val}):\n")
                    for path in paths:
                        f.write(f"  {path}\n")
                    f.write("\n")
            messagebox.showinfo("Success", f"Results exported to {filename}")
    
    export_button = ttk.Button(button_frame, text="Export Results", command=export_results, state=tk.DISABLED)
    export_button.pack(side=tk.LEFT)
    
    # Results
    results_frame = ttk.Frame(root)
    results_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
    
    scrollbar = ttk.Scrollbar(results_frame)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    results_text = tk.Text(results_frame, yscrollcommand=scrollbar.set)
    results_text.pack(fill=tk.BOTH, expand=True)
    scrollbar.config(command=results_text.yview)
    
    root.mainloop()

def main():
    parser = argparse.ArgumentParser(description="Find and clean duplicate files")
    parser.add_argument("directory", nargs='?', help="Directory to scan for duplicates")
    parser.add_argument("--dry-run", action="store_true", help="Show duplicates without deleting")
    parser.add_argument("--auto-delete", action="store_true", help="Automatically delete duplicates")
    parser.add_argument("--keep-first", action="store_true", help="Keep first occurrence (default)")
    parser.add_argument("--exclude", action="append", help="Exclude files matching pattern (can be used multiple times)")
    parser.add_argument("--hash-algo", choices=['md5', 'sha1', 'sha256'], default='md5', help="Hash algorithm to use (default: md5)")
    parser.add_argument("--gui", action="store_true", help="Launch graphical user interface")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode for choosing which duplicates to delete")
    
    args = parser.parse_args()
    
    if args.gui:
        launch_gui()
        return
    
    if not os.path.isdir(args.directory):
        print(f"Error: {args.directory} is not a valid directory")
        return
    
    print(f"Scanning {args.directory} for duplicate files...")
    duplicates = find_duplicates(args.directory, args.exclude, args.hash_algo)
    
    if not duplicates:
        print("No duplicate files found.")
        return
    
    total_duplicates = sum(len(paths) - 1 for paths in duplicates.values())
    total_space = 0
    
    print(f"\nFound {len(duplicates)} groups of duplicates ({total_duplicates} files):")
    
    for hash_val, paths in duplicates.items():
        print(f"\nDuplicate group (hash: {hash_val[:8]}...):")
        for i, path in enumerate(paths):
            size = os.path.getsize(path)
            print(f"  [{i}] {path} ({size} bytes)")
            if i > 0:  # Don't count the first one as reclaimable
                total_space += size
    
    print(f"\nTotal reclaimable space: {total_space} bytes ({total_space / (1024*1024):.2f} MB)")
    
    if args.dry_run:
        print("Dry run mode - no files deleted.")
        return
    
    if args.interactive:
        deleted_count = 0
        for hash_val, paths in duplicates.items():
            print(f"\nDuplicate group (hash: {hash_val[:8]}...):")
            for i, path in enumerate(paths):
                size = os.path.getsize(path)
                print(f"  [{i}] {path} ({size} bytes)")
            keep = input("Enter indices to keep (comma-separated, default 0): ").strip()
            if not keep:
                keep_indices = [0]
            else:
                keep_indices = [int(x.strip()) for x in keep.split(',') if x.strip().isdigit()]
            for i, path in enumerate(paths):
                if i not in keep_indices:
                    try:
                        os.remove(path)
                        print(f"Deleted: {path}")
                        deleted_count += 1
                    except OSError as e:
                        print(f"Error deleting {path}: {e}")
        print(f"\nDeleted {deleted_count} duplicate files.")
    elif args.auto_delete:
        keep_index = 0 if args.keep_first else int(input("Enter index of file to keep (default 0): ") or 0)
        deleted_count = 0
        for paths in duplicates.values():
            for i, path in enumerate(paths):
                if i != keep_index:
                    try:
                        os.remove(path)
                        print(f"Deleted: {path}")
                        deleted_count += 1
                    except OSError as e:
                        print(f"Error deleting {path}: {e}")
        print(f"\nDeleted {deleted_count} duplicate files.")
    else:
        print("Use --auto-delete or --interactive to remove duplicates.")

if __name__ == "__main__":
    main()