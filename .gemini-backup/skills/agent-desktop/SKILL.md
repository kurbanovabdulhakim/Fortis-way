---
name: agent-desktop
description: Vercel Labs Agent-Desktop CLI tool for computer-use and native GUI automation via OS accessibility trees.
---

# Agent Desktop (Computer Use via Accessibility Tree)

Tool developed by Vercel Labs to control desktop applications directly via Windows UI Automation rather than unreliable pixel screenshots.

Binary location: `C:\Users\user\Tools\agent-desktop\agent-desktop.exe`

### Common Commands:
- `agent-desktop snapshot`: Inspect current window and return structured JSON UI tree with `@ref` IDs.
- `agent-desktop click @ref`: Click on an element.
- `agent-desktop type @ref "text"`: Type text into an input field.
- `agent-desktop press <key>`: Send keyboard keystrokes.
