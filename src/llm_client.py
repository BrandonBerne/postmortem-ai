import httpx
import os

class LLMClient:
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url.rstrip('/')
        self.model = model

    async def generate(self, prompt: str) -> str:
        """
        Calls the local OpenAI-compatible LLM endpoint.
        """
        url = f"{self.base_url}/completions"
        # Using /completions for simplicity, can be /chat/completions
        payload = {
            "model": self.model,
            "prompt": prompt,
            "max_tokens": 1000,
            "temperature": 0.7
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, timeout=60.0)
                response.raise_for_status()
                data = response.json()
                return data['choices'][0]['text'].strip()
            except httpx.HTTPError as e:
                return f"Error calling LLM: {e}"

if __name__ == "__main__":
    import asyncio
    async def test():
        client = LLMClient("http://localhost:1234/v1", "local-model")
        print(await client.generate("Say hello!"))
    asyncio.run(test())
