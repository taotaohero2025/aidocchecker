"""
打包脚本 - 使用PyInstaller将应用打包成独立exe
运行方式: python build.py
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_pyinstaller():
    """检查PyInstaller是否安装"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False


def install_pyinstaller():
    """安装PyInstaller"""
    print("正在安装PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])


def clean_build():
    """清理之前的构建文件"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for d in dirs_to_clean:
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"已清理: {d}")

    # 清理.spec文件
    for f in Path('.').glob('*.spec'):
        if f.name != 'build.py':
            os.remove(f)
            print(f"已清理: {f}")


def build_exe():
    """构建exe"""
    print("=" * 60)
    print("文档智能检查系统 - 打包工具")
    print("=" * 60)

    # 检查PyInstaller
    if not check_pyinstaller():
        print("\n未检测到PyInstaller，正在安装...")
        install_pyinstaller()
        print("PyInstaller安装完成\n")

    # 安装依赖
    print("\n[1/4] 安装项目依赖...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
    ])

    # 清理旧构建
    print("\n[2/4] 清理旧构建文件...")
    clean_build()

    # 确定图标路径
    icon_path = os.path.join(os.path.dirname(__file__), "icon.ico")
    if not os.path.exists(icon_path):
        icon_path = None
        print("未找到icon.ico，将使用默认图标")

    # 构建命令
    print("\n[3/4] 开始打包...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=文档智能检查系统",
        "--windowed",  # 无控制台窗口
        "--onefile",  # 单文件模式
        "--clean",
        "--add-data", f"requirements.txt{os.pathsep}.",
    ]

    # 添加图标
    if icon_path:
        cmd.extend(["--icon", icon_path])

    # 添加隐藏导入
    hidden_imports = [
        "PyQt5",
        "PyQt5.QtCore",
        "PyQt5.QtGui",
        "PyQt5.QtWidgets",
        "requests",
        "docx",
        "PyPDF2",
        "json",
        "re",
        "os",
        "sys",
        "threading",
        "pathlib",
    ]
    for imp in hidden_imports:
        cmd.extend(["--hidden-import", imp])

    # 添加主脚本
    cmd.append("main.py")

    print(f"执行命令: {' '.join(cmd)}")
    subprocess.check_call(cmd)

    # 复制额外文件到dist目录
    print("\n[4/4] 复制额外文件...")
    dist_dir = Path("dist")

    # 创建使用说明
    readme_content = """# 文档智能检查系统

## 使用说明

### 首次使用
1. 双击运行「文档智能检查系统.exe」
2. 点击「模型配置」按钮
3. 选择大模型提供商并填写API Key
4. 点击「测试连接」确认配置正确
5. 保存配置后即可开始使用

### 功能说明

**错别字/语法检查**
- 自动检测文档中的错别字、语法错误
- 标注标点符号问题
- 提供修改建议

**合同法律审查**
- 检查合同条款完整性
- 识别法律风险点（高/中/低）
- 分析条款对甲方是否有利
- 提供谈判建议和底线条款

### 支持文档格式
- .txt 纯文本
- .docx Word文档
- .pdf PDF文档
- .md Markdown
- .html HTML文件

### 支持的大模型
- OpenAI (GPT-4o, GPT-4等)
- DeepSeek (深度求索)
- 智谱AI (GLM系列)
- 月之暗面 (Kimi)
- 通义千问 (阿里云)
- 其他OpenAI兼容API

### 注意事项
- 需要有效的API Key
- 文档越长，检查时间越长
- 合同审查结果仅供参考，重大合同请咨询专业律师
"""
    with open(dist_dir / "使用说明.txt", 'w', encoding='utf-8') as f:
        f.write(readme_content)

    print("\n" + "=" * 60)
    print("打包完成！")
    print(f"可执行文件位置: {dist_dir.absolute() / '文档智能检查系统.exe'}")
    print(f"使用说明: {dist_dir.absolute() / '使用说明.txt'}")
    print("=" * 60)


if __name__ == "__main__":
    try:
        build_exe()
    except subprocess.CalledProcessError as e:
        print(f"\n构建失败: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n发生错误: {e}")
        sys.exit(1)
