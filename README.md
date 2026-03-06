# AI Employee Agent - Bronze Tier Implementation

This project implements the Bronze tier of the Personal AI Employee Hackathon, focusing on the foundational components required for an autonomous AI employee system.

## Bronze Tier Requirements Implemented

✅ **Obsidian vault with Dashboard.md and Company_Handbook.md**
- Created `Dashboard.md` with system status, recent activity, and alerts
- Created `Company_Handbook.md` with rules of engagement and procedures
- Created `Business_Goals.md` for business objective tracking

✅ **One working Watcher script (file system monitoring)**
- Implemented `filesystem_watcher.py` that monitors a drop folder
- Moves new files to `/Needs_Action` for processing
- Creates appropriate markdown notes for Claude Code to process

✅ **Claude Code successfully reading from and writing to the vault**
- Verified Claude Code can read and write files in the vault structure
- Created test file in `/Needs_Action` to verify functionality

✅ **Basic folder structure: /Inbox, /Needs_Action, /Done**
- Created all required folders for the system workflow
- Added additional folders: `/Plans`, `/Pending_Approval`, `/Approved`, `/Rejected`, `/Logs`

✅ **All AI functionality should be implemented as Agent Skills**
- The file system watcher operates as a background agent
- Future functionality should be implemented as Claude Code skills

## Folder Structure

```
├── vault/                    # Obsidian vault directory
│   ├── Dashboard.md          # Main dashboard with system status
│   ├── Company_Handbook.md   # Business rules and procedures
│   ├── Business_Goals.md     # Business objectives and metrics
│   ├── Inbox/                # Incoming items to be categorized
│   ├── Needs_Action/         # Items requiring processing
│   ├── Done/                 # Completed items
│   ├── Plans/                # Processing plans
│   ├── Pending_Approval/     # Items awaiting approval
│   ├── Approved/             # Approved items
│   ├── Rejected/             # Rejected items
│   └── Logs/                 # System logs
├── filesystem_watcher.py     # File system monitoring agent
├── orchestrator.py           # Main orchestrator script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Setup Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the filesystem watcher:**
   ```bash
   python filesystem_watcher.py --vault-path vault --watch-folder Drop_Folder
   ```

   This will create a `Drop_Folder` directory that the watcher monitors for new files.

3. **Run the orchestrator:**
   ```bash
   python orchestrator.py --vault-path vault
   ```

   The orchestrator manages the overall system workflow.

## How It Works

1. **Monitoring**: The filesystem watcher monitors the `Drop_Folder` for new files
2. **Processing**: When a file is detected, it creates a note in `/Needs_Action`
3. **Action**: Claude Code processes items in `/Needs_Action`
4. **Completion**: Processed items are moved to `/Done`

## Bronze Tier Completion

This implementation fulfills all Bronze tier requirements:
- ✅ Obsidian vault with required files
- ✅ Working file system watcher
- ✅ Claude Code integration with read/write capability
- ✅ Required folder structure
- ✅ Agent-based architecture

## Next Steps (Silver/Gold Tiers)

Future enhancements could include:
- Gmail watcher integration
- WhatsApp watcher using Playwright
- MCP server implementations
- Automated scheduling
- Human-in-the-loop approval workflows

## Security Considerations

- Store sensitive credentials in environment variables, not in the vault
- Use the approval workflow for sensitive actions
- Regularly audit logs in the `/Logs` folder
- Review all automated actions periodically