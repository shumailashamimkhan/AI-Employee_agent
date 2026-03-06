#!/usr/bin/env python3
"""
Orchestrator for AI Employee

Manages the overall AI Employee system, coordinating between
watchers, Claude Code, and various system components.
"""

import time
import logging
import subprocess
import threading
from pathlib import Path
from datetime import datetime
import os
import signal
import sys


class AI_Employee_Orchestrator:
    """Main orchestrator for the AI Employee system."""

    def __init__(self, vault_path: str = "vault"):
        self.vault_path = Path(vault_path).resolve()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.running = False

        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Create required directories
        dirs = ['Inbox', 'Needs_Action', 'Done', 'Plans', 'Pending_Approval', 'Approved', 'Rejected', 'Logs']
        for dir_name in dirs:
            (self.vault_path / dir_name).mkdir(exist_ok=True)

    def start_watchers(self):
        """Start all watcher processes."""
        self.logger.info("Starting watchers...")

        # Start file system watcher in a separate thread
        self.fs_watcher_thread = threading.Thread(target=self.run_filesystem_watcher, daemon=True)
        self.fs_watcher_thread.start()

        self.logger.info("Watchers started")

    def run_filesystem_watcher(self):
        """Run the file system watcher."""
        # This would normally run the filesystem_watcher.py script
        # For now, we'll just simulate it's running
        self.logger.info("File system watcher running...")
        while self.running:
            time.sleep(1)

    def check_needs_action(self):
        """Check for files in Needs_Action folder and process them."""
        needs_action_dir = self.vault_path / "Needs_Action"
        files = list(needs_action_dir.glob("*.md"))

        if files:
            self.logger.info(f"Found {len(files)} files in Needs_Action to process")
            for file_path in files:
                self.logger.info(f"Processing: {file_path.name}")
                # In a real implementation, this would trigger Claude Code
                # to process the file

                # Update dashboard
                self.update_dashboard(f"Started processing: {file_path.name}")

                # Simulate processing time
                time.sleep(2)

                # Move to Done folder after processing
                done_path = self.vault_path / "Done" / file_path.name
                file_path.rename(done_path)

                self.update_dashboard(f"Completed: {file_path.name}")
                self.logger.info(f"Moved {file_path.name} to Done folder")

    def update_dashboard(self, message: str):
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
                        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        new_lines.append(f"- [{timestamp}] {message}")

                dashboard_path.write_text('\n'.join(new_lines))
        except Exception as e:
            self.logger.error(f"Failed to update dashboard: {e}")

    def run(self):
        """Main run loop for the orchestrator."""
        self.logger.info("Starting AI Employee Orchestrator")
        self.running = True

        # Update dashboard with system startup
        self.update_dashboard("AI Employee system started")

        # Start watchers
        self.start_watchers()

        self.logger.info("Orchestrator is running. Press Ctrl+C to stop.")

        try:
            while self.running:
                # Check for files that need processing
                self.check_needs_action()

                # Sleep briefly before next iteration
                time.sleep(5)
        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal")
        finally:
            self.shutdown()

    def shutdown(self):
        """Clean shutdown of the orchestrator."""
        self.logger.info("Shutting down AI Employee Orchestrator")
        self.running = False

        # Update dashboard
        self.update_dashboard("AI Employee system stopped")

        self.logger.info("Orchestrator shutdown complete")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="AI Employee Orchestrator")
    parser.add_argument("--vault-path", default="vault", help="Path to the Obsidian vault")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    orchestrator = AI_Employee_Orchestrator(args.vault_path)
    orchestrator.run()


if __name__ == "__main__":
    main()