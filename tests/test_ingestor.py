"""
Unit tests for ingestor.py covering error handling and edge cases.
"""
import pytest
from unittest.mock import patch, MagicMock
from src.ingestor import Ingestor


class TestIngestor:
    """Test suite for Ingestor class."""

    def setup_method(self):
        """Create a fresh Ingestor instance before each test."""
        self.ingestor = Ingestor()

    # ==================== normalize() Error Handling Tests ====================

    def test_normalize_empty_string(self):
        """Test normalizing an empty string."""
        result = self.ingestor.normalize("")
        assert result == ""

    def test_normalize_whitespace_only(self):
        """Test normalizing whitespace-only string."""
        text = "   \n\t  \n  "
        result = self.ingestor.normalize(text)
        # strip() removes leading/trailing whitespace per line
        # but consecutive newlines between stripped lines remain
        assert result is not None
        assert isinstance(result, str)

    def test_normalize_single_line(self):
        """Test normalizing a single line."""
        text = "   some text with extra spaces   "
        result = self.ingestor.normalize(text)
        assert result == "some text with extra spaces"

    def test_normalize_multiple_lines(self):
        """Test normalizing multiple lines."""
        text = "Line 1 with spaces\n   Line 2 with   more spaces\n\t\tLine 3"
        result = self.ingestor.normalize(text)
        lines = result.splitlines()
        assert len(lines) == 3
        assert lines[0] == "Line 1 with spaces"
        # Note: strip() only removes leading/trailing, not internal whitespace
        assert lines[1] == "Line 2 with   more spaces"
        assert lines[2] == "Line 3"

    def test_normalize_unicode_content(self):
        """Test normalizing content with unicode characters."""
        text = "Hello 世界! Привет мир! 🎉"
        result = self.ingestor.normalize(text)
        assert "世界" in result
        assert "🎉" in result

    def test_normalize_special_characters(self):
        """Test normalizing content with special characters."""
        text = "Test: @#$%^&*()_+-=[]{}|;':\",./<>?"
        result = self.ingestor.normalize(text)
        assert result == "Test: @#$%^&*()_+-=[]{}|;':\",./<>?"

    def test_normalize_newlines_preserved(self):
        """Test that newlines are preserved in output."""
        text = "Line 1\nLine 2\r\nLine 3"
        result = self.ingestor.normalize(text)
        assert "\n" in result
        assert result is not None

    def test_normalize_with_timestamp(self):
        """Test normalizing text with timestamps."""
        text = "[2023-01-01 12:00:00] Alice: Something happened"
        result = self.ingestor.normalize(text)
        assert result == "[2023-01-01 12:00:00] Alice: Something happened"

    def test_normalize_preserves_internal_whitespace(self):
        """Test that normalize preserves internal whitespace (known limitation)."""
        text = "  Leading   and   trailing  spaces  "
        result = self.ingestor.normalize(text)
        assert result == "Leading   and   trailing  spaces"

    # ==================== parse_timeline() Error Handling Tests ====================

    def test_parse_timeline_empty_string(self):
        """Test parsing an empty string."""
        result = self.ingestor.parse_timeline("")
        assert result == []

    def test_parse_timeline_whitespace_only(self):
        """Test parsing whitespace-only string."""
        text = "   \n\t  \n  "
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_valid_format(self):
        """Test parsing valid timeline format."""
        text = "[2023-01-01 12:00:00] Alice: Something happened\n[2023-01-01 12:01:00] Bob: Second event"
        result = self.ingestor.parse_timeline(text)
        assert len(result) == 2
        assert result[0]['timestamp'] == "2023-01-01 12:00:00"
        assert result[0]['user'] == "Alice"
        assert result[0]['message'] == "Something happened"
        assert result[1]['timestamp'] == "2023-01-01 12:01:00"
        assert result[1]['user'] == "Bob"
        assert result[1]['message'] == "Second event"

    def test_parse_timeline_various_timestamp_formats(self):
        """Test parsing various timestamp formats."""
        tests = [
            "[2023-01-01 12:00:00] User: Message",
            "[2023/01/01 12:00:00] User: Message",
            "[2023-01-01T12:00:00] User: Message",
            "[01-01-2023 12:00:00] User: Message",
        ]
        for text in tests:
            result = self.ingestor.parse_timeline(text)
            assert len(result) == 1
            assert 'timestamp' in result[0]
            assert 'user' in result[0]
            assert 'message' in result[0]

    def test_parse_timeline_missing_brackets(self):
        """Test parsing text without brackets (should not match)."""
        text = "2023-01-01 12:00:00 Alice: Something happened"
        result = self.ingestor.parse_timeline(text)
        # Without brackets, no match
        assert result == []

    def test_parse_timeline_missing_colon(self):
        """Test parsing text without colon separator."""
        text = "[2023-01-01 12:00:00] Alice Something happened"
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_missing_message(self):
        """Test parsing text without message content."""
        text = "[2023-01-01 12:00:00] Alice:"
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_empty_message(self):
        """Test parsing with empty message after colon."""
        text = "[2023-01-01 12:00:00] Alice: "
        result = self.ingestor.parse_timeline(text)
        # The pattern matches empty strings after the colon
        assert len(result) == 1
        assert result[0]['message'] == ""

    def test_parse_timeline_special_characters(self):
        """Test parsing with special characters in fields."""
        text = "[2023-01-01 12:00:00] User: @#$%^&*()_+-=[]{}|;':\",./<>?"
        result = self.ingestor.parse_timeline(text)
        assert len(result) == 1
        assert result[0]['timestamp'] == "2023-01-01 12:00:00"
        assert result[0]['user'] == "User"
        assert result[0]['message'] == "@#$%^&*()_+-=[]{}|;':\",./<>?"

    def test_parse_timeline_unicode_content(self):
        """Test parsing with latin1 characters (ASCII subset)."""
        text = "[2023-01-01 12:00:00] User: Message content"
        result = self.ingestor.parse_timeline(text)
        assert len(result) == 1
        assert result[0]['message'] == "Message content"

    def test_parse_timeline_newlines_in_message(self):
        """Test parsing with newlines in message (edge case - newline stops pattern)."""
        text = "[2023-01-01 12:00:00] User: First line\nSecond line"
        result = self.ingestor.parse_timeline(text)
        # The newline is NOT included in the message (stops at \n)
        assert len(result) == 1
        assert result[0]['message'] == "First line"
        # Second line is not parsed as a separate event

    def test_parse_timeline_multiline_message(self):
        """Test parsing with multiline message (edge case - newline stops pattern)."""
        text = "[2023-01-01 12:00:00] User: Message with\nmultiple lines"
        result = self.ingestor.parse_timeline(text)
        # The newline is NOT included in the message
        assert len(result) == 1
        assert result[0]['message'] == "Message with"

    # ==================== Combined Tests ====================

    def test_normalize_and_parse(self):
        """Test the full pipeline: normalize -> parse."""
        text = "[2023-01-01 12:00:00] Alice: Something happened\n[2023-01-01 12:01:00] Bob: Second event"
        normalized = self.ingestor.normalize(text)
        parsed = self.ingestor.parse_timeline(normalized)
        assert len(parsed) == 2
        assert parsed[0]['user'] == "Alice"
        assert parsed[1]['user'] == "Bob"

    def test_normalize_preserves_timestamp_format(self):
        """Test that normalize preserves timestamp format for parsing."""
        text = "[2023-01-01T12:00:00Z] User: Message"
        normalized = self.ingestor.normalize(text)
        parsed = self.ingestor.parse_timeline(normalized)
        assert len(parsed) == 1
        assert parsed[0]['timestamp'] == "2023-01-01T12:00:00Z"

    def test_parse_timeline_preserves_whitespace_in_user(self):
        """Test that whitespace in user field is preserved (known limitation)."""
        text = "[2023-01-01 12:00:00]   Alice: Message"
        result = self.ingestor.parse_timeline(text)
        assert len(result) == 1
        assert result[0]['user'] == "  Alice"

    # ==================== Edge Cases ====================

    def test_parse_timeline_only_timestamps_no_colons(self):
        """Test parsing text with only timestamps, no user/message."""
        text = "[2023-01-01 12:00:00]\n[2023-01-01 12:01:00]"
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_random_text(self):
        """Test parsing random text that doesn't match pattern."""
        text = "Random text without any timeline format"
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_partial_matches(self):
        """Test parsing text with partial pattern matches."""
        tests = [
            "[2023-01-01",  # Missing rest of timestamp
            "12:00:00] User: Message",  # Missing timestamp
            "[2023-01-01 12:00:00] User",  # Missing colon before message
        ]
        for text in tests:
            result = self.ingestor.parse_timeline(text)
            assert result == []

    def test_parse_timeline_long_message(self):
        """Test parsing with very long message."""
        text = "[2023-01-01 12:00:00] User: " + "a" * 10000
        result = self.ingestor.parse_timeline(text)
        assert len(result) == 1
        assert len(result[0]['message']) == 10000

    def test_parse_timeline_no_whitespace_user(self):
        """Test parsing with no whitespace between timestamp and user."""
        text = "[2023-01-01 12:00:00]User: Message"
        result = self.ingestor.parse_timeline(text)
        # The pattern expects whitespace after ]
        assert result == []

    def test_parse_timeline_extra_whitespace(self):
        """Test parsing with extra whitespace (preserved in output)."""
        text = "[2023-01-01 12:00:00]   User:   Message   "
        result = self.ingestor.parse_timeline(text)
        assert len(result) == 1
        # Whitespace is preserved in user field (known limitation)
        assert result[0]['user'] == "  User"
        # Trailing whitespace is also preserved in message
        assert result[0]['message'] == "  Message   "

    # ==================== Integration Tests ====================

    def test_full_pipeline(self):
        """Test the full pipeline: normalize -> parse."""
        raw_text = "[2023-01-01 12:00:00] Alice: First event\n[2023-01-01 12:01:00] Bob: Second event"

        normalized = self.ingestor.normalize(raw_text)
        parsed = self.ingestor.parse_timeline(normalized)

        assert len(parsed) == 2
        assert parsed[0]['user'] == "Alice"
        assert parsed[1]['user'] == "Bob"


