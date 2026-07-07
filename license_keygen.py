"""
文档智能检查系统 - 授权码生成工具（供开发者使用）
根据用户MAC地址和到期日期生成授权码

使用方式:
    python license_keygen.py                          # 交互式
    python license_keygen.py <MAC_ID> <YYYY-MM-DD>    # 命令行
"""
import sys
from license_manager import generate_license_key


def interactive():
    """交互式生成"""
    print("=" * 50)
    print("  文档智能检查系统 - 授权码生成工具")
    print("=" * 50)
    print()

    machine_id = input("请输入设备MAC-ID (12位十六进制, 无分隔符): ").strip().upper()
    if not machine_id or len(machine_id) != 12:
        print("错误: MAC-ID必须为12位十六进制字符")
        return

    try:
        int(machine_id, 16)
    except ValueError:
        print("错误: MAC-ID包含非法字符（需为0-9, A-F）")
        return

    expiry = input("请输入到期日期 (YYYY-MM-DD): ").strip()
    if not expiry:
        print("错误: 请输入到期日期")
        return

    # 验证日期格式
    from datetime import datetime
    try:
        datetime.strptime(expiry, "%Y-%m-%d")
    except ValueError:
        print("错误: 日期格式无效，请使用 YYYY-MM-DD")
        return

    _generate_and_print(machine_id, expiry)


def _generate_and_print(machine_id, expiry):
    """生成并打印授权码"""
    key = generate_license_key(machine_id, expiry)
    print()
    print("=" * 50)
    print("  授权码生成成功！")
    print("=" * 50)
    print()
    print(f"  设备ID:  {machine_id}")
    print(f"  有效至:  {expiry}")
    print()
    print(f"  授权码:  {key}")
    print()
    print("=" * 50)
    print("  请将此授权码发送给用户进行激活")
    print("=" * 50)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        # 命令行模式
        mac_id = sys.argv[1].upper()
        expiry_date = sys.argv[2]
        _generate_and_print(mac_id, expiry_date)
    elif len(sys.argv) == 1:
        interactive()
    else:
        print("用法:")
        print(f"  python {sys.argv[0]}                          # 交互式")
        print(f"  python {sys.argv[0]} <MAC-ID> <YYYY-MM-DD>   # 命令行")
