import os
import subprocess
import unittest
from unittest.mock import patch, MagicMock
from functions.run_python_file import run_python_file

class TestRunPythonFile(unittest.TestCase):
    def setUp(self):
        self.wd = "/permitted/dir"

    @patch("os.path.isfile", return_value=True)
    @patch("subprocess.run")
    def test_successful_execution_without_args(self, mock_run, mock_isfile):
        """Should execute a valid python script and return its standard output cleanly."""
        file_path = "script.py"
        expected_target_path = os.path.abspath(f"{self.wd}/{file_path}")
        
        # Configure mock subprocess outcome
        mock_output = MagicMock()
        mock_output.returncode = 0
        mock_output.stdout = "Hello from script!"
        mock_output.stderr = ""
        mock_run.return_value = mock_output

        result = run_python_file(self.wd, file_path)

        self.assertEqual(result, "STDOUT:\nHello from script!\nSTDERR:")
        mock_run.assert_called_once_with(
            ["python", expected_target_path],
            capture_output=True,
            text=True,
            timeout=30
        )

    @patch("os.path.isfile", return_value=True)
    @patch("subprocess.run")
    def test_execution_with_arguments(self, mock_run, mock_isfile):
        """Should correctly pass along the optional list of CLI arguments to the subprocess."""
        file_path = "script.py"
        args = ["--verbose", "input.txt"]
        expected_target_path = os.path.abspath(f"{self.wd}/{file_path}")

        mock_output = MagicMock()
        mock_output.returncode = 0
        mock_output.stdout = "Processed arguments"
        mock_output.stderr = ""
        mock_run.return_value = mock_output

        run_python_file(self.wd, file_path, args=args)

        # Verify command payload arrays match up exactly
        mock_run.assert_called_once_with(
            ["python", expected_target_path, "--verbose", "input.txt"],
            capture_output=True,
            text=True,
            timeout=30
        )
    @patch("os.path.isfile", return_value=True)
    def test_invalid_extension(self, mock_isfile):
        """Should reject files immediately if they do not feature a '.py' extension."""
        result = run_python_file(self.wd, "script.sh")
        self.assertIn("is not a Python file", result)

    def test_directory_traversal_attack(self):
        """Should block execution sequences attempting to reference files beyond the working directory bounds."""
        result = run_python_file(self.wd, "../../../usr/bin/malicious.py")
        self.assertIn("outside the permitted working directory", result)

    @patch("os.path.isfile", return_value=True)
    @patch("subprocess.run")
    def test_script_runtime_crash(self, mock_run, mock_isfile):
        """Should include traceback information in output whenever an execution error occurs."""
        mock_output = MagicMock()
        mock_output.returncode = 1
        mock_output.stdout = ""
        mock_output.stderr = "Traceback (most recent call last):\nNameError: name 'x' is not defined"
        mock_run.return_value = mock_output

        result = run_python_file(self.wd, "broken_script.py")

        self.assertIn("Process exited with error code 1", result)
        self.assertIn("NameError", result)

    @patch("os.path.isfile", return_value=True)
    @patch("subprocess.run", side_effect=subprocess.TimeoutExpired(cmd=["python"], timeout=30))
    def test_execution_timeout(self, mock_run, mock_isfile):
        """Should catch execution time limits and return an explicit timeout notification."""
        result = run_python_file(self.wd, "infinite_loop.py")
        self.assertIn("Script execution timed out after 30 seconds", result)


if __name__ == "__main__":
    unittest.main()