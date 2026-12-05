import shutil, subprocess, tempfile, os, signal
from pathlib import Path
from feXit.errors import LaTeXError
from feXit.paths import ROOT

def compile_pdf(tex_file):
    """
    Compiles tex_file to pdf
    """
    tex_file_dir = tex_file.resolve().parent

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        
        tex_env = {
        "PATH": os.environ["PATH"],   # so latexmk and pdflatex can be found
        "HOME": str(tmp),             
        "openin_any": "p",            # paranoid reading
        "openout_any": "p",           # paranoid writing
        }

        shutil.copy(tex_file, tmp)

        cmd = ["latexmk", "-pdf",
               "-pdflatex=pdflatex -interaction=nonstopmode -no-shell-escape -halt-on-error %O %S",
               f"{tex_file.stem}.tex"]

        proc = subprocess.Popen(cmd, cwd=tmp, env=tex_env,
                                stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, start_new_session=True)
        try:
            stdout, stderr = proc.communicate(timeout=60)
        except subprocess.TimeoutExpired as e:
            try:
                os.killpg(proc.pid, signal.SIGKILL)   # kill latexmk AND the pdflatex it started
            except ProcessLookupError:
                pass                                  # the group already ended by itself
            proc.communicate()                        # wait for it to end, close the pipes
            save_failure(source, papername, "build_timeout")
            raise LaTeXError("Building pdf failed: timed out after 60s") from e

        if proc.returncode != 0:
            err = LaTeXError(f"Building pdf failed (latexmk exit code {proc.returncode})")

            log_file = tmp / f"{tex_file.stem}.log"
    
            if log_file.is_file():
                #target = get_unique( FAILED_DIR / f"{papername}.log" )
                #shutil.copy(log_file, target) # make one copy of the failure for our records
                shutil.copy(log_file, tex_file_dir ) # make a copy to try to fix

                log_message = extract_error_from_log(log_file)
                err.log = log_message
            #save_failure(source, papername, None)
            #save_fix(source, papername)
            raise err
        else:
            print(f"Building paper {tex_file} succeeded")
            for f in [ f"{tex_file.stem}.tex", f"{tex_file.stem}.pdf"]:
                shutil.copy(tmp / f, tex_file_dir)

def extract_error_from_log(logfile):

    print("Extract error from logfile")
    lines = logfile.read_text(errors="replace").splitlines(keepends=True)

    relevant = []
    total = len(lines)
    for i,line in enumerate(lines, start=1):
        if line.startswith("!"):
            part = "".join(f"{j}: {lines[j-1]}" for j in range(i, min(i+5, total+1)))
            relevant.append(part)

    body = "".join(relevant)
    return body

