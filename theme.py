"""
主题管理模块 - 提供浅色/深色商务风QSS样式表
主色调：白色 + 蓝色（#1890ff）清新商务风
"""

from config import config_manager


# ============ 浅色主题 QSS ============
LIGHT_THEME = """
/* ===== 全局 ===== */
QMainWindow {
    background-color: #f5f7fa;
    font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
}

QWidget {
    font-size: 13px;
    color: #333333;
}

/* ===== 按钮 ===== */
QPushButton {
    padding: 6px 16px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background-color: #ffffff;
    color: #333333;
    font-size: 13px;
}

QPushButton:hover {
    border-color: #1890ff;
    color: #1890ff;
    background-color: #e6f7ff;
}

QPushButton:pressed {
    background-color: #bae7ff;
}

QPushButton:disabled {
    background-color: #f5f5f5;
    color: #bfbfbf;
    border-color: #d9d9d9;
}

/* 主要按钮（绿色 - 开始检查） */
QPushButton[class="primary"] {
    background-color: #1890ff;
    color: white;
    border: none;
    font-weight: bold;
    padding: 8px 24px;
}

QPushButton[class="primary"]:hover {
    background-color: #40a9ff;
    color: white;
}

QPushButton[class="primary"]:disabled {
    background-color: #91d5ff;
    color: rgba(255,255,255,0.7);
}

/* 成功按钮（绿色 - 保存） */
QPushButton[class="success"] {
    background-color: #52c41a;
    color: white;
    border: none;
    font-weight: bold;
    padding: 8px 24px;
}

QPushButton[class="success"]:hover {
    background-color: #73d13d;
    color: white;
}

/* 信息按钮（蓝色 - 测试连接） */
QPushButton[class="info"] {
    background-color: #1890ff;
    color: white;
    border: none;
    padding: 8px 20px;
}

QPushButton[class="info"]:hover {
    background-color: #40a9ff;
    color: white;
}

/* ===== 工具栏 ===== */
QToolBar {
    background-color: #ffffff;
    border-bottom: 1px solid #e8e8e8;
    padding: 4px;
    spacing: 6px;
}

/* ===== 分组框 ===== */
QGroupBox {
    font-size: 14px;
    font-weight: bold;
    color: #333333;
    border: 1px solid #e8e8e8;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 8px;
    background-color: #ffffff;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top-left;
    padding: 0 8px;
    color: #1890ff;
}

/* ===== 输入框 ===== */
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox {
    padding: 6px 10px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background-color: #ffffff;
    color: #333333;
    font-size: 13px;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #1890ff;
    outline: none;
}

QLineEdit:disabled, QTextEdit:disabled {
    background-color: #f5f5f5;
    color: #bfbfbf;
}

/* ===== 下拉框 ===== */
QComboBox {
    padding: 5px 10px;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #999999;
}

QComboBox QAbstractItemView {
    border: 1px solid #e8e8e8;
    background-color: #ffffff;
    selection-background-color: #e6f7ff;
    selection-color: #1890ff;
}

/* ===== 复选框 ===== */
QCheckBox {
    spacing: 6px;
    font-size: 13px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #d9d9d9;
    border-radius: 3px;
    background-color: #ffffff;
}

QCheckBox::indicator:checked {
    background-color: #1890ff;
    border-color: #1890ff;
    image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iMTIiIHZpZXdCb3g9IjAgMCAxMiAxMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDNMNC43NSA4LjI1TDIgNS41IiBzdHJva2U9IndoaXRlIiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPgo8L3N2Zz4K);
}

QCheckBox::indicator:disabled {
    background-color: #f5f5f5;
}

/* ===== 单选按钮 ===== */
QRadioButton {
    spacing: 6px;
    font-size: 13px;
}

QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #d9d9d9;
    border-radius: 8px;
    background-color: #ffffff;
}

QRadioButton::indicator:checked {
    border-color: #1890ff;
    background-color: #ffffff;
}

QRadioButton::indicator:checked:after {
    content: "";
    display: block;
    width: 8px;
    height: 8px;
    border-radius: 4px;
    background-color: #1890ff;
    margin: 3px;
}

/* ===== 标签页 ===== */
QTabWidget::pane {
    border: 1px solid #e8e8e8;
    border-radius: 8px;
    background-color: #ffffff;
    margin-top: 4px;
}

QTabBar::tab {
    padding: 8px 20px;
    margin-right: 2px;
    border: none;
    border-bottom: 2px solid transparent;
    background-color: transparent;
    color: #666666;
    font-size: 13px;
}

QTabBar::tab:selected {
    color: #1890ff;
    border-bottom-color: #1890ff;
    font-weight: bold;
}

QTabBar::tab:hover {
    color: #1890ff;
    background-color: #e6f7ff;
}

/* ===== 进度条 ===== */
QProgressBar {
    border: none;
    border-radius: 4px;
    background-color: #f0f0f0;
    height: 8px;
    text-align: center;
    font-size: 11px;
    color: #999999;
}

QProgressBar::chunk {
    background-color: #1890ff;
    border-radius: 4px;
}

/* ===== 状态栏 ===== */
QStatusBar {
    background-color: #ffffff;
    border-top: 1px solid #e8e8e8;
    padding: 2px 8px;
    color: #666666;
    font-size: 12px;
}

/* ===== 滚动条 ===== */
QScrollBar:vertical {
    width: 8px;
    background-color: transparent;
}

QScrollBar::handle:vertical {
    background-color: #d9d9d9;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #bfbfbf;
}

QScrollBar:horizontal {
    height: 8px;
    background-color: transparent;
}

QScrollBar::handle:horizontal {
    background-color: #d9d9d9;
    border-radius: 4px;
    min-width: 30px;
}

/* ===== 分隔线 ===== */
QFrame[frameShape="4"] {  /* HLine */
    border: none;
    border-top: 1px solid #e8e8e8;
}

/* ===== 对话框 ===== */
QDialog {
    background-color: #f5f7fa;
}

/* ===== 消息框 ===== */
QMessageBox {
    background-color: #ffffff;
}

/* ===== 滑块（SpinBox） ===== */
QSpinBox, QDoubleSpinBox {
    padding: 5px 10px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background-color: #ffffff;
}

QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {
    width: 0;
    border: none;
}

/* ===== 标签 ===== */
QLabel {
    color: #333333;
    font-size: 13px;
}

QLabel[class="title"] {
    font-size: 16px;
    font-weight: bold;
    color: #1890ff;
}

QLabel[class="subtitle"] {
    font-size: 14px;
    font-weight: bold;
    color: #333333;
}
"""


