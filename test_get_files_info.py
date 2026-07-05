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
        
        # Create a fake file inside the calculator directory
        cls.fake_file = os.path.join(cls.calculator_wd, "main.py")
        with open(cls.fake_file, 'w') as f:
            f.write("# fake script")
            
    @classmethod
    def tearDownClass(cls):
        # Clean up the temporary directory after tests finish
        shutil.rmtree(cls.test_dir)

    def test_current_directory(self):
        result = get_files_info(self.calculator_wd, ".")
        self.assertIn("Success", result)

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

if __name__ == '__main__':
    unittest.main()