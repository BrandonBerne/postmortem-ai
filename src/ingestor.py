import re
from datetime import datetime

class Ingestor:
    def __init__(self):
        pass

    def normalize(self, raw_text: str) -> str:
        """
        Normalizes the input text.
        In a real app, this would parse timestamps and speakers.
        For now, it just cleans whitespace.
        """
        lines = raw_text.splitlines()
        normalized_lines = []
        for line in lines:
            # Simple heuristic: if a line starts with a timestamp, try to parse it
            # For now, we just pass through and strip extra whitespace
            normalized_lines.append(line.strip())

        return "\n".join(normalized_lines)

    def parse_timeline(self, text: str):
        """
        Parses the text into a structured timeline of events.
        Expects format: [YYYY-MM-DD HH:MM:SS] User: Message
        """
        events = []
        pattern = re.compile(r'\[(?P<timestamp>.*?)\] (?P<user>.*?): (?P<message>.*)')

        for line in text.splitlines():
            match = pattern.match(line)
            if match:
                events.append({
                    'timestamp': match.group('timestamp'),
                    'user': match.group('user'),
                    'message': match.group('message')
                })
        return events

if __name__ == "__main__":
    # Quick test
    i = Ingestor()
    test_str = "[2023-01-01 12:00:00] Alice: Something happened\n[2023-01-01 12:01:00] Bob: I am investigating"
    print(f"Parsed events: {i.parse_timeline(test_str)}")
