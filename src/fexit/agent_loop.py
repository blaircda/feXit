from pathlib import Path
import json
from fexit.setup import call, SYS_INSTRUCTIONS, log_event
from fexit.tools import TOOL_LIST, read_file, edit_file
from fexit.compile import compile_pdf
from fexit.errors import LaTeXError

def run_agent_loop(model_slug, messages, paper_data, totals, log_file, max_iterations = 100):
    """
    agent loop
    """    
    usage = None
    system = SYS_INSTRUCTIONS
    tools = TOOL_LIST
    success = False # assume the build has failed until notified otherwise

    tex_file = paper_data["source"]
    
    for step in range(1,max_iterations+1):
        print(f"\nTurn {step}")

        output, output_text, usage = call(model_slug, system, messages, tools if step < max_iterations else None, log_file)
        # no tools on last step so that cannot finish on unseen tool calls
        totals["model_calls"] += 1

        # verbose printing
        outs = [summarise_item(o) for o in output]
        for item in outs:
            type_item = item["type"]
            if type_item == "reasoning":
                print("[Reasoning]", item["text"])
            if type_item =="function_call":
                print("[Function call]", item["name"], item["arguments"])
                
        if usage:
            totals["total_input_tokens"] += usage.input_tokens
            totals["total_output_tokens"] += usage.output_tokens
            totals["cost"] += usage.cost
            print(f"[Input tokens] {usage.input_tokens}")
            print(f"[Output tokens] {usage.output_tokens}")
            print(f"[Cost] {usage.cost}")
        
        append_output(messages, output)
        tool_calls = [
            item for item in output if item.type == "function_call"
        ]
        if not tool_calls:
            return success, totals
    
        totals["tool_calls"] += len(tool_calls)

        outputs = []
        for tc in tool_calls: # loop over the tool calls to flag success and subsequent edits
            output = call_function(tc.name, tc.arguments, tex_file, log_file)
            if tc.name == "build_pdf":
                totals["compiles"] += 1
                if output == "Success":
                    success = True
            if tc.name == "edit_tex_file":
                success == False
            outputs.append(output)

        tool_outputs = [
            {
                "type": "function_call_output",
                "call_id": tc.call_id,
                "output": output
            }
            for tc, output in zip(tool_calls, outputs) 
        ]

        if tool_outputs:
            messages.extend(tool_outputs)
        print(totals)
    log_event(log_file, "error", error="Max iterations")
    return success, totals

def append_output(messages, output):
    """
    append output to message history
    """
    for item in output:
        if item.type == "function_call":
            messages.append({
                "type": "function_call",
                "call_id": item.call_id,
                "name": item.name,
                "arguments": item.arguments,
            })
        elif item.type == "message":
            text = "".join(
                c.text for c in item.content
                if getattr(c, "type", None) == "output_text"
            )
            if text:
                messages.append({"role": "assistant", "content": text})

def call_function(name, args_json, tex_file, log_file):
    """
    implement tool calls by the model
    """
    functions = ["read_log_file", "read_tex_file", "edit_tex_file", "build_pdf"]

    if name not in functions :
        return f"Error: unknown function {name}. Allowed functions are {', '.join(functions)}"

    tex_logfile = tex_file.resolve().with_suffix(".log")

    try:
        args = json.loads(args_json or "{}")
        if name == "read_log_file":
            start = args.get("start", 1)
            stop = args.get("stop",10)
            result = read_file(tex_logfile, start, stop)
        if name == "read_tex_file":
            start = args.get("start", 1)
            stop = args.get("stop",10)
            result = read_file(tex_file, start, stop)
        if name == "edit_tex_file":
            old_string = args.get("old_string")
            new_string = args.get("new_string")
            result = edit_file(tex_file, old_string, new_string)
        if name == "build_pdf":
            try:
                compile_pdf(tex_file)
                result = "Success"
            except FileNotFoundError as e:
                result = f"Error: LaTeX source not found. Do not try again!"
            except LaTeXError as e:
                result = f"LaTeXError: {str(e)}.\nLogfile extract:\n{e.log}."

        result_str = result if isinstance(result, str) else json.dumps(result)
    except Exception as e:
        result_str = json.dumps({"error": f"{type(e).__name__}: {e}"})

    log_event(log_file, "tool_call", name=name, args=args, result=result_str)
    return result_str

def summarise_item(item):
    if item.type == "reasoning":
        parts = (item.content or []) + (item.summary or [])
        return {"type": "reasoning", "text": "\n".join(p.text for p in parts)}
    if item.type == "message":
        text = "".join(c.text for c in item.content if c.type == "output_text")
        return {"type": "message", "text": text}
    if item.type == "function_call":
        return {"type": "function_call", "name": item.name,
                "arguments": item.arguments, "call_id": item.call_id}
    return item.model_dump(mode="json", exclude_none=True)   # anything unexpected: keep it all
