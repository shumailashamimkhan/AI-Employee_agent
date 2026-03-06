#!/usr/bin/env python3
"""
File System Watcher for AI Employee

Monitors a designated drop folder and moves new files to the /Needs_Action folder
for processing by Claude Code. This satisfies the Bronze tier requirement for
a working Watcher script.
"""

import time
import logging
import shutil
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import argparse
import sys
from datetime import datetime


class DropFolderHandler(FileSystemEventHandler):
    """Handles file system events in the monitored directory."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.logger = logging.getLogger(self.__class__.__name__)

        # Create necessary directories if they don't exist
        self.needs_action.mkdir(exist_ok=True)
        self.inbox.mkdir(exist_ok=True)

    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Skip temporary files and hidden files
        if source.name.startswith('.') or source.suffix in ['.tmp', '.swp', '~']:
            return

        self.logger.info(f"New file detected: {source}")

        # Determine destination based on file type
        if source.suffix.lower() in ['.txt', '.md', '.pdf', '.doc', '.docx']:
            # Create a markdown note about the file
            self.create_file_note(source)
        else:
            # Copy file to inbox and create a note
            self.move_file_to_inbox(source)

    def on_moved(self, event):
        """Handle file move events."""
        if hasattr(event, 'dest_path'):
            dest_path = Path(event.dest_path)
            if not dest_path.is_dir() and not dest_path.name.startswith('.'):
                self.logger.info(f"File moved to: {dest_path}")

    def create_file_note(self, source: Path):
        """Create a markdown note about the dropped file."""
        # Copy file to Inbox
        inbox_file = self.inbox / source.name
        shutil.copy2(source, inbox_file)

        # Create a note in Needs_Action
        note_name = f"FILE_{source.stem}_{int(time.time())}.md"
        note_path = self.needs_action / note_name

        content = f"""---
type: file_drop
original_name: {source.name}
size: {source.stat().st_size}
created: {datetime.now().isoformat()}
status: pending
priority: medium
---

# New File Received

A new file has been received in the drop folder:

**File:** {source.name}
**Size:** {source.stat().st_size} bytes
**Location:** {inbox_file}

## Suggested Actions
- [ ] Review file content
- [ ] Determine appropriate action
- [ ] Process or archive as needed

## File Preview
```
{self._get_file_preview(source)}
```

## Next Steps
Move this file to the appropriate folder or process as needed.
"""

        note_path.write_text(content)
        self.logger.info(f"Created file note: {note_path}")

        # Update dashboard
        self._update_dashboard(f"New file received: {source.name}")

    def move_file_to_inbox(self, source: Path):
        """Move file to inbox and create a note."""
        # Copy file to Inbox
        inbox_file = self.inbox / source.name
        shutil.copy2(source, inbox_file)

        # Create a note in Needs_Action
        note_name = f"FILE_{source.stem}_{int(time.time())}.md"
        note_path = self.needs_action / note_name

        content = f"""---
type: file_received
original_name: {source.name}
size: {source.stat().st_size}
created: {datetime.now().isoformat()}
status: pending
priority: medium
---

# File Received

A new file has been received:

**Original Name:** {source.name}
**Size:** {source.stat().st_size} bytes
**Copied to:** {inbox_file}

## Actions Needed
- [ ] Review the file
- [ ] Determine if action is required
- [ ] Process appropriately

## Next Steps
Decide how to handle this file based on content and business rules.
"""

        note_path.write_text(content)
        self.logger.info(f"Created file note: {note_path}")

        # Update dashboard
        self._update_dashboard(f"File received: {source.name}")

    def _get_file_preview(self, file_path: Path, max_lines=10):
        """Get a preview of the file content."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        lines.append("... (truncated)")
                        break
                    lines.append(line.rstrip())
                return '\n'.join(lines)
        except Exception:
            return "[Could not read file content]"

    def _update_dashboard(self, message: str):
        """Update the dashboard with the latest activity."""
        try:
            dashboard_path = self.vault_path / "Dashboard.md"
            if dashboard_path.exists():
                content = dashboard_path.read_text()

                # Insert the new activity after "Recent Activity"
                lines = content.split('\n')
                new_lines = []

                for line in lines:
                    new_lines.append(line)
                    if line.strip() == "## Recent Activity":
                        new_lines.append(f"- [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")

                dashboard_path.write_text('\n'.join(new_lines))
        except Exception as e:
            self.logger.error(f"Failed to update dashboard: {e}")


def main():
    parser = argparse.ArgumentParser(description="File System Watcher for AI Employee")
    parser.add_argument("--vault-path", default="vault", help="Path to the Obsidian vault")
    parser.add_argument("--watch-folder", default="Drop_Folder", help="Folder to watch for new files")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    # Set up logging
    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger = logging.getLogger(__name__)

    # Convert vault path to absolute path
    vault_path = Path(args.vault_path).resolve()
    watch_folder = vault_path / args.watch_folder

    # Create the watch folder if it doesn't exist
    watch_folder.mkdir(exist_ok=True)

    logger.info(f"Starting file system watcher...")
    logger.info(f"Watching: {watch_folder}")
    logger.info(f"Vault: {vault_path}")

    # Create event handler and observer
    event_handler = DropFolderHandler(vault_path)
    observer = Observer()
    observer.schedule(event_handler, str(watch_folder), recursive=False)

    # Start the observer
    observer.start()

    logger.info("File system watcher started. Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping file system watcher...")
        observer.stop()

    observer.join()
    logger.info("File system watcher stopped.")


if __name__ == "__main__":
    main()