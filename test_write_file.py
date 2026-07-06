import os
import unittest
from unittest.mock import patch, mock_open
from functions.write_file import write_file


class TestWriteFile(unittest.TestCase):
    def setUp(self):
        self.wd = "/permitted/dir"

    @patch("os.path.isdir", return_value=False)
    @patch("os.makedirs")
    @patch("builtins.open", new_callable=mock_open)
    def test_successful_file_write(self, mock_file, mock_makedirs, mock_isdir):
        """Should create the parent directory tree and write contents successfully."""
        content = "Hello, world!"
        file_path = "subdir/new_file.txt"
        
        result = write_file(self.wd, file_path, content)

   
        self.assertIn("Successfully wrote to", result)
        self.assertIn(f"{len(content)} characters written", result)

        
        expected_parent_dir = os.path.abspath(f"{self.wd}/subdir")
        mock_makedirs.assert_called_once_with(expected_parent_dir, exist_ok=True)

    
        expected_target_path = os.path.abspath(f"{self.wd}/{file_path}")
        mock_file.assert_called_once_with(expected_target_path, "w")
        mock_file().write.assert_called_once_with(content)

    def test_directory_traversal_attack(self):
        """Should block attempts to write files outside the permitted working directory."""
        malicious_path = "../../etc/cron.d/malicious_job"
        
        result = write_file(self.wd, malicious_path, "payload")

        self.assertIn("outside the permitted working directory", result)

    @patch("os.path.isdir", return_value=True)
    def test_write_fails_if_target_is_a_directory(self, mock_isdir):
        """Should fail immediately if the target path is an existing folder."""
        result = write_file(self.wd, "existing_folder", "some data")

        self.assertIn("because it is a directory", result)

    @patch("os.path.isdir", return_value=False)
    @patch("os.makedirs", side_effect=PermissionError("Disk write-protected"))
    def test_exception_handling(self, mock_makedirs, mock_isdir):
        """Should cleanly catch unexpected operational exceptions and return them as strings."""
        result = write_file(self.wd, "file.txt", "data")

        self.assertIn('Error: "Disk write-protected"', result)


if __name__ == "__main__":
    unittest.main()