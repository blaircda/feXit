from pathlib import Path
from dotenv import load_dotenv
import datetime, argparse, shutil, sys, os
from fexit.agent_loop import run_agent_loop
from fexit.setup import log_event
from fexit.compile import compile_pdf
from fexit.errors import LaTeXError
from fexit.paths import LOGS_DIR
import openai

load_dotenv()

def main():
    """
    main fexit function
    """

    # parsing
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    #parser.add_argument("-q", "--quietly", action = "store_true")
    parser.add_argument("-m", "--model")
    args = parser.parse_args()

    tex_file = Path(args.file).resolve()
    if not tex_file.is_file():
        sys.exit(f"File {tex_file} not found")

    if tex_file.suffix != ".tex":
        sys.exit(f"{tex_file} is not a .tex file")
    
    try:
        # check if the tex file is actually ok
        compile_pdf(tex_file)
    except LaTeXError as e:
        # if not grab the error details
        try:
            paper_data = {
                "source": tex_file,
                "error": str(e),
                "log_file_extract": e.log
            }

            # now set the model to use and exit if not present
            model = args.model
            if model is not None:
                try:
                    check_model_exists(model)
                except openai.NotFoundError as e:
                    sys.exit(f"Model {model} not found")
                except openai.APIError as e:
                    sys.exit(str(e))
            else:
                # default model choice
                model = "openrouter/free"
            fixed, totals = fix(paper_data, model)
        except Exception as new_error:
            # something went wrong with feXit
            print()
            print("*"*50)
            print("feXit fecked it")
            print(str(new_error))
            return 1
        else:
            # fexit returned 
            if not fixed:
                # if fixed is false either no pdf was produced
                # or the agent edited after a successful pdf
                try:
                    compile_pdf(tex_file)
                    print()
                    print("*"*50)
                    print("feXit fixed it")
                    return 0
                except LaTeXError as e_again:
                    print()
                    print("*"*50)
                    print("feXit fecked it")
                    print(str(e_again))
                    summarise_usage(totals)
                    return 1
            print()
            print("*"*50)
            print("feXit fixed it")
            summarise_usage(totals)
            return 0
    else:
        print("Paper compiles already - no need to feXit")
        return 0

def fix(paper_data, model_slug):
    """
    Runs an agent to fix the paper specified by paper_data
    """
    source = paper_data["source"]

    source_dir = source.resolve().parent

    t = f"{datetime.datetime.now():%Y%m%d-%H%M%S}"

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / f"latexbot_{source.stem}_{t}.jsonl"

    log_event(log_file, "startup")
    messages = []
    totals = {"total_input_tokens": 0, "total_output_tokens": 0, "cost": 0, "model_calls": 0, "tool_calls": 0, "compiles": 0}

    copy_tex_file = (f"{source.stem}_original{source.suffix}")
    shutil.copy(source, source_dir / copy_tex_file)

    print("*"*50)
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
        end_reason = f"{type(e).__name__}: {str(e)}"
        raise LaTeXError(end_reason)
    finally:
        log_event(log_file, "finished", reason=end_reason, **totals)

    return success, totals

def summarise_usage(totals):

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

def check_model_exists(model):
    client = openai.OpenAI(
      base_url="https://openrouter.ai/api/v1",
      api_key=os.getenv("OPENROUTER_API_KEY"),
    )
    info = client.get(f"/model/{model}", cast_to=object)
    
if __name__ == "__main__":
    main()

