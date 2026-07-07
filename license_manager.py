"""
文档智能检查系统 - 授权管理模块
支持MAC地址绑定、试用期控制和授权码激活
"""
import os
import hashlib
import hmac
import base64
import uuid
import json
import time
from datetime import datetime, timedelta
from pathlib import Path


# ── 密钥（编译后内嵌于exe中）──
_SECRET = b"DocChecker-2024-License-Internal-Key-v2.1"

# 试用天数
TRIAL_DAYS = 30

# 授权文件路径
LICENSE_FILE = Path.home() / ".doc_checker_license.json"


def get_mac_address():
    """获取主网卡MAC地址（去冒号大写）"""
    node = uuid.getnode()
    mac = ':'.join(['{:02x}'.format((node >> elements) & 0xff)
                    for elements in range(0, 8 * 6, 8)][::-1])
    return mac.replace(':', '').replace('-', '').upper()


def _derive_key():
    """从密钥派生加密密钥"""
    return hashlib.sha256(_SECRET).digest()


def _xor_crypt(data: bytes, key: bytes) -> bytes:
    """XOR对称加解密"""
    return bytes(d ^ key[i % len(key)] for i, d in enumerate(data))


def generate_license_key(machine_id: str, expiry_date_str: str):
    """
    根据机器ID和到期日期生成授权码（供开发者在keygen中使用）

    Args:
        machine_id: 12位十六进制MAC地址（无分隔符）
        expiry_date_str: 到期日期 YYYY-MM-DD

    Returns:
        格式化授权码字符串，如 DC-A1B2-C3D4-E5F6-G7H8
    """
    # 构造载荷
    payload = json.dumps({
        "mid": machine_id.upper(),
        "exp": expiry_date_str,
        "ver": "2",
        "ts": int(time.time())
    }, separators=(',', ':')).encode('utf-8')

    # 加密
    key = _derive_key()
    encrypted = _xor_crypt(payload, key)

    # HMAC签名用于完整性校验
    sig = hmac.new(key, encrypted, hashlib.sha256).digest()[:8]
    bundle = encrypted + sig

    # Base32编码（便于手动输入）
    encoded = base64.b32encode(bundle).decode('ascii').rstrip('=')

    # 每4个字符一组，用 '-' 分隔
    groups = [encoded[i:i+4] for i in range(0, len(encoded), 4)]
    return "DC-" + "-".join(groups)


def validate_license_key(license_key: str):
    """
    校验授权码有效性

    Returns:
        (is_valid: bool, message: str, expiry_date: datetime|None)
    """
    if not license_key:
        return False, "未输入授权码", None

    try:
        # 去除前缀和分隔符
        raw = license_key.strip()
        if raw.upper().startswith("DC-"):
            raw = raw[3:]
        raw = raw.replace('-', '').replace(' ', '').upper()

        # Base32解码（补齐padding）
        padding = 8 - (len(raw) % 8)
        if padding != 8:
            raw += '=' * padding
        bundle = base64.b32decode(raw)

        # 分离载荷和签名
        if len(bundle) < 9:
            return False, "授权码格式无效", None

        encrypted = bundle[:-8]
        sig = bundle[-8:]

        # 校验签名
        key = _derive_key()
        expected_sig = hmac.new(key, encrypted, hashlib.sha256).digest()[:8]
        if not hmac.compare_digest(sig, expected_sig):
            return False, "授权码校验失败（签名不匹配）", None

        # 解密载荷
        payload_bytes = _xor_crypt(encrypted, key)
        payload = json.loads(payload_bytes.decode('utf-8'))

        # 校验设备ID
        current_mid = get_mac_address()
        license_mid = payload.get("mid", "")
        if current_mid != license_mid:
            return False, (
                f"授权码与当前设备不匹配\n\n"
                f"本机ID: {current_mid}\n"
                f"授权ID: {license_mid}"
            ), None

        # 校验有效期
        expiry_str = payload.get("exp", "")
        if not expiry_str:
            return False, "授权码缺少有效期信息", None

        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d")
        now = datetime.now()

        if now > expiry_date:
            days_overdue = (now - expiry_date).days
            return False, f"授权码已过期（{days_overdue}天前到期）", expiry_date

        days_left = (expiry_date - now).days
        return True, f"授权有效（剩余 {days_left} 天）", expiry_date

    except json.JSONDecodeError:
        return False, "授权码解析失败", None
    except Exception as e:
        return False, f"授权码校验异常: {e}", None


class LicenseManager:
    """授权状态管理器"""

    def __init__(self):
        self._data = self._load()

    def _load(self):
        try:
            if LICENSE_FILE.exists():
                with open(LICENSE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save(self):
        try:
            with open(LICENSE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    # ── 激活状态 ──

    def is_activated(self):
        """是否已激活有效授权码"""
        key = self._data.get("license_key", "")
        if not key:
            return False
        valid, _, _ = validate_license_key(key)
        return valid

    def activate(self, license_key: str):
        """
        激活授权码

        Returns:
            (success: bool, message: str)
        """
        valid, msg, expiry = validate_license_key(license_key)
        if valid:
            self._data["license_key"] = license_key
            self._data["activated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._data["expiry_date"] = expiry.strftime("%Y-%m-%d") if expiry else ""
            self._save()
        return valid, msg

    def deactivate(self):
        """清除授权信息（恢复试用）"""
        self._data.pop("license_key", None)
        self._data.pop("activated_at", None)
        self._data.pop("expiry_date", None)
        self._save()

    def get_license_info(self):
        """获取当前授权信息"""
        if not self.is_activated():
            return None
        return {
            "license_key": self._data.get("license_key", ""),
            "activated_at": self._data.get("activated_at", ""),
            "expiry_date": self._data.get("expiry_date", ""),
        }

    # ── 试用期 ──

    def get_trial_info(self):
        """
        获取试用信息

        Returns:
            dict with keys: first_use_date, trial_end_date, days_left, is_expired, trial_days
        """
        first_use = self._data.get("first_use_date")

        if not first_use:
            first_use = datetime.now().strftime("%Y-%m-%d")
            self._data["first_use_date"] = first_use
            self._save()

        first_date = datetime.strptime(first_use, "%Y-%m-%d")
        trial_end = first_date + timedelta(days=TRIAL_DAYS)
        now = datetime.now()

        days_left = (trial_end - now).days
        is_expired = days_left < 0

        return {
            "first_use_date": first_use,
            "trial_end_date": trial_end.strftime("%Y-%m-%d"),
            "days_left": max(0, days_left),
            "is_expired": is_expired,
            "trial_days": TRIAL_DAYS,
        }

    def get_machine_id(self):
        """获取当前设备ID"""
        return get_mac_address()

    # ── 综合状态 ──

    def get_status(self):
        """
        获取整体授权状态

        Returns: 'activated' | 'trial' | 'expired'
        """
        if self.is_activated():
            return "activated"
        trial = self.get_trial_info()
        if trial["is_expired"]:
            return "expired"
        return "trial"

    def can_use(self):
        """当前是否可以使用软件"""
        return self.get_status() in ("activated", "trial")

    def status_text(self):
        """获取状态描述文本"""
        status = self.get_status()
        if status == "activated":
            info = self.get_license_info()
            if info:
                return f"已授权 (到期: {info['expiry_date']})"
            return "已授权"
        elif status == "trial":
            trial = self.get_trial_info()
            return f"试用中 (剩余 {trial['days_left']} 天)"
        else:
            return "试用已过期 - 请输入授权码"


# 全局实例
license_manager = LicenseManager()
