from functions.get_files_info import get_files_info
import os
import shutil
import tempfile
import unittest

class TestGetFilesInfo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create a temporary directory structure for testing
        cls.test_dir = tempfile.mkdtemp()
        
        # Define our fake "calculator" working directory inside the temp folder
        cls.calculator_wd = os.path.join(cls.test_dir, "calculator")
        os.makedirs(cls.calculator_wd)
        
        # Create a fake nested subdirectory inside calculator: calculator/src
        cls.src_dir = os.path.join(cls.calculator_wd, "src")
        os.makedirs(cls.src_dir)
        
        # Create a fake file inside calculator: calculator/main.py (15 bytes)
        cls.fake_file = os.path.join(cls.calculator_wd, "main.py")
        with open(cls.fake_file, 'w') as f:
            f.write("print('hello')")  # 14-15 bytes depending on OS line endings
            
        # Create a fake file inside the nested subdirectory: calculator/src/utils.py (5 bytes)
        cls.nested_file = os.path.join(cls.src_dir, "utils.py")
        with open(cls.nested_file, 'w') as f:
            f.write("pass")
            
    @classmethod
    def tearDownClass(cls):
        # Clean up the temporary directory after tests finish
        shutil.rmtree(cls.test_dir)

    def test_current_directory(self):
        result = get_files_info(self.calculator_wd, ".")
        self.assertIn("main.py", result)

    def test_absolute_outside_directory(self):
        
        result = get_files_info(self.calculator_wd, "/bin")
        self.assertIn("Error", result)
        self.assertIn("outside the permitted working directory", result)

    def test_directory_traversal(self):
       
        result = get_files_info(self.calculator_wd, "../")
        self.assertIn("Error", result)
        self.assertIn("outside the permitted working directory", result)

    def test_file_instead_of_directory(self):
        
        result = get_files_info(self.calculator_wd, "main.py")
        self.assertIn("Error", result)
        self.assertIn("is not a directory", result)

    def test_empty_directory(self):
        
        empty_dir = os.path.join(self.calculator_wd, "empty_folder")
        os.makedirs(empty_dir)
        
        result = get_files_info(self.calculator_wd, "empty_folder")
        self.assertEqual(result, "") 

    def test_output_formatting_and_types(self):
       
        result = get_files_info(self.calculator_wd, ".")
        
        
        self.assertIn("main.py", result)
        self.assertIn("src", result)
        
    
        self.assertIn("src: file_size:", result)
        self.assertIn("is_dir=True", result)
        self.assertIn("main.py: file_size:", result)
        self.assertIn("is_dir=False", result)

    def test_nested_directory_execution(self):
        result = get_files_info(self.calculator_wd, "src")
        
       
        self.assertIn("utils.py", result)
        self.assertIn("file_size:4 bytes", result) 
        self.assertIn("is_dir=False", result)

if __name__ == '__main__':
    unittest.main()