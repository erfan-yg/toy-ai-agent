import os


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        wd = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(wd, file_path))

        valid_target_dir = os.path.commonpath([wd, target_dir]) == wd
        if not valid_target_dir:
            return f'Error: Cannot write to  "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_dir):
            return f'Error: Cannot write to "{file_path}" because it is a directory'
        
        parent_dir = os.path.dirname(target_dir)
        os.makedirs(parent_dir, exist_ok=True)

        with open(target_dir, "w") as file:
            file.write(content)
        
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as error:
        return f'Error: "{error}"'