# ============ 深色主题 QSS ============
DARK_THEME = """
/* ===== 全局 ===== */
QMainWindow {
    background-color: #1a1a2e;
    font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
}

QWidget {
    font-size: 13px;
    color: #e0e0e0;
}

/* ===== 按钮 ===== */
QPushButton {
    padding: 6px 16px;
    border: 1px solid #3a3a5c;
    border-radius: 6px;
    background-color: #2d2d4a;
    color: #e0e0e0;
    font-size: 13px;
}

QPushButton:hover {
    border-color: #1890ff;
    color: #ffffff;
    background-color: #3a3a6a;
}

QPushButton:pressed {
    background-color: #1890ff;
}

QPushButton:disabled {
    background-color: #252540;
    color: #666666;
    border-color: #3a3a5c;
}

/* 主要按钮 */
QPushButton[class="primary"] {
    background-color: #1890ff;
    color: white;
    border: none;
    font-weight: bold;
    padding: 8px 24px;
}

QPushButton[class="primary"]:hover {
    background-color: #40a9ff;
    color: white;
}

QPushButton[class="primary"]:disabled {
    background-color: #0d4a80;
    color: rgba(255,255,255,0.5);
}

/* 成功按钮 */
QPushButton[class="success"] {
    background-color: #52c41a;
    color: white;
    border: none;
    font-weight: bold;
    padding: 8px 24px;
}

QPushButton[class="success"]:hover {
    background-color: #73d13d;
    color: white;
}

/* 信息按钮 */
QPushButton[class="info"] {
    background-color: #1890ff;
    color: white;
    border: none;
    padding: 8px 20px;
}

QPushButton[class="info"]:hover {
    background-color: #40a9ff;
    color: white;
}

/* ===== 分组框 ===== */
QGroupBox {
    font-size: 14px;
    font-weight: bold;
    color: #e0e0e0;
    border: 1px solid #3a3a5c;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 8px;
    background-color: #252540;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top-left;
    padding: 0 8px;
    color: #40a9ff;
}

/* ===== 输入框 ===== */
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox {
    padding: 6px 10px;
    border: 1px solid #3a3a5c;
    border-radius: 6px;
    background-color: #1e1e35;
    color: #e0e0e0;
    font-size: 13px;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #1890ff;
    outline: none;
}

QLineEdit:disabled, QTextEdit:disabled {
    background-color: #252540;
    color: #666666;
}

/* ===== 下拉框 ===== */
QComboBox {
    padding: 5px 10px;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #999999;
}

QComboBox QAbstractItemView {
    border: 1px solid #3a3a5c;
    background-color: #252540;
    selection-background-color: #1890ff;
    selection-color: #ffffff;
    color: #e0e0e0;
}

/* ===== 复选框 ===== */
QCheckBox {
    spacing: 6px;
    font-size: 13px;
    color: #e0e0e0;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #3a3a5c;
    border-radius: 3px;
    background-color: #1e1e35;
}

QCheckBox::indicator:checked {
    background-color: #1890ff;
    border-color: #1890ff;
}

/* ===== 单选按钮 ===== */
QRadioButton {
    spacing: 6px;
    font-size: 13px;
    color: #e0e0e0;
}

QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #3a3a5c;
    border-radius: 8px;
    background-color: #1e1e35;
}

QRadioButton::indicator:checked {
    border-color: #1890ff;
}

/* ===== 标签页 ===== */
QTabWidget::pane {
    border: 1px solid #3a3a5c;
    border-radius: 8px;
    background-color: #252540;
    margin-top: 4px;
}

QTabBar::tab {
    padding: 8px 20px;
    margin-right: 2px;
    border: none;
    border-bottom: 2px solid transparent;
    background-color: transparent;
    color: #a0a0c0;
    font-size: 13px;
}

QTabBar::tab:selected {
    color: #40a9ff;
    border-bottom-color: #1890ff;
    font-weight: bold;
}

QTabBar::tab:hover {
    color: #40a9ff;
    background-color: #2d2d4a;
}

/* ===== 进度条 ===== */
QProgressBar {
    border: none;
    border-radius: 4px;
    background-color: #2d2d4a;
    height: 8px;
    text-align: center;
    font-size: 11px;
    color: #a0a0c0;
}

QProgressBar::chunk {
    background-color: #1890ff;
    border-radius: 4px;
}

/* ===== 状态栏 ===== */
QStatusBar {
    background-color: #252540;
    border-top: 1px solid #3a3a5c;
    padding: 2px 8px;
    color: #a0a0c0;
    font-size: 12px;
}

/* ===== 滚动条 ===== */
QScrollBar:vertical {
    width: 8px;
    background-color: transparent;
}

QScrollBar::handle:vertical {
    background-color: #3a3a5c;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #4a4a6a;
}

QScrollBar:horizontal {
    height: 8px;
    background-color: transparent;
}

QScrollBar::handle:horizontal {
    background-color: #3a3a5c;
    border-radius: 4px;
    min-width: 30px;
}

/* ===== 分隔线 ===== */
QFrame[frameShape="4"] {
    border: none;
    border-top: 1px solid #3a3a5c;
}

/* ===== 对话框 ===== */
QDialog {
    background-color: #1a1a2e;
}

/* ===== 消息框 ===== */
QMessageBox {
    background-color: #252540;
}

/* ===== 滑块 ===== */
QSpinBox, QDoubleSpinBox {
    padding: 5px 10px;
    border: 1px solid #3a3a5c;
    border-radius: 6px;
    background-color: #1e1e35;
    color: #e0e0e0;
}

QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {
    width: 0;
    border: none;
}

/* ===== 标签 ===== */
QLabel {
    color: #e0e0e0;
    font-size: 13px;
}

QLabel[class="title"] {
    font-size: 16px;
    font-weight: bold;
    color: #40a9ff;
}

QLabel[class="subtitle"] {
    font-size: 14px;
    font-weight: bold;
    color: #e0e0e0;
}
"""


class ThemeManager:
    """主题管理器"""

    @staticmethod
    def get_stylesheet(theme: str = None) -> str:
        """获取指定主题的QSS样式表
        Args:
            theme: 'light' 或 'dark'，为 None 时从配置读取
        Returns:
            QSS样式表字符串
        """
        if theme is None:
            theme = config_manager.get('ui.theme', 'light')
        if theme == 'dark':
            return DARK_THEME
        return LIGHT_THEME

    @staticmethod
    def apply_theme(widget, theme: str = None):
        """应用主题到指定部件
        Args:
            widget: 要应用主题的QWidget
            theme: 'light' 或 'dark'
        """
        stylesheet = ThemeManager.get_stylesheet(theme)
        widget.setStyleSheet(stylesheet)

    @staticmethod
    def get_is_dark(theme: str = None) -> bool:
        """判断当前是否为深色主题"""
        if theme is None:
            theme = config_manager.get('ui.theme', 'light')
        return theme == 'dark'
