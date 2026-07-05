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

        lines = []
        for i in os.listdir(target_dir):
            
            item_path = os.path.join(target_dir, i)
            
            is_file_dir = os.path.isdir(item_path)
            file_size = os.path.getsize(item_path)
            
            lines.append(f"- {i}: file_size:{file_size} bytes, is_dir={is_file_dir}")
        
        return "\n".join(lines)
        

    
    except Exception as error:
        return f'Error: "{error}"'