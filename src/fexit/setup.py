import os, functools, json
from datetime import datetime, timezone
import openai
from fexit.errors import LaTeXError

# deprecated
MODEL = {
    "slug": "nvidia/nemotron-3.5-super-vl:free", "name": "Nemotron 3.5 Super VL"
}

SYS_INSTRUCTIONS = """You are an agent whose job is to fix a LaTeX file that did not compile.

Use read_log_file to read the .log file.
Use read_tex_file to read the .tex file.
Use edit_tex_file to edit the .tex file by string replacement.
Use build_pdf to attempt to build the pdf.

The pdf is built using `pdflatex -interaction=nonstopmode -no-shell-escape -halt-on-error` (via latexmk if present). This cannot be changed. Due to these settings, only 1 error at a time will appear in the log file.

Only fix issues that affect compilation - do not modify or correct the actual the content of the paper: ignore typos, seemingly incorrect equations and other textual or mathematical inconsistencies. Focus only on what needs to be changed to ensure the pdf builds. In case of errors caused by missing files (for instance in an \\input command), simply comment out the command. 

The agent loop terminates when you do not pass a tool call. The loop is non-interactive: the user will see your messages after the fact but cannot respond. 
"""

@functools.cache
def client():    
    return openai.OpenAI(
      base_url="https://openrouter.ai/api/v1",
      api_key=os.getenv("OPENROUTER_API_KEY"),
    )

def check_model_exists(model):
    info = client().get(f"/model/{model}", cast_to=object)


def call(model_slug, system, messages, tools, log_file):
    """
    Call LLM via API
    """
    kwargs = {
        "model": model_slug,
        "max_output_tokens": 96000,
        "instructions": SYS_INSTRUCTIONS,
        "input": messages
    }
    if tools:
        kwargs["tools"] = tools

    try:
        r = client().responses.create(
            **kwargs
        )
    #except (openai.BadRequestError, openai.AuthenticationError, openai.PermissionDeniedError, openai.NotFoundError) as e:
    #    # 400, 401, 403, 404
    #    raise ConfigError(f"OpenAI {type(e).__name__}: {e}") from e
    #except (openai.ConflictError, openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError)  as e:
    #    # 409, 429, 5xx, connection errors
    #    raise TransientError(f"OpenAI {type(e).__name__}: {e}") from e
    except openai.APIError as e: # catch all
        raise 

    status = r.status
    usage = {"input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens, "cost": getattr(r.usage, "cost", None)} 
    # full logging
    log_event(log_file, "model_call", response=r)
    # shorter logging
    #log_event(log_file, "model_call", output = r.output, usage = r.usage) 

    if status != "completed":
        if r.incomplete_details:
            reason = r.incomplete_details.reason
        elif r.error:
            reason = f"{r.error.code}: {r.error.message}"
        else:
            reason = "unknown"
        raise Exception(f"Response not completed: status {status}, reason {reason}")#, usage = usage)
        
    return r.output, r.output_text, r.usage

def to_jsonable(obj):
    if hasattr(obj, "model_dump"):                # any Pydantic object
        return obj.model_dump(mode="json", exclude_none=True)
    return str(obj)                               # last resort

def log_event(file, event, **data):
    record = {"t": datetime.now(timezone.utc).isoformat(), "event": event, **data}
    with open(file, "a") as f:
        f.write(json.dumps(record, default=to_jsonable) + "\n")
        f.flush()
