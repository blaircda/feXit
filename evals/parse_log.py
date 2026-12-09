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
    parser.add_argument("-p", "--print_trajectory", action = "store_true")
    parser.add_argument("-x", "--save_trajectory", action="store_true")
    args = parser.parse_args()
    log_file = Path(args.log_in)

    if args.summary_file is not None:
        summary = Path(args.summary_file)
        if summary.suffix != ".csv":
            sys.exit(f"{summary} is not a .csv file")
    else:
        summary = None

    print_traj = args.print_trajectory
    save_traj = args.save_trajectory
            
    if not log_file.is_file():
        sys.exit(f"File {log_file} not found")
    if log_file.suffix != ".jsonl":
        sys.exit(f"{log_file} is not a .jsonl file")

    read_and_summarise(log_file, summary, print_traj, save_traj)
    
def read_and_summarise(log_file, summary, print_traj, save_traj):
    events = read_events(log_file)

    tools = events[0].get("tools")
    model = events[0]["model"]
    file = events[0]["tex_file"]
    tool_usage = { t: 0 for t in tools}
    dt_start = datetime.fromisoformat( events[0]["t"] )
    dt_end = datetime.fromisoformat( events[-1]["t"] )

    status = events[-1].get("reason", "error")

    total_usage = {
        "File": file,
        "Model": model,
        "Input tokens": 0,
        "Output tokens": 0,
        "Cost": 0,
        "Time":  (dt_end-dt_start).total_seconds(),
        "Model calls":0,
        "Tool calls": 0,
        "Status": status
    }

    nice_traj = []

    for ev in events:
        # loop over all events
        if ev["event"] == "model_call":
            total_usage["Model calls"] += 1
            usage = ev["response"].get("usage",{})
            total_usage["Input tokens"] += usage.get("input_tokens",0)
            total_usage["Output tokens"] += usage.get("output_tokens",0)
            total_usage["Cost"] += usage.get("cost",0)
        if ev["event"] == "tool_call":
            total_usage["Tool calls"] += 1
            tool_usage[ev["name"]] += 1
        nice_traj.extend( summarise_event(ev) )
            
    log_data = total_usage |  dict(tool_usage)

    print_data_summary(total_usage, dict(tool_usage))

    trajectory = ""
    for t in nice_traj:
        if t.get("Event"):
            trajectory += "\n" + "="*80 + ""
        for k,v in t.items():
            trajectory += f"\n[{k}] {v}"
    trajectory += "\n"
    # print human readable trajectory
    if print_traj:
        print("\nFULL TRAJECTORY")
        print(trajectory)
    # save human readble trajectory as txt
    if save_traj:
        traj_file = log_file.with_name(f"{log_file.stem}_trajectory.txt")
        traj_file.write_text(trajectory,  encoding="utf-8")

    # write to csv
    if summary is not None:
        new = True if not summary.is_file() else False
        with open(summary, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=[k for k in log_data.keys()],
                       restval="", extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerow(log_data)
    return 

def print_data_summary(totals, tools):
    print("SUMMARY")
    print("-"*40)
    print(f"{'File:':<15}{totals['File']}")
    print(f"{'Outcome:':<15}{totals['Status']}")
    print(f"{'Model used:':<15}{totals['Model']}")
    print(f"{'Input tokens:':<15}{totals['Input tokens']}")
    print(f"{'Output tokens:':<15}{totals['Input tokens']}")
    print(f"{'Cost:':<15}${totals['Cost']}")
    print(f"{'Time:':<15}{totals['Time']:.2f}s")
    print(f"{'Model calls:':<15}{totals['Model calls']}")
    print(f"{'Tool calls:':<15}{totals['Tool calls']}")
    print(f"Tool call breakdown:")
    for k,v in tools.items():
        print(f"{k:<15}{v}")

def summarise_event(event):
    event_data = []
    
    if event["event"] == "start":
        file = event["tex_file"]
        model = event["model"]
        tools = event["tools"]
        event_data.append( {"Event": "Start", "file": file, "model": model, "tools": tools} )
    elif event["event"] == "model_call":
        output = event["response"]["output"]
        event_data.append({"Event": "Model call"})
        for item in output:
            event_data.append(summarise_output(item))
    elif event["event"] == "tool_call":
        event_data.append( {
            "Event": "Tool call",
            "name": event["name"],
            "arguments": event["args"],
            "result": event["result"]
        })
    elif event["event"] == "end":
        event_data.append( {
            "Event": "End",
            "reason": event["reason"]
        })
    else:
        event_data.append(event)
    return event_data

def summarise_output(item):
    item_type = item.get("type")
    if item_type == "reasoning":
        parts = (item.get("content") or []) + (item.get("summary") or [])
        return {"model output": "reasoning", "text": "\n".join(p.get("text") for p in parts)}
    if item_type == "message":
        text = "".join(c.get("text") for c in item.get("content") if c.get("type") == "output_text")
        return {"model output": "message", "text": text}
    if item_type == "function_call":
        return {"model output": "function_call", "name": item.get("name"),
                "arguments": item.get("arguments")}
    return item

if __name__ == "__main__":
    main()
