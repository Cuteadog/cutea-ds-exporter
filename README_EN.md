# Cuteadog's DeepSeek Exporter

Convert DeepSeek exported conversation data (JSON / ZIP) into beautiful, offline-browsable HTML files, supporting both mobile and desktop, with indexing management features.

## Key Features:

1. Export conversations as standalone HTML files, compatible with both mobile and desktop
2. Conversation UI uses message bubbles, with collapsible deep thinking/web search sections, and displays question timestamps
3. Supports rendering various Markdown formats, mathematical formulas, code blocks, Mermaid diagrams
4. Provides a question sidebar for quick navigation
5. Offers an index page for easy conversation management

## Prerequisites:

1. Ensure Python 3.7 or above is installed on your computer (3.11 recommended)
2. Uses standard library only, no third-party packages required

## Quick Start:

1. The project consists of four independent programs, each with a launch script (`启动.bat`) and example files (e.g., `example.json`)
2. The launch scripts include built-in program descriptions; simply run them to see the results
3. It is recommended to remove all example files before formal use

## Formal Usage:

1. Go to System Settings -> Data Management -> Export All Chat History on the official website to obtain a zip archive
2. Place the archive into the `更新检查程序` directory, run the program to get `updates.json`
3. Place `updates.json` into the `对话整合程序` directory, run the program, manually filter to obtain `integrate.json`
4. Place `integrate.json` into the `JSON解析程序` directory, run the program to get standalone HTML files
5. Choose a root directory, move the HTML files into it, and organize them into folders by category
6. Open `index_maker.py` in the `索引生成程序` directory, modify the path configuration at the top to point to the root directory from the previous step
7. Run `index_maker.py` to get `index.html`
8. The above is the recommended full workflow; adjust according to your actual needs

## Program Division:

| Program Directory | Core File | Purpose |
|---------|----------|------|
| `更新检查程序` | `update_checker.py` | Import the latest conversation data |
| `对话整合程序` | `selector.py` | Categorize conversation data |
| `JSON解析程序` | `SingleLine.py` / `MultiLine.py` | Generate standalone HTML conversation files |
| `索引生成程序` | `index_maker.py` | Create an index for all HTML files |

## Technical Architecture:

1. Core logic is built around Python; page rendering involves HTML/CSS/JS, with a modular design
2. Python standard libraries involved:
   - **File and directory operations**: os, pathlib, glob, shutil, tempfile, zipfile
   - **Data formats and encoding**: json, html, re
   - **Date and time**: datetime
   - **Random number generation**: random
   - **System environment**: sys
   - **Graphical user interface**: tkinter
   - **Network/URL handling**: urllib
   - **Container data types**: collections
3. JSON is parsed according to a fixed format (example below):
```json
[
    {
        "id": "550e8400-e29b-41d4-a716-446655440000",       # Unique conversation identifier
        "title": "New Conversation",                        # Conversation title
        "inserted_at": "2026-03-02T00:00:00.000000+08:00",  # Conversation creation time
        "updated_at": "2026-03-02T00:00:00.000000+08:00",   # Last update time
        "mapping": {
            "1": {                                          # Message node
                "id": "1",
                "parent": "root",
                "children": ["2"],
                "message": {
                    "files": [],
                    "model": "deepseek-reasoner",
                    "inserted_at": "2026-03-02T00:00:00.000000+08:00",
                    "fragments": [
                        {
                            "type": "REQUEST",
                            "content": "Hello?"
                        }
                    ]
                }
            },
            "2": {...},
            "root": {
                "id": "root",
                "parent": "null",
                "children": ["1"],
                "message": null
            }
        }
    }
]
```

## Project Background:

I fell in love with DeepSeek the moment I started using it, and I use it very frequently. As my conversation history grew longer, I began to worry that the conversation data would gradually be lost. The official website can export JSON files, but they are not convenient to browse; I searched for some export tools online but wasn't fully satisfied with any of them.

So I decided to create a program that could parse exported JSON files into standalone HTML files with a good reading experience. Thus, the JSON Parser was born.

Since manually filtering out duplicate files each time I export was too tedious, I added the Update Checker.

Since the layout of HTML files needs continuous improvement and remains unstable, JSON files are better suited for long-term storage and are easier to test. Therefore, I added the Conversation Integrator.

Later, seeing that other AI products have features for organizing conversations by project, I was inspired to fill this gap for DeepSeek, and thus created the Index Generator.

## Additional Notes:

- This project was created with the help of DeepSeek
- Open source project for learning and exchange
- Currently consists of 4 independent programs; plans to integrate them in the future
