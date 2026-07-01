import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    required=["directory"]
    ),
)

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        absolute_path = os.path.abspath(working_directory)
        full_path = os.path.normpath(os.path.join(absolute_path, directory))
        comm_path = os.path.commonpath([absolute_path, full_path])

        if comm_path != absolute_path:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'
    
        result = []
        for item in os.listdir(full_path):
            item_path = os.path.join(full_path, item)
            contents = f"- {item}: file_size={os.path.getsize(item_path)} bytes, is_dir={os.path.isdir(item_path)}"
            result.append(contents)

        result = "\n".join(result)
        return result
    
    except Exception as e:
        return f"Error: {e}"



