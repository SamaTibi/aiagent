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
    ),
)


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        # 1. absolute working directory
        working_dir_abs = os.path.abspath(working_directory)

        # 2. build target path safely
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        # 3. security check
        valid_target_dir = os.path.commonpath(
            [working_dir_abs, target_dir]
        ) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        # 4. check if directory exists
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        # 5. build output
        items = os.listdir(target_dir)

        result_lines = []

        for item in items:
            item_path = os.path.join(target_dir, item)

            file_size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)

            result_lines.append(
                f"- {item}: file_size={file_size} bytes, is_dir={is_dir}"
            )

        return "\n".join(result_lines)

    except Exception as e:
        return f"Error: {e}"
