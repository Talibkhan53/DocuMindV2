import ollama
from app.exceptions import LLMError

class AIEngine:
    """Sends a prompt to a local Ollama model and returns the answer text."""

    def __init__(self, host: str, model_name: str,
                 temperature: float = 0.2, num_predict: int = 300,
                 timeout: float = 120) -> None:
        self.model_name = model_name
        self.options = {"temperature": temperature, "num_predict": num_predict}
        self.client = ollama.Client(host=host, timeout=timeout)

    def generate(self, prompt: str) -> str:
        try:
            response = self.client.chat(model=self.model_name,messages=[{"role":"user" , "content":prompt}])      # self.client.chat(model=..., messages=[{"role": "user", "content": prompt}], options=...)
        except Exception as exc:
            raise LLMError(f"Local LLM request failed: {exc}") from exc

        return response["message"]["content"]             # the text is in response["message"]["content"]