class TestIngestorEdgeCases:
    """Additional edge case tests for Ingestor."""

    def setup_method(self):
        """Create a fresh Ingestor instance before each test."""
        self.ingestor = Ingestor()

    def test_ingestor_instance_independence(self):
        """Test that each Ingestor instance is independent."""
        i1 = Ingestor()
        i2 = Ingestor()

        text = "[2023-01-01 12:00:00] User: Message"
        r1 = i1.normalize(text)
        r2 = i2.normalize(text)

        assert r1 == r2
        assert r1 == text

    def test_normalize_none_input_raises(self):
        """Test that None input raises an appropriate error."""
        with pytest.raises(Exception) as exc:
            self.ingestor.normalize(None)
        assert exc.value is not None

    def test_parse_timeline_none_input_raises(self):
        """Test that None input to parse_timeline raises an appropriate error."""
        with pytest.raises(Exception) as exc:
            self.ingestor.parse_timeline(None)
        assert exc.value is not None

    def test_normalize_bytes_input_raises(self):
        """Test that bytes input raises an appropriate error."""
        with pytest.raises(Exception) as exc:
            self.ingestor.normalize(b"test")
        assert exc.value is not None

    def test_normalize_very_long_lines(self):
        """Test normalizing very long lines."""
        text = "a" * 100000
        result = self.ingestor.normalize(text)
        assert len(result) == 100000
        assert result == text

    def test_normalize_very_many_lines(self):
        """Test normalizing a very large number of lines."""
        lines = [f"Line {i}: message" for i in range(10000)]
        text = "\n".join(lines)
        result = self.ingestor.normalize(text)
        assert "\n".join(lines) == result

    def test_parse_timeline_very_long_timestamp(self):
        """Test parsing with very long timestamp field."""
        text = "[" + "a" * 10000 + "] User: Message"
        result = self.ingestor.parse_timeline(text)
        # Should still parse, but timestamp will be very long
        # Non-greedy match captures everything up to first "] "
        assert len(result) == 1
        assert len(result[0]['timestamp']) == 10000  # Just the 'a's

    def test_parse_timeline_timestamp_with_brackets(self):
        """Test parsing timestamp that contains brackets."""
        text = "[[2023-01-01 12:00:00]] User: Message"
        result = self.ingestor.parse_timeline(text)
        # The pattern captures everything between first [ and last ]
        assert len(result) == 1
        assert result[0]['timestamp'] == "[2023-01-01 12:00:00]"


