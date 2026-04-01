import os
import sys
import tempfile
import shutil
import subprocess

def convert_latex_to_pdf(tex_filename="thesis.tex"):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    tex_path = os.path.join(script_dir, tex_filename)
    
    if not os.path.exists(tex_path):
        sys.exit(1)
    
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Copy the .tex file to temp directory
        temp_tex = os.path.join(temp_dir, tex_filename)
        shutil.copy2(tex_path, temp_tex)
        
        # Find pdflatex
        pdflatex_path = find_pdflatex()
        
        if not pdflatex_path:
            sys.exit(1)
        
        # Run pdflatex twice (silently)
        subprocess.run(
            [pdflatex_path, "-interaction=batchmode", tex_filename],
            cwd=temp_dir,
            capture_output=True,
            timeout=300,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        subprocess.run(
            [pdflatex_path, "-interaction=batchmode", tex_filename],
            cwd=temp_dir,
            capture_output=True,
            timeout=180,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        # Copy only the PDF to the original directory
        temp_pdf = os.path.join(temp_dir, tex_filename.replace('.tex', '.pdf'))
        final_pdf = os.path.join(script_dir, tex_filename.replace('.tex', '.pdf'))
        
        if os.path.exists(temp_pdf):
            shutil.copy2(temp_pdf, final_pdf)
        
        # Remove thesis.run.xml if it exists
        run_xml = os.path.join(script_dir, tex_filename.replace('.tex', '.run.xml'))
        if os.path.exists(run_xml):
            os.remove(run_xml)
            
    except:
        pass
    finally:
        # Clean up temporary directory
        try:
            shutil.rmtree(temp_dir)
        except:
            pass

def find_pdflatex():
    # Check if pdflatex is in PATH
    try:
        result = subprocess.run(
            ["pdflatex", "--version"], 
            capture_output=True, 
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            return "pdflatex"
    except:
        pass
    
    # Common LaTeX installation paths on Windows
    common_paths = [
        r"C:\Program Files\MiKTeX\miktex\bin\x64\pdflatex.exe",
        r"C:\Program Files\MiKTeX 2.9\miktex\bin\x64\pdflatex.exe",
        r"C:\texlive\2023\bin\win32\pdflatex.exe",
        r"C:\texlive\2024\bin\win32\pdflatex.exe",
        r"C:\texlive\2025\bin\win32\pdflatex.exe",
        r"C:\texlive\2023\bin\windows\pdflatex.exe",
        r"C:\texlive\2024\bin\windows\pdflatex.exe",
        r"C:\Users\{}\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe".format(os.getenv('USERNAME')),
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    
    return None

if __name__ == "__main__":
    convert_latex_to_pdf("thesis.tex")