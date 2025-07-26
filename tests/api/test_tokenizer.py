"""
Tests for the tokenizer module.

This module tests the string tokenization functionality including
basic tokenization and CSV-specific tokenization.
"""

import unittest
import sys
import os

# Add the parent directory to the path to import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from ga_sc.base.tokenizer import tokenize, tokenizeCSV


class TestTokenizer(unittest.TestCase):
    """Test the basic tokenize function."""

    def test_basic_tokenization(self):
        """Test basic space-delimited tokenization."""
        result = tokenize("hello world test")
        self.assertEqual(result, ["hello", "world", "test"])

    def test_custom_delimiters(self):
        """Test tokenization with custom delimiters."""
        result = tokenize("hello,world;test", ",;")
        self.assertEqual(result, ["hello", "world", "test"])

    def test_empty_string(self):
        """Test tokenization of empty string."""
        result = tokenize("")
        self.assertEqual(result, [])

    def test_whitespace_only(self):
        """Test tokenization of whitespace-only string."""
        result = tokenize("   ")
        self.assertEqual(result, [])

    def test_multiple_spaces(self):
        """Test handling of multiple consecutive spaces."""
        result = tokenize("   multiple   spaces   ")
        self.assertEqual(result, ["multiple", "spaces"])

    def test_single_token(self):
        """Test tokenization of single token."""
        result = tokenize("hello")
        self.assertEqual(result, ["hello"])

    def test_delimiters_at_ends(self):
        """Test tokenization with delimiters at start and end."""
        result = tokenize(",hello,world,", ",")
        self.assertEqual(result, ["hello", "world"])

    def test_mixed_delimiters(self):
        """Test tokenization with mixed delimiter types."""
        result = tokenize("hello\tworld\nnewline", "\t\n")
        self.assertEqual(result, ["hello", "world", "newline"])


class TestCSVTokenizer(unittest.TestCase):
    """Test the CSV-specific tokenizeCSV function."""

    def test_basic_csv(self):
        """Test basic CSV tokenization."""
        result = tokenizeCSV("1,2,3,4,5")
        self.assertEqual(result, ["1", "2", "3", "4", "5"])

    def test_quoted_fields(self):
        """Test CSV with quoted fields."""
        result = tokenizeCSV('"hello","world","test"')
        self.assertEqual(result, ["hello", "world", "test"])

    def test_quoted_fields_with_commas(self):
        """Test CSV with quoted fields containing commas."""
        result = tokenizeCSV('"hello,world","test",123')
        self.assertEqual(result, ["hello,world", "test", "123"])

    def test_escaped_quotes(self):
        """Test CSV with escaped quotes within quoted fields."""
        result = tokenizeCSV('"quoted""quote",normal,field')
        self.assertEqual(result, ['quoted"quote', "normal", "field"])

    def test_empty_string(self):
        """Test CSV tokenization of empty string."""
        result = tokenizeCSV("")
        self.assertEqual(result, [])

    def test_empty_fields(self):
        """Test CSV with empty fields."""
        result = tokenizeCSV("a,,c")
        self.assertEqual(result, ["a", "", "c"])

    def test_trailing_comma(self):
        """Test CSV with trailing comma."""
        result = tokenizeCSV("a,b,")
        self.assertEqual(result, ["a", "b", ""])

    def test_leading_comma(self):
        """Test CSV with leading comma."""
        result = tokenizeCSV(",a,b")
        self.assertEqual(result, ["", "a", "b"])

    def test_mixed_quoted_unquoted(self):
        """Test CSV with mix of quoted and unquoted fields."""
        result = tokenizeCSV('"quoted",unquoted,"another quoted"')
        self.assertEqual(result, ["quoted", "unquoted", "another quoted"])

    def test_quotes_in_unquoted_field(self):
        """Test CSV with quotes in unquoted fields."""
        result = tokenizeCSV('field with "quotes",normal')
        self.assertEqual(result, ['field with quotes', "normal"])

    def test_multiple_escaped_quotes(self):
        """Test CSV with multiple escaped quotes."""
        result = tokenizeCSV('"hello""world""test"')
        self.assertEqual(result, ['hello"world"test'])

    def test_appending_to_existing_tokens(self):
        """Test appending tokens to existing list."""
        existing = ["existing"]
        result = tokenizeCSV("new,tokens", existing)
        self.assertEqual(result, ["existing", "new", "tokens"])

    def test_complex_csv_line(self):
        """Test a complex CSV line with various features."""
        csv_line = 'name,"description with, commas",123,"quoted""quotes",normal'
        result = tokenizeCSV(csv_line)
        expected = ["name", "description with, commas", "123", 'quoted"quotes', "normal"]
        self.assertEqual(result, expected)


class TestTokenizerEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""

    def test_none_input_tokenize(self):
        """Test tokenize with None input."""
        with self.assertRaises(TypeError):
            tokenize(None)

    def test_none_input_tokenizeCSV(self):
        """Test tokenizeCSV with None input."""
        with self.assertRaises(TypeError):
            tokenizeCSV(None)

    def test_none_delimiters(self):
        """Test tokenize with None delimiters."""
        with self.assertRaises(TypeError):
            tokenize("hello", None)

    def test_very_long_string(self):
        """Test tokenization of very long string."""
        long_string = "word " * 1000
        result = tokenize(long_string)
        self.assertEqual(len(result), 1000)
        self.assertEqual(result[0], "word")

    def test_unicode_characters(self):
        """Test tokenization with Unicode characters."""
        result = tokenize("café résumé naïve")
        self.assertEqual(result, ["café", "résumé", "naïve"])

    def test_unicode_csv(self):
        """Test CSV tokenization with Unicode characters."""
        result = tokenizeCSV('"café","résumé","naïve"')
        self.assertEqual(result, ["café", "résumé", "naïve"])


if __name__ == '__main__':
    unittest.main() 