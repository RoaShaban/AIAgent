import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file and optionally passes arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to python file relative to working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of arguments",
            ),
        },
        required=["file_path"]
    ),
)

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        working_directory_abs = os.path.abspath(working_directory)
        path = os.path.normpath(os.path.join(working_directory_abs, file_path))

        if not os.path.commonpath([working_directory_abs, path]) == working_directory_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
        if not os.path.isfile(path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", path]
        if args:
            command.extend(args)
        
        result = subprocess.run(command, cwd=working_directory_abs, capture_output=True, text=True, timeout=30)

        output = ""
        if result.returncode != 0:
            output += f"Process exited with code {result.returncode}\n"

        if not result.stdout and not result.stderr:
            output += "No output produced\n"

        if result.stdout:
            output += f"STDOUT:\n{result.stdout}"

        if result.stderr:
            output += f"STDERR:\n{result.stderr}"

        return output
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
