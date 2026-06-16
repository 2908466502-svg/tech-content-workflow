"""
LLM API 客户端
使用 urllib 调用 DeepSeek (OpenAI 兼容接口) 和 OpenAI DALL-E API
零额外依赖，仅使用 Python 标准库
"""
import json
import urllib.request
import urllib.error
from typing import Optional

from .config import Config


class LLMClient:
    """DeepSeek / OpenAI 兼容的 LLM 调用客户端"""

    def __init__(self):
        self.api_key = Config.DEEPSEEK_API_KEY
        self.base_url = Config.DEEPSEEK_BASE_URL
        self.model = Config.DEEPSEEK_MODEL

    def chat(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> Optional[str]:
        """
        调用 DeepSeek Chat API
        返回生成的文本，失败返回 None
        """
        if not self.api_key:
            print("  ❌ DEEPSEEK_API_KEY 未设置")
            print("  💡 请设置环境变量：$env:DEEPSEEK_API_KEY = 'your-key-here'")
            return None

        temperature = temperature if temperature is not None else Config.TEMPERATURE
        max_tokens = max_tokens if max_tokens is not None else Config.MAX_TOKENS

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        return self._call_api(payload)

    def _call_api(self, payload: dict) -> Optional[str]:
        """底层 API 调用"""
        url = f"{self.base_url}/chat/completions"
        data = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            print(f"  ❌ API HTTP {e.code} 错误：{body[:300]}")
            return None
        except urllib.error.URLError as e:
            print(f"  ❌ 网络错误：{e.reason}")
            print("  💡 请检查网络连接和 API 地址")
            return None
        except Exception as e:
            print(f"  ❌ 未知错误：{e}")
            return None


class ImageClient:
    """OpenAI DALL-E 3 图片生成客户端"""

    def __init__(self):
        self.api_key = Config.OPENAI_API_KEY
        self.base_url = Config.OPENAI_BASE_URL

    def generate(
        self,
        prompt: str,
        size: str = None,
        quality: str = None,
        output_path: str = None,
    ) -> Optional[str]:
        """
        调用 DALL-E 3 生成图片
        返回保存的图片路径，失败返回 None
        """
        if not self.api_key:
            print("  ❌ OPENAI_API_KEY 未设置")
            print("  💡 请设置环境变量：$env:OPENAI_API_KEY = 'your-key-here'")
            return None

        size = size or Config.IMAGE_SIZE
        quality = quality or Config.IMAGE_QUALITY

        payload = {
            "model": Config.IMAGE_MODEL,
            "prompt": prompt,
            "n": 1,
            "size": size,
            "quality": quality,
        }

        url = f"{self.base_url}/images/generations"
        data = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                image_url = result["data"][0]["url"]
                return self._download_image(image_url, output_path)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            print(f"  ❌ DALL-E API HTTP {e.code} 错误：{body[:300]}")
            return None
        except urllib.error.URLError as e:
            print(f"  ❌ 网络错误：{e.reason}")
            return None
        except Exception as e:
            print(f"  ❌ 未知错误：{e}")
            return None

    def _download_image(self, url: str, output_path: str = None) -> Optional[str]:
        """下载图片到本地"""
        if not output_path:
            from pathlib import Path
            Config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
            output_path = str(Config.IMAGES_DIR / "cover.png")

        try:
            urllib.request.urlretrieve(url, output_path)
            return output_path
        except Exception as e:
            print(f"  ❌ 下载图片失败：{e}")
            return None
