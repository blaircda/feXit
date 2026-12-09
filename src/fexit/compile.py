import shutil, subprocess, tempfile, os, signal
from pathlib import Path
from fexit.errors import LaTeXError
from fexit.paths import ROOT

def build_commands(tex_file, env):
    """
    Builds a latexmk or plain pdflatex command
    """
    flags = ["-interaction=nonstopmode", "-no-shell-escape", "-halt-on-error"]
    path = env.get("PATH")
    
    if shutil.which("latexmk") and shutil.which("pdflatex"):
        return [["latexmk", "-pdf",
                f"-pdflatex=pdflatex {' '.join(flags)} %O %S",
                tex_file.name]]
    elif shutil.which("pdflatex"):
        return [["pdflatex", *flags, tex_file.name]] * 2 

    raise LaTeXError("Neither latexmk nor pdflatex found")

def run_command(cmd, cwd, env, timeout):
    """
    Runs a command
    """
    proc = subprocess.Popen(cmd, cwd=cwd, env=env,
                            stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, start_new_session=True)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as e:
        try:
            os.killpg(proc.pid, signal.SIGKILL)   # in order to kill latexmk AND the pdflatex it started
        except ProcessLookupError:
            pass                                  # the group already ended by itself
        proc.communicate()                        # wait for it to end, close the pipes
        raise
    return proc.returncode, stdout, stderr

def compile_pdf_in_tmp(tex_file):
    """
    Compiles tex_file to pdf
    """
    tex_file_dir = tex_file.resolve().parent

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        # remove old log files
        for d in (tmp, tex_file_dir):
            (d / f"{tex_file.stem}.log").unlink(missing_ok=True)
    
        tex_env = {
        "PATH": os.environ["PATH"],   # so latexmk and pdflatex can be found
        "HOME": str(tmp),             
        "openin_any": "p",            # paranoid reading
        "openout_any": "p",           # paranoid writing
        }

        shutil.copy(tex_file, tmp)

        commands = build_commands(tex_file, tex_env)

        for command in commands:
            try:
                rc, std_out, std_err = run_command(command, tmp, tex_env, 60)
                log_file = tmp / f"{tex_file.stem}.log"
                if log_file.is_file():
                    shutil.copy(log_file, tex_file_dir ) 

            except subprocess.TimeoutExpired as e:
                raise LaTeXError("Building pdf failed: timed out after 60s") from e
               
            if rc != 0:
                err = LaTeXError(f"Building pdf failed ({command[0]} exit code {rc})")
                log_file = tmp / f"{tex_file.stem}.log"
                if log_file.is_file():
                    log_message = extract_error_from_log(log_file)
                    err.log = log_message
                else:
                    err.log = "No log file produced"
                raise err
            else:
                print(f"Building {tex_file} to pdf succeeded")
                for f in [ f"{tex_file.stem}.tex", f"{tex_file.stem}.pdf"]:
                    shutil.copy(tmp / f, tex_file_dir)


def compile_pdf(tex_file):
    """
    Compiles tex_file to pdf
    In original working direcotry
    """
    tex_file_dir = tex_file.resolve().parent

    # remove old log file
    (tex_file_dir / f"{tex_file.stem}.log").unlink(missing_ok=True)

    tex_env = {
    "PATH": os.environ["PATH"],   # so latexmk and pdflatex can be found
    "HOME": str(tex_file_dir),             
    "openin_any": "p",            # paranoid reading
    "openout_any": "p",           # paranoid writing
    }

    commands = build_commands(tex_file, tex_env)

    for command in commands:
        try:
            rc, std_out, std_err = run_command(command, tex_file_dir, tex_env, 60)

        except subprocess.TimeoutExpired as e:
            raise LaTeXError("Building pdf failed: timed out after 60s") from e

        # tidy up
        extensions = [".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".out", ".toc", ".synctex.gz" ]
        for ext in extensions:
            tex_file.with_suffix(ext).unlink(missing_ok=True)

        if rc != 0:
            err = LaTeXError(f"Building pdf failed ({command[0]} exit code {rc})")
            log_file = tex_file.with_suffix(".log")
            if log_file.is_file():
                log_message = extract_error_from_log(log_file)
                err.log = log_message
            else:
                err.log = "No log file produced"
            raise err
        else:
            print(f"Building {tex_file} to pdf succeeded")

            
def extract_error_from_log(logfile):
    """
    Extracts an error from a logfile to return to the agent
    """
    lines = logfile.read_text(errors="replace").splitlines(keepends=True)

    relevant = []
    total = len(lines)
    for i,line in enumerate(lines, start=1):
        if line.startswith("!"):
            part = "".join(f"{j}: {lines[j-1]}" for j in range(i, min(i+5, total+1)))
            relevant.append(part)

    body = "".join(relevant)
    return body

