import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
    # Will be True or False
    valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
    if valid_target_file == False:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if os.path.isfile(target_file) == False:
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not target_file.lower().endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'

    try:
        command = ["python", target_file]
        if args != None:
            command.extend(args)
        
        output = []
        result = subprocess.run(command, cwd=working_dir_abs, text=True, timeout=30, capture_output=True)
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        if result.stdout == "" and result.stderr == "":
            output.append("No output produced")
        if result.stdout != "":
            output.append(f"STDOUT: {result.stdout}")
        if result.stderr != "":
            output.append(f"STDERR: {result.stderr}")

        return "\n".join(output)

    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a Python file in a specified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to a .py file to run, relative to the working directory",
            ),
        },
        required=["file_path"],
    ),
)    
