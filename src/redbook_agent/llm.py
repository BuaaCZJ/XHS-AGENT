from __future__ import annotations

import json
import urllib.error
import urllib.request


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, api_key: str, model: str = "deepseek-chat") -> None:
        if not api_key:
            raise LLMError("缺少 DEEPSEEK_API_KEY，请先在 .env 中配置。")
        self.api_key = api_key
        self.model = model
        self.endpoint = "https://api.deepseek.com/chat/completions"

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.endpoint,
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise LLMError(f"DeepSeek API 请求失败：HTTP {exc.code} {detail}") from exc
        except urllib.error.URLError as exc:
            raise LLMError(f"无法连接 DeepSeek API：{exc.reason}") from exc
        except TimeoutError as exc:
            raise LLMError("DeepSeek API 请求超时，请稍后重试。") from exc

        body = json.loads(raw)
        try:
            return body["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"DeepSeek API 返回格式异常：{raw}") from exc
