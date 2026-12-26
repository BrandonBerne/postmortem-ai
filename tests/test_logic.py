from src.scrubber import Scrubber
from src.ingestor import Ingestor

def test_scrubber():
    s = Scrubber()
    out = s.scrub("Contact alice@example.com with api_key: abc-123")
    assert "alice@example.com" not in out

def test_ingestor():
    ing = Ingestor()
    out = ing.normalize("2026-12-26T14:00:00Z [oncall] Test message")
    assert len(out) > 0
