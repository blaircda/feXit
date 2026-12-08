from pathlib import Path
from dotenv import load_dotenv
import datetime, argparse, shutil, sys, os
from fexit.agent_loop import run_agent_loop
from fexit.setup import log_event, check_model_exists
from fexit.compile import compile_pdf
from fexit.errors import LaTeXError
from fexit.paths import LOGS_DIR
from fexit.tools import TOOL_LIST
import openai

load_dotenv()

def compile_and_fix(tex_file, model, log_locally):
    """
    try to compile
    if not successful, send error to agent loop
    """
    try: # check if the tex file is actually ok
        compile_pdf(tex_file)
    except LaTeXError as e: # if not grab the error details
        try:
            paper_data = {
                "source": tex_file,
                "error": str(e),
                "log_file_extract": e.log
            }
            # now set the model to use and exit if not present
            if model is not None:
                try:
                    check_model_exists(model)
                except openai.NotFoundError as e:
                    sys.exit(f"Model {model} not found")
                except openai.APIError as e:
                    sys.exit(str(e))
            else: # default model choice
                model = "nvidia/nemotron-3.5-super-vl:free"
            fixed, totals = fix(paper_data, model, log_locally)
        except Exception as new_error: # something went wrong with feXit
            message = "feXit fecked it\n"+str(new_error)
            return False, message, None
        else: #fexit returned 
            if not fixed:
                # if fixed is false either no pdf was produced
                # or the agent edited after a successful pdf
                try:
                    compile_pdf(tex_file)
                    return True, "feXit fixed it", totals
                except LaTeXError as new_error:
                    message = "feXit fecked it\n"+str(new_error)
                    return False, message, totals
            else:
                return True, "feXit fixed it", totals
    else:
        return True, "Paper compiles already - no need to feXit", None


def main():
    """
    main fexit function
    """
    # parsing
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    #parser.add_argument("-q", "--quietly", action = "store_true")
    parser.add_argument("-m", "--model")
    parser.add_argument("-l", "--log_locally", action="store_true")
    args = parser.parse_args()

    tex_file = Path(args.file).resolve()
    if not tex_file.is_file():
        sys.exit(f"File {tex_file} not found")

    if tex_file.suffix != ".tex":
        sys.exit(f"{tex_file} is not a .tex file")

    log_locally = args.log_locally

    model = args.model
    success, message, totals =compile_and_fix(tex_file, model, log_locally)
    print()
    print("*"*50)
    print(message)

    if totals is not None:
        summarise_usage(totals)
        
    if success:
        return 0
    else:
        return 1

def fix(paper_data, model_slug, log_locally):
    """
    Runs an agent to fix the paper specified by paper_data
    """
    source = paper_data["source"]

    source_dir = source.resolve().parent

    if log_locally:
        log_file = source_dir / f"fexit_{source.stem}.jsonl"
    else:
        t = f"{datetime.datetime.now():%Y%m%d-%H%M%S}"
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_file = LOGS_DIR / f"fexit_{source.stem}_{t}.jsonl"

    tools = [t["name"] for t in TOOL_LIST]
    log_event(log_file, "start", tex_file = f"{source.name}", model= model_slug, tools = tools)
    messages = []
    totals = {"total_input_tokens": 0, "total_output_tokens": 0, "cost": 0, "model_calls": 0, "tool_calls": 0, "compiles": 0}

    copy_tex_file = (f"{source.stem}_before_fexit_{source.suffix}")
    shutil.copy(source, source_dir / copy_tex_file)

    print("*"*50)
    print(f"Copy of original file saved as {copy_tex_file}")
    print("feXit launching agent with message:\n")
    start = f"Please fix the error in the LaTeX file. The error message from the build_pdf function was:\n{paper_data['error']}\nThe relevant part of the .log file was:\n{paper_data['log_file_extract']}"
    print(start)
    print()
    print("*"*50)
    print()
    try:
        messages.append({"role": "user", "content": start})
        success, totals = run_agent_loop(model_slug, messages, paper_data, totals, log_file)   # runs the tool loop
        if success:
            end_reason = "success"
        else:
            end_reason = "failure"
    except Exception as e:
        end_reason = "error"
        end_reason_details = f"{type(e).__name__}: {str(e)}"
        raise LaTeXError(end_reason)
    finally:
        log_event(log_file, "end", reason=end_reason, **totals)

    return success, totals

def summarise_usage(totals):
    """
    print usage nicely
    """
    text = {
        "total_input_tokens": "Total input tokens",
        "total_output_tokens": "Total output tokens",
        "cost": "Total cost",
        "model_calls": "Model calls",
        "tool_calls": "Tool calls",
        "compiles": "LaTeX builds"
    }

    print()
    print("*"*50)
    for k,v in totals.items():
        print(f"{text[k]:<10} {v:<10}")

if __name__ == "__main__":
    main()

