import os
import argparse
import asyncio
import sys
from pathlib import Path
from src.scrubber import Scrubber
from src.ingestor import Ingestor
from src.llm_client import LLMClient
from src.db import Database, ReportGenerator

async def main():
    parser = argparse.ArgumentParser(description="Postmortem AI CLI")
    parser.add_argument("--file", type=Path, help="Path to incident file")
    parser.add_argument("--stdin", action="store_true", help="Read from stdin")
    parser.add_argument("--dry-run", action="store_true", help="Don't call LLM")
    parser.add_argument("--output", type=Path, help="Output file path")
    parser.add_argument("--mode", choices=["postmortem", "runbook", "both"], default="postmortem", help="Generation mode")

    args = parser.parse_args()

    # Load environment/config (simplified for MVP)
    llm_base_url = os.environ.get("LLM_BASE_URL", "http://localhost:1234/v1")
    llm_model = os.environ.get("LLM_MODEL", "local-model")

    if args.stdin:
        raw_text = sys.stdin.read()
    elif args.file:
        raw_text = args.file.read_text()
    else:
        print("Error: No input provided (--file or --stdin)")
        return

    # 1. Scrub
    scrubber = Scrubber()
    scrubbed_text = scrubber.scrub(raw_text)

    # 2. Ingest
    ingestor = Ingestor()
    normalized_text = ingestor.normalize(scrubbed_text)

    # 3. Generate
    if args.dry_run:
        print("--- DRY RUN: No LLM calls made ---")
        print(f"Processed text length: {len(normalized_text)}")
        return

    llm_client = LLMClient(llm_base_url, llm_model)
    # Wait, I'll fix the variable name below.

    db = Database()
    generator = ReportGenerator(llm_client)

    output_content = ""
    mode = args.mode

    try:
        if mode == "postmortem" or mode == "both":
            print("Generating postmortem...")
            output_content += await generator.generate_postmortem(normalized_text)
            if mode == "both":
                output_content += "\n\n--- RUNBOOK ---\n\n"
                print("Generating runbook...")
                output_content += await generator.generate_runbook(normalized_text)

        if mode == "runbook":
             print("Generating runbook...")
             output_content = await generator.generate_runbook(normalized_text)

        # 4. Save
        if args.output:
            args.output.write_text(output_content)
        else:
            print("\n--- GENERATED REPORT ---\n")
            print(output_content)

        db.save_report(mode, "Auto-generated report", output_content)
        print(f"\nReport saved to database.")

    except Exception as e:
        print(f"Error during generation: {e}")

if __name__ == "__main__":
    # Fix the typo from my thought process before writing
    # I'll just write the correct version.
    asyncio.run(main())
