"""Unit tests for dupclean module."""

import os
import tempfile
import shutil
import unittest

from dupclean import get_file_hash, find_duplicates


class TestDupclean(unittest.TestCase):
    """Test cases for dupclean functionality."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_dir = tempfile.mkdtemp()
        # Create test files
        self.file1 = os.path.join(self.test_dir, "file1.txt")
        self.file2 = os.path.join(self.test_dir, "file2.txt")
        self.file3 = os.path.join(self.test_dir, "file3.txt")
        self.unique_file = os.path.join(self.test_dir, "unique.txt")

        with open(self.file1, "w", encoding="utf-8") as file_handle:
            file_handle.write("duplicate content")
        with open(self.file2, "w", encoding="utf-8") as file_handle:
            file_handle.write("duplicate content")
        with open(self.file3, "w", encoding="utf-8") as file_handle:
            file_handle.write("duplicate content")
        with open(self.unique_file, "w", encoding="utf-8") as file_handle:
            file_handle.write("unique content")

    def tearDown(self):
        """Tear down test fixtures after each test method."""
        shutil.rmtree(self.test_dir)

    def test_get_file_hash(self):
        """Test file hashing functionality."""
        hash1 = get_file_hash(self.file1, 'md5')
        hash2 = get_file_hash(self.file2, 'md5')
        hash_unique = get_file_hash(self.unique_file, 'md5')

        self.assertIsNotNone(hash1)
        self.assertEqual(hash1, hash2)
        self.assertNotEqual(hash1, hash_unique)

    def test_find_duplicates(self):
        """Test duplicate file detection."""
        duplicates = find_duplicates(
            self.test_dir,
            exclude_patterns=None,
            hash_algo='md5',
            progress_callback=None
        )

        hash_val = get_file_hash(self.file1, 'md5')
        self.assertIn(hash_val, duplicates)
        self.assertEqual(len(duplicates[hash_val]), 3)
        self.assertEqual(len(duplicates), 1)  # Only one group


if __name__ == "__main__":
    unittest.main()