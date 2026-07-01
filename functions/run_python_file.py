import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Python file to execute",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional command-line arguments",
            ),
        },
    ),
)

def run_python_file(
    working_directory: str,
    file_path: str,
    args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target_path = os.path.normpath(
            os.path.join(working_dir_abs, file_path)
        )

        # 1. Security check
        if os.path.commonpath([working_dir_abs, target_path]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # 2. Check file exists and is file
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        # 3. Must be python file
        if not target_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        # 4. Build command
        command = ["python", target_path]

        if args:
            command.extend(args)

        # 5. Run subprocess
        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30
        )

        output_parts = []

        # return code check
        if result.returncode != 0:
            output_parts.append(f"Process exited with code {result.returncode}")

        # no output case
        if not result.stdout.strip() and not result.stderr.strip():
            output_parts.append("No output produced")

        # stdout
        if result.stdout.strip():
            output_parts.append(f"STDOUT:\n{result.stdout.strip()}")

        # stderr
        if result.stderr.strip():
            output_parts.append(f"STDERR:\n{result.stderr.strip()}")

        return "\n".join(output_parts)

    except Exception as e:
        return f"Error: executing Python file: {e}"
