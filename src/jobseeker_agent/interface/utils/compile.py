import subprocess
from jobseeker_agent.utils.paths import get_data_path
from jobseeker_agent.interface import state


def compile_tex():
    """Compiles the TeX file to a PDF with biblatex support."""
    job_dir = get_data_path() / "resume" / f"{state.JOB_ID}"
    tex_file = job_dir / "resume.tex"
    
    print(f"Compiling resume.tex for job {state.JOB_ID}...")
    
    # First pdflatex pass
    result1 = subprocess.run(
        ["pdflatex", "-output-directory", str(job_dir), "-interaction=nonstopmode", str(tex_file)],
        capture_output=True,
        text=True,
        cwd=str(job_dir),
    )
    if result1.returncode != 0:
        print("--- LaTeX Compilation Error (Pass 1) ---")
        print(result1.stdout)
        print(result1.stderr)
        return False, result1.stdout
    
    # Check if biblatex is used by looking for .bcf file
    bcf_file = job_dir / "resume.bcf"
    if bcf_file.exists():
        # Run biber to process bibliography
        print("Running biber for bibliography...")
        result_biber = subprocess.run(
            ["biber", "resume"],
            capture_output=True,
            text=True,
            cwd=str(job_dir),
        )
        if result_biber.returncode != 0:
            print("--- Biber Error ---")
            print(result_biber.stdout)
            print(result_biber.stderr)
            # Continue anyway, might still work
    
    # Second pdflatex pass
    result2 = subprocess.run(
        ["pdflatex", "-output-directory", str(job_dir), "-interaction=nonstopmode", str(tex_file)],
        capture_output=True,
        text=True,
        cwd=str(job_dir),
    )
    if result2.returncode != 0:
        print("--- LaTeX Compilation Error (Pass 2) ---")
        print(result2.stdout)
        print(result2.stderr)
        return False, result2.stdout
    
    # Third pdflatex pass (to resolve all references)
    result3 = subprocess.run(
        ["pdflatex", "-output-directory", str(job_dir), "-interaction=nonstopmode", str(tex_file)],
        capture_output=True,
        text=True,
        cwd=str(job_dir),
    )
    if result3.returncode != 0:
        print("--- LaTeX Compilation Error (Pass 3) ---")
        print(result3.stdout)
        print(result3.stderr)
        return False, result3.stdout
    
    print("Compilation finished.")
    return True, ""


def compile_cover_letter_tex():
    """Compiles the cover-letter.tex file to a PDF."""
    job_dir = get_data_path() / "resume" / f"{state.JOB_ID}"
    tex_file = job_dir / "cover-letter.tex"
    print(f"Compiling cover-letter.tex for job {state.JOB_ID}...")
    result = subprocess.run(
        ["pdflatex", "-output-directory", str(job_dir), "-interaction=nonstopmode", str(tex_file)],
        capture_output=True,
        text=True,
        cwd=str(job_dir),
    )
    print("Compilation finished.")
    if result.returncode != 0:
        print("--- LaTeX Compilation Error ---")
        print(result.stdout)
        print(result.stderr)
        return False, result.stdout
    return True, ""

