"""MODEL: talks to the free AI service (Google Gemini). Retries and falls back to another model."""
import time


class AIClient:
    def __init__(self, api_key: str, models: list, max_retries: int = 3):
        from google import genai  # imported here so other files can be tested without it

        self._client = genai.Client(api_key=api_key)
        self._models = models
        self._max_retries = max_retries

    def generate(self, prompt: str) -> str:
        last_error = None
        for model in self._models:
            for attempt in range(self._max_retries):
                try:
                    reply = self._client.models.generate_content(model=model, contents=prompt)
                    return reply.text
                except Exception as e:  # noqa: BLE001
                    last_error = e
                    msg = str(e)
                    if "503" in msg or "UNAVAILABLE" in msg or "429" in msg:
                        time.sleep(2 * (attempt + 1))  # busy: wait and retry
                        continue
                    break  # other error: try the next model
        raise RuntimeError(last_error)