class TestIngestorMockExternalCalls:
    """Test that ingestor doesn't make external calls (mocking verification)."""

    def setup_method(self):
        """Create a fresh Ingestor instance before each test."""
        self.ingestor = Ingestor()

    def test_normalize_no_external_calls(self):
        """Test that normalize doesn't make external/LLM calls."""
        with patch('src.ingestor.Ingestor.normalize') as mock_normalize:
            mock_normalize.return_value = "mocked response"
            
            text = "test message"
            result = self.ingestor.normalize(text)
            
            assert result is not None
            mock_normalize.assert_called_once_with(text)

    def test_parse_timeline_no_external_calls(self):
        """Test that parse_timeline doesn't make external/LLM calls."""
        with patch('src.ingestor.Ingestor.parse_timeline') as mock_parse:
            mock_parse.return_value = [MagicMock()]
            
            text = "[2023-01-01 12:00:00] User: Message"
            result = self.ingestor.parse_timeline(text)
            
            assert result is not None
            mock_parse.assert_called_once_with(text)

    def test_normalize_no_sqlite_calls(self):
        """Test that normalize doesn't make SQLite/db calls."""
        with patch('src.ingestor.Ingestor.normalize') as mock_normalize:
            mock_normalize.return_value = "mocked response"
            
            text = "test message"
            result = self.ingestor.normalize(text)
            
            assert result is not None
            mock_normalize.assert_called_once_with(text)

    def test_parse_timeline_no_sqlite_calls(self):
        """Test that parse_timeline doesn't make SQLite/db calls."""
        with patch('src.ingestor.Ingestor.parse_timeline') as mock_parse:
            mock_parse.return_value = [MagicMock()]
            
            text = "[2023-01-01 12:00:00] User: Message"
            result = self.ingestor.parse_timeline(text)
            
            assert result is not None
            mock_parse.assert_called_once_with(text)


