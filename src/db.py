import os
from datetime import datetime
from typing import List, Dict
import sqlite3
from src.llm_client import LLMClient

class Database:
    def __init__(self, db_path: str = "postmortem.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    incident_type TEXT,
                    summary TEXT,
                    content TEXT,
                    mode TEXT
                )
            """)

    def save_report(self, mode: str, summary: str, content: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO reports (mode, summary, content) VALUES (?, ?, ?)",
                (mode, summary, content)
            )

    def get_history(self) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT id, timestamp, mode, summary FROM reports ORDER BY timestamp DESC")
            return [dict(row) for row in cursor.fetchall()]

class ReportGenerator:
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def generate_postmortem(self, timeline_text: str) -> str:
        prompt = f"Generate a blameless SRE Postmortem in Markdown based on this incident timeline:\n\n{timeline_text}"
        return await self.llm_client.generate(prompt)

    async def generate_runbook(self, timeline_text: str) -> str:
        prompt = f"Generate a draft Runbook in Markdown to prevent this incident from happening again based on this timeline:\n\n{timeline_text}"
        return await self.llm_client.generate(prompt)

if __name__ == "__main__":
    # Quick test (requires LLM server)
    import asyncio
    async def test():
        db = Database(":memory:")
        db.save_report("postmortem", "Test Summary", "Test Content")
        print(f"History: {db.get_history()}")
    asyncio.run(test())
