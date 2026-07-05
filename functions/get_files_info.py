import os

def get_files_info(working_directory:str, directory: str =".") -> str:
    try:
        wd = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(wd, directory))

        valid_target_dir = os.path.commonpath([wd, target_dir]) == wd
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        return f'Success: "{directory}" is within the working directory'
    
    except Exception as error:
        return f'Error: "{error}"'