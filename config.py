"""
文档智能检查系统 - 全局配置管理
支持错别字/语法检查和合同法律条款审查
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, Optional


# 获取应用数据目录（兼容打包后的路径）
def get_app_dir() -> Path:
    """获取应用数据目录"""
    if getattr(sys, 'frozen', False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent
    return base


APP_DIR = get_app_dir()
CONFIG_FILE = Path.home() / ".doc_checker_config.json"


# 默认配置
DEFAULT_CONFIG = {
    "model": {
        "provider": "openai",  # openai / azure / custom
        "api_key": "",
        "api_base": "https://api.openai.com/v1",
        "model_name": "gpt-4o",
        "temperature": 0.3,
        "max_tokens": 4096,
        "timeout": 60,
    },
    "check": {
        "spell_check": True,
        "grammar_check": True,
        "contract_check": True,
        "party_a_name": "甲方",  # 可自定义甲方名称
        "output_format": "html",  # html / markdown
    },
    "ui": {
        "language": "zh",
        "font_size": 13,
        "font_family": "Microsoft YaHei",
        "window_width": 1200,
        "window_height": 800,
        "theme": "light",
        "auto_load_last_doc": False,
        "last_doc_path": "",
        "result_display_style": "detailed",
    }
}

# 各提供商的默认API地址
PROVIDER_DEFAULTS = {
    "openai": {
        "api_base": "https://api.openai.com/v1",
        "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
    },
    "azure": {
        "api_base": "https://YOUR_RESOURCE.openai.azure.com",
        "models": ["gpt-4", "gpt-35-turbo"],
    },
    "deepseek": {
        "api_base": "https://api.deepseek.com/v1",
        "models": ["deepseek-chat", "deepseek-reasoner"],
    },
    "zhipu": {
        "api_base": "https://open.bigmodel.cn/api/paas/v4",
        "models": ["glm-4-plus", "glm-4-flash"],
    },
    "moonshot": {
        "api_base": "https://api.moonshot.cn/v1",
        "models": ["moonshot-v1-8k", "moonshot-v1-32k", "moonshot-v1-128k"],
    },
    "qwen": {
        "api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "models": ["qwen-plus", "qwen-max", "qwen-turbo"],
    },
    "custom": {
        "api_base": "http://localhost:8000/v1",
        "models": ["custom-model"],
    },
}


class ConfigManager:
    """配置管理器"""

    def __init__(self):
        self.config = DEFAULT_CONFIG.copy()
        self.load()

    def load(self):
        """从文件加载配置"""
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                # 深度合并配置
                self._deep_merge(self.config, saved)
        except Exception as e:
            print(f"加载配置失败: {e}")

    def save(self):
        """保存配置到文件"""
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def _deep_merge(self, base: dict, override: dict):
        """深度合并字典"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def get(self, key: str, default=None):
        """获取配置值，支持点号分隔的路径"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value

    def set(self, key: str, value):
        """设置配置值"""
        keys = key.split('.')
        target = self.config
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value

    def get_provider_models(self, provider: str = None) -> list:
        """获取提供商支持的模型列表"""
        if provider is None:
            provider = self.get('model.provider', 'openai')
        return PROVIDER_DEFAULTS.get(provider, {}).get('models', [])

    def get_provider_default_base(self, provider: str = None) -> str:
        """获取提供商的默认API地址"""
        if provider is None:
            provider = self.get('model.provider', 'openai')
        return PROVIDER_DEFAULTS.get(provider, {}).get('api_base', '')

    def test_config(self) -> tuple:
        """测试配置是否有效"""
        api_key = self.get('model.api_key', '')
        api_base = self.get('model.api_base', '')
        if not api_key:
            return False, "请先配置API Key"
        if not api_base:
            return False, "请先配置API地址"
        return True, "配置有效"


# 全局配置实例
config_manager = ConfigManager()
