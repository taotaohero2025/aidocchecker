"""
文档智能检查系统 - 主入口
启动GUI应用程序
"""

import sys
import os

# 确保当前目录在Python路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt

from main_window import MainWindow
from config import config_manager


def check_dependencies():
    """检查依赖是否完整"""
    missing = []

    try:
        import PyQt5
    except ImportError:
        missing.append("PyQt5 - pip install PyQt5")

    try:
        import requests
    except ImportError:
        missing.append("requests - pip install requests")

    try:
        import docx
    except ImportError:
        missing.append("python-docx - pip install python-docx (用于Word文档支持)")

    try:
        import PyPDF2
    except ImportError:
        missing.append("PyPDF2 - pip install PyPDF2 (用于PDF文档支持)")

    return missing


def main():
    """主函数"""
    # 高DPI支持
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("文档智能检查系统")
    app.setOrganizationName("DocChecker")

    # 设置应用样式
    app.setStyle("Fusion")

    # 检查依赖
    missing = check_dependencies()
    if missing:
        msg = "以下依赖未安装，部分功能可能不可用：\n\n" + "\n".join(missing)
        msg += "\n\n建议运行: pip install -r requirements.txt"
        QMessageBox.warning(None, "依赖缺失", msg)

    # 创建主窗口
    window = MainWindow()
    window.show()

    # 首次运行提示
    if not config_manager.get('model.api_key'):
        QMessageBox.information(
            window,
            "欢迎使用",
            "欢迎使用文档智能检查系统！\n\n"
            "首次使用请先配置大模型API Key：\n"
            "1. 点击「模型配置」按钮\n"
            "2. 选择模型提供商并填写API Key\n"
            "3. 点击「测试连接」确认配置正确\n"
            "4. 保存配置后即可开始使用\n\n"
            "支持的大模型：\n"
            "- OpenAI (GPT-4o, GPT-4等)\n"
            "- DeepSeek (深度求索)\n"
            "- 智谱AI (GLM系列)\n"
            "- 月之暗面 (Kimi)\n"
            "- 通义千问 (阿里云)\n"
            "- 以及所有OpenAI兼容API"
        )

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
