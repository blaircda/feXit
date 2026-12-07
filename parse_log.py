from pathlib import Path
import json, argparse, csv, sys
from collections import defaultdict
from datetime import datetime

def read_events(log_path):
    """Parse a .jsonl log into a list of events, skipping blank lines"""
    return [json.loads(line)
            for line in log_path.read_text(encoding="utf-8").splitlines()
            if line.strip()]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log_in")
    parser.add_argument("-s", "--summary_file")
    args = parser.parse_args()
    log_file = Path(args.log_in)

    if args.summary_file is not None:
        summary = Path(args.summary_file)
        if summary.suffix != ".csv":
            sys.exit(f"{summary} is not a .csv file")
    else:
        summary = None
        
    if not log_file.is_file():
        sys.exit(f"File {log_file} not found")
    if log_file.suffix != ".jsonl":
        sys.exit(f"{log_file} is not a .jsonl file")

    read_and_summarise(log_file, summary)
    
def read_and_summarise(log_file, summary):
    events = read_events(log_file)

    tools = events[0].get("tools")
    model = events[0]["model"]
    tool_usage = { t: 0 for t in tools}
    dt_start = datetime.fromisoformat( events[0]["t"] )
    dt_end = datetime.fromisoformat( events[-1]["t"] )

    model_calls = [ev for ev in events if ev["event"] == "model_call"]
    tool_calls =  [ev for ev in events if ev["event"] == "tool_call"]

    total_usage = {
        "Model": model,
        "Input tokens": 0,
        "Output tokens": 0,
        "Cost": 0,
        "Time":  (dt_end-dt_start).total_seconds(),
        "Model calls": len(model_calls),
        "Tool calls": len(tool_calls)
    }

    for mc in model_calls:
        usage = mc["response"].get("usage",{})
        total_usage["Input tokens"] += usage.get("input_tokens",0)
        total_usage["Output tokens"] += usage.get("output_tokens",0)
        total_usage["Cost"] += usage.get("cost",0)
        
    for tc in tool_calls:
        tool_usage[tc["name"]] += 1

    log_data = total_usage |  dict(tool_usage)
    print(log_data)

    if summary is not None:

        new = True if not summary.is_file() else False
        with open(summary, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=[k for k in log_data.keys()],
                       restval="", extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerow(log_data)

if __name__ == "__main__":
    main()
