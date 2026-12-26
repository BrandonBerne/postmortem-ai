import re

class Scrubber:
    def __init__(self):
        # Simple regex patterns for PII and Secrets
        self.patterns = {
            'email': re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
            'ipv4': re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
            'secret_key': re.compile(r'(?i)(api[_-]?key|secret|password|token|auth)\s*[:=]\s*[a-zA-Z0-9_\-]+'),
            'credit_card': re.compile(r'\b(?:\d[ -]*?){13,16}\b'),
        }

    def scrub(self, text: str) -> str:
        scrubbed_text = text
        for label, pattern in self.patterns.items():
            scrubbed_text = pattern.sub(f'[REDACTED_{label.upper()}]', scrubbed_text)
        return scrubbed_text

if __name__ == "__main__":
    # Quick test
    s = Scrubber()
    test_str = "Contact me at john.doe@example.com or check 192.168.1.1. My key is api_key=secret123"
    print(f"Original: {test_str}")
    print(f"Scrubbed: {s.scrub(test_str)}")
