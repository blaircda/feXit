from pathlib import Path

TOOL_LIST = [
    {
        "type": "function",
        "name": "read_log_file",
        "description": "Read log file (max 200 lines at a time). Specify start line to read from and stop line to read to (1-indexed, inclusive).",
        "parameters": {
            "type": "object",
            "properties": {
                "start": {
                    "type": "integer",
                    "description": "Line to start reading from (1-indexed, inclusive)"
                },
                "stop": {
                    "type": "integer",
                    "description": "Line to stop reading at (1-indexed, inclusive)"
                },
            },
            "required": ["start", "stop"]
        },
    },
    {
        "type": "function",
        "name": "read_tex_file",
        "description": "Read tex file (max 200 lines at a time). Specify start line to read from and stop line to read to (1-indexed, inclusive).",
        "parameters": {
            "type": "object",
            "properties": {
                "start": {
                    "type": "integer",
                    "description": "Line to start reading from (1-indexed, inclusive)"
                },
                "stop": {
                    "type": "integer",
                    "description": "Line to stop reading at (1-indexed, inclusive)"
                },
            },
           "required": ["start", "stop"]
        },
    },
    {
        "type": "function",
        "name": "edit_tex_file",
        "description": "Replace one exact occurrence of old_string with new_string in tex file. old_string must match the file exactly, including whitespace and indentation, and must appear exactly once. Read the relevant lines of the file before editing it.",
        "parameters": {
            "type": "object",
            "properties": {
                "old_string": {
                    "type": "string",
                    "description": "Content to be replaced"
                },
                "new_string": {
                    "type": "string",
                    "description": "Content to be added"
                },
            },
            "required": ["old_string", "new_string"]
        },
    },
    {
        "type": "function",
        "name": "build_pdf",
        "description": "Recompile the pdf. Returns the error and log file if unsuccessful.",
        "parameters": {
            "type": "object", "properties": {}
        },
    },
]

MAX_LINES = 200

def read_file(path, start, end):
    if not path.is_file():
        return "Error - file not found"

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    total = len(lines)

    if start > total:
        return f"Start line {start} is beyond the end of the file, which has {total} lines."

    start = max(start, 1)
    stop = min(end, total, start + MAX_LINES - 1)

    if start > stop:
        return f"Stop line {end} is before start line {start}. Start must be <= stop."

    body = "\n".join(f"{i}: {lines[i - 1]}" for i in range(start, stop + 1))
    message = f"{body}\n[showing lines {start}-{stop} of {total}]"

    if stop < min(end, total):
        message += f"\n[max of {MAX_LINES} lines shown; call again with start={stop + 1} to keep reading]"
    elif stop == total:
        message += "\n[end of file]"

    return message
    
def edit_file(path, old_string, new_string):
    """Edit the contents of a file. Returns error string if not found."""
    if old_string == "":
        return f"Error: {old_string} is empty"
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"Error: file not found: {path.name}"
    count = text.count(old_string)
    if count == 0:
        return f"Error: {repr(old_string)} not found in {path.name}. Read file again."
    if count > 1:
        return f"Error: {repr(old_string)} matched {count} times in {path.name}; include more surrounding lines so it is unique"
    Path(path).write_text(text.replace(old_string, new_string, 1), encoding="utf-8") 
    return f"Edited {path.name}"



