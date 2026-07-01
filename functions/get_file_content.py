import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the contents of a file within the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file relative to working directory",
            ),
        },
        required=["file_path"],
    ),
)

MAX_CHARS = 10000


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        # Convert working directory to absolute path
        working_dir_abs = os.path.abspath(working_directory)

        # Build safe target path
        target_path = os.path.normpath(
            os.path.join(working_dir_abs, file_path)
        )

        # Security check: must stay inside working directory
        if os.path.commonpath([working_dir_abs, target_path]) != working_dir_abs:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Check if path is a real file
        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Read file safely (limit size)
        with open(target_path, "r", encoding="utf-8") as f:
            content = f.read(MAX_CHARS)

            # Check if file is larger than limit
            extra = f.read(1)
            if extra:
                content += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return content

    except Exception as e:
        return f"Error: {str(e)}"