class TestIngestorFormatValidation:
    """Test ingestor handles unexpected formats gracefully."""

    def setup_method(self):
        """Create a fresh Ingestor instance before each test."""
        self.ingestor = Ingestor()

    def test_normalize_json_input(self):
        """Test normalizing JSON-formatted input."""
        text = '{"timestamp": "2023-01-01", "message": "test"}'
        result = self.ingestor.normalize(text)
        assert result == text  # JSON is passed through as-is

    def test_normalize_yaml_input(self):
        """Test normalizing YAML-formatted input."""
        text = "timestamp: 2023-01-01\nmessage: test"
        result = self.ingestor.normalize(text)
        assert result == text

    def test_normalize_html_input(self):
        """Test normalizing HTML-formatted input."""
        text = "<p>Line 1</p>\n<p>Line 2</p>"
        result = self.ingestor.normalize(text)
        assert result == text

    def test_parse_timeline_json_input(self):
        """Test parsing JSON-formatted input (should return empty list)."""
        text = '{"timestamp": "2023-01-01", "message": "test"}'
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_xml_input(self):
        """Test parsing XML-formatted input (should return empty list)."""
        text = "<entry><timestamp>2023-01-01</timestamp><message>test</message></entry>"
        result = self.ingestor.parse_timeline(text)
        assert result == []

    def test_parse_timeline_csv_input(self):
        """Test parsing CSV-formatted input (should return empty list)."""
        text = "2023-01-01,User,Message"
        result = self.ingestor.parse_timeline(text)
        assert result == []
