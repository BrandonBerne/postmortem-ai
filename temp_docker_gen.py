import os

class Dockerfile:
    def __init__(self):
        self.lines = []

    def add_line(self, line: str):
        self.lines.append(line)

    def build(self) -> str:
        return "\n".join(self.lines)

dockerfile = Dockerfile()
dockerfile.add_line("FROM python:3.11-slim")
dockerfile.add_line("")
dockerfile.add_line("# Set working directory")
dockerfile.add_line("WORKDIR /app")
dockerfile.add_line("")
dockerfile.add_line("# Install dependencies")
dockerfile.add_line("COPY requirements.txt .")
dockerfile.add_line("RUN pip install --no-cache-dir -r requirements.txt")
dockerfile.add_line("")
dockerfile_content = dockerfile.build()

print(dockerfile_content)
