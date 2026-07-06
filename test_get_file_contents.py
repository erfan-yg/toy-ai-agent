from functions.get_file_content import get_file_content
import os
import unittest
from unittest.mock import patch, mock_open


class TestGetFileContent(unittest.TestCase):
    def setUp(self):
        self.wd = "/permitted/dir"
        # Mock MAX_CHARS to a manageable number for testing truncation
        self.max_chars_patcher = patch("functions.get_file_content.MAX_CHARS", 10)
        self.max_chars_patcher.start()

    def tearDown(self):
        self.max_chars_patcher.stop()

    @patch("os.path.isfile", return_value=True)
    @patch("builtins.open")
    def test_successful_read_within_bounds(self, mock_file, mock_isfile):
        """Should successfully read and return the complete file content."""
        file_text = "Short text"  # 10 characters exactly
        # Mock file.read(MAX_CHARS) returning the text, then file.read(1) returning empty string
        mock_file.return_value.__enter__.return_value.read.side_effect = [
            file_text,
            "",
        ]

        result = get_file_content(self.wd, "safe_file.txt")

        self.assertEqual(result, file_text)
        mock_file.assert_called_once_with(
            os.path.abspath(f"{self.wd}/safe_file.txt"), "r"
        )

    @patch("os.path.isfile", return_value=True)
    @patch("builtins.open")
    def test_file_truncation(self, mock_file, mock_isfile):
        """Should truncate content and append warning if file exceeds MAX_CHARS."""
        truncated_text = "1234567890"  # 10 characters (MAX_CHARS)
        # Mock file.read(MAX_CHARS) returning 10 chars, then file.read(1) finding more data
        mock_file.return_value.__enter__.return_value.read.side_effect = [
            truncated_text,
            "extra",
        ]

        result = get_file_content(self.wd, "large_file.txt")

        expected_warning = (
            '[...File "large_file.txt" truncated at 10 characters]'
        )
        self.assertIn(truncated_text, result)
        self.assertIn(expected_warning, result)

    def test_directory_traversal_attack(self):
        """Should reject files trying to escape the working directory via relative pathing."""
        malicious_path = "../../../etc/passwd"
        result = get_file_content(self.wd, malicious_path)

        self.assertIn("outside the permitted working directory", result)

    @patch("os.path.isfile", return_value=False)
    def test_file_not_found(self, mock_isfile):
        """Should return an error if the path does not point to a valid regular file."""
        result = get_file_content(self.wd, "non_existent.txt")

        self.assertIn(
            'Error: File not found or is not a regular file: "non_existent.txt"',
            result,
        )

    @patch("os.path.isfile", return_value=True)
    @patch("builtins.open", side_effect=PermissionError("Permission denied"))
    def test_exception_handling(self, mock_file, mock_isfile):
        """Should catch unexpected OS exceptions cleanly and return them as strings."""
        result = get_file_content(self.wd, "locked_file.txt")

        self.assertIn('Error: "Permission denied"', result)


if __name__ == "__main__":
    unittest.main()