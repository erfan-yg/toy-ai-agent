import os
import subprocess


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    
    try:
        wd = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(wd, file_path))

        valid_target_dir = os.path.commonpath([wd, target_dir]) == wd
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_dir.endswith(".py") :
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_dir]
        if args:
            command.extend(args)
        output = subprocess.run(command, capture_output=True, text=True, timeout=30)

        result_str = f"STDOUT:\n{output.stdout}\nSTDERR:\n{output.stderr}".strip()
        
        if not output.stdout.strip() and not output.stderr.strip():
            return f"Process executed with return code {output.returncode} (No output produced)"
            
        if output.returncode != 0:
            return f"Process exited with error code {output.returncode}\n\n{result_str}"
        
        return result_str
    
    except subprocess.TimeoutExpired:
        return "Error: Script execution timed out after 30 seconds"
    
    except Exception as e:
        return f"Error: executing Python file: {e}"