"""
AI模型接口层 - 统一的大模型调用接口
支持所有OpenAI兼容的API端点（OpenAI、DeepSeek、智谱、月之暗面、通义千问等）
"""

import json
import time
from typing import Optional, Generator, Dict, Any
import requests

from config import config_manager


class AIClient:
    """AI模型客户端，支持所有OpenAI兼容API"""

    def __init__(self):
        self._update_config()

    def _update_config(self):
        """从配置管理器更新参数"""
        self.api_key = config_manager.get('model.api_key', '')
        self.api_base = config_manager.get('model.api_base', 'https://api.openai.com/v1')
        self.model_name = config_manager.get('model.model_name', 'gpt-4o')
        self.temperature = config_manager.get('model.temperature', 0.3)
        self.max_tokens = config_manager.get('model.max_tokens', 4096)
        self.timeout = config_manager.get('model.timeout', 60)
        # 确保API地址以/v1结尾且无尾部斜杠
        self.api_base = self.api_base.rstrip('/')
        if not self.api_base.endswith('/v1'):
            if '/v1' not in self.api_base:
                self.api_base += '/v1'

    def refresh_config(self):
        """刷新配置"""
        self._update_config()

    def _get_headers(self) -> dict:
        """构建请求头"""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

    def _build_payload(self, messages: list, stream: bool = False) -> dict:
        """构建请求体"""
        return {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": stream,
        }

    def chat(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        同步对话调用
        返回: {"success": bool, "content": str, "error": str, "usage": dict}
        """
        self._update_config()
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            url = f"{self.api_base}/chat/completions"
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=self._build_payload(messages),
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

            content = data['choices'][0]['message']['content']
            usage = data.get('usage', {})

            return {
                "success": True,
                "content": content,
                "error": None,
                "usage": usage,
            }
        except requests.exceptions.Timeout:
            return {"success": False, "content": "", "error": "请求超时，请检查网络或增加超时时间", "usage": {}}
        except requests.exceptions.ConnectionError:
            return {"success": False, "content": "", "error": "无法连接到API服务器，请检查API地址和网络", "usage": {}}
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP错误: {e.response.status_code}"
            try:
                err_detail = e.response.json()
                error_msg += f" - {err_detail.get('error', {}).get('message', str(err_detail))}"
            except:
                error_msg += f" - {e.response.text[:200]}"
            return {"success": False, "content": "", "error": error_msg, "usage": {}}
        except Exception as e:
            return {"success": False, "content": "", "error": f"未知错误: {str(e)}", "usage": {}}

    def chat_stream(self, system_prompt: str, user_prompt: str) -> Generator[str, None, None]:
        """
        流式对话调用
        """
        self._update_config()
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            url = f"{self.api_base}/chat/completions"
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=self._build_payload(messages, stream=True),
                timeout=self.timeout,
                stream=True,
            )
            response.raise_for_status()

            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data_str = line[6:]
                        if data_str.strip() == '[DONE]':
                            break
                        try:
                            data = json.loads(data_str)
                            delta = data['choices'][0].get('delta', {})
                            content = delta.get('content', '')
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue
        except Exception as e:
            yield f"\n[错误: {str(e)}]"

    def test_connection(self) -> tuple:
        """测试API连接"""
        self._update_config()
        if not self.api_key:
            return False, "请先配置API Key"

        try:
            url = f"{self.api_base}/chat/completions"
            response = requests.post(
                url,
                headers=self._get_headers(),
                json={
                    "model": self.model_name,
                    "messages": [{"role": "user", "content": "你好，请回复'连接成功'"}],
                    "max_tokens": 20,
                },
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
            content = data['choices'][0]['message']['content']
            return True, f"连接成功！模型回复: {content[:100]}"
        except requests.exceptions.Timeout:
            return False, "连接超时，请检查API地址和网络"
        except requests.exceptions.ConnectionError:
            return False, "无法连接API服务器，请检查API地址"
        except requests.exceptions.HTTPError as e:
            try:
                err = e.response.json()
                msg = err.get('error', {}).get('message', str(e))
            except:
                msg = str(e)
            return False, f"API错误 ({e.response.status_code}): {msg[:200]}"
        except Exception as e:
            return False, f"连接测试失败: {str(e)}"


# 全局客户端实例
ai_client = AIClient()
