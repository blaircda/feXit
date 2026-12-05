from pathlib import Path
from dotenv import load_dotenv
import datetime, argparse, shutil
from feXit.agent_loop import run_agent_loop
from feXit.setup import log_event
from feXit.compile import compile_pdf
from feXit.errors import LaTeXError

load_dotenv()

def main(tex_file):
    """
    main feXit function
    try to build pdf
    """
    try:
        compile_pdf(tex_file)
    except LaTeXError as e:
        try:
            paper_data = {
                "source": tex_file,
                "error": str(e),
                "log_file_extract": e.log
            }
            fixed, totals = fix(paper_data)
        except Exception as new_error:
            # something went wrong with feXit
            # raise the original error
            raise LaTeXError(new_error)
        else:
            # feXit returned 
            if not fixed:
                # if fixed is false either no pdf was produced
                # or the agent edited after a successful pdf
                try:
                    compile_pdf(tex_file)
                    print("feXit fixed it")
                    return 0
                except LaTeXError as e:
                    print("feXit fecked it up")
                    summarise_usage(totals)
                    return 1
            print("feXit fixed it")
            summarise_usage(totals)
            return 0
    else:
        print("Paper compiles already - no need to feXit")
        return 0

def fix(paper_data):
    """
    Runs an agent to fix the paper specified by paper_data
    """
    source = paper_data["source"]

    source_dir = source.resolve().parent

    LOGS_DIR = Path("logs")
    
    LOGS_DIR.mkdir(exist_ok=True)
    log_file = LOGS_DIR / f"latexbot_{source.stem}.jsonl"


    log_event(log_file, "startup")
    messages = []
    totals = {"input_tokens": 0, "output_tokens": 0, "model_calls": 0, "tool_calls": 0, "compiles": 0}

    copy_tex_file = (f"{source.stem}_original{source.suffix}")
    shutil.copy(source, source_dir / copy_tex_file)

    print("*"*50)
    print("Launching feXit agent with message:\n")
    start = f"Please fix the error in the LaTeX file. The error message from the build pdf function was:\n{paper_data['error']}\nThe relevant part of the .log file was:\n{paper_data['log_file_extract']}"
    print(start)
    print()
    try:
        messages.append({"role": "user", "content": start})
        success, totals = run_agent_loop(messages, paper_data, totals, log_file)   # runs the tool loop
        if success:
            end_reason = "success"
        else:
            end_reason = "failure"
    except Exception as e:
        end_reason = f"feXit could not fix it due to {type(e).__name__}: {str(e)}"
        raise LaTeXError(end_reason)
    finally:
        print(totals)
        log_event(log_file, "finished", reason=end_reason, **totals)

    return success, totals

def summarise_usage(totals):

    text = {
        "input_tokens": "Input tokens",
        "output_tokens": "Output tokens",
        "model_calls": "Model calls",
        "tool_calls": "Tool calls",
        "compiles": "LaTeX builds"
    }
    
    for k,v in totals.items():
        print(f"{text[k]:<10} {v:<10}")

if __name__ == "__main__":

    file = Path("files/test.tex")

    file_path = file.resolve()
    file_name = file.stem + file.suffix
    file_dir = file.resolve().parent

    print(file_path)
    print(file_dir)
    print(file_name)

    main(file_path)
