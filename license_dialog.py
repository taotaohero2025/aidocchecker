"""
文档智能检查系统 - 授权激活对话框
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QGroupBox, QFormLayout, QMessageBox,
    QTextEdit, QApplication, QProgressBar
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont

from license_manager import license_manager, get_mac_address


class LicenseDialog(QDialog):
    """授权激活/状态对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("授权管理")
        self.setMinimumWidth(520)
        self.setMinimumHeight(400)
        self._init_ui()
        self._refresh_status()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # ── 顶部状态区 ──
        status_group = QGroupBox("授权状态")
        status_layout = QVBoxLayout(status_group)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("font-size: 14px; padding: 8px;")
        status_layout.addWidget(self.status_label)

        self.detail_label = QLabel()
        self.detail_label.setWordWrap(True)
        self.detail_label.setStyleSheet("color: #666; font-size: 12px;")
        status_layout.addWidget(self.detail_label)

        layout.addWidget(status_group)

        # ── 设备信息 ──
        info_group = QGroupBox("设备信息")
        info_layout = QFormLayout(info_group)

        self.mac_label = QLabel(get_mac_address())
        self.mac_label.setStyleSheet("font-family: 'Consolas', monospace; font-size: 14px;")
        self.mac_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        info_layout.addRow("本机MAC-ID:", self.mac_label)

        layout.addWidget(info_group)

        # ── 激活区域 ──
        activate_group = QGroupBox("激活授权码")
        activate_layout = QVBoxLayout(activate_group)

        hint_label = QLabel("请输入从软件提供方获取的授权码：")
        hint_label.setWordWrap(True)
        activate_layout.addWidget(hint_label)

        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("格式: DC-XXXX-XXXX-XXXX-XXXX-...")
        self.key_input.setStyleSheet(
            "font-family: 'Consolas', monospace; font-size: 13px; padding: 6px;"
        )
        activate_layout.addWidget(self.key_input)

        btn_layout = QHBoxLayout()
        self.activate_btn = QPushButton("激 活")
        self.activate_btn.clicked.connect(self._activate)
        self.activate_btn.setMinimumHeight(32)
        self.activate_btn.setProperty("class", "primary")
        self.activate_btn.style().unpolish(self.activate_btn)
        self.activate_btn.style().polish(self.activate_btn)
        btn_layout.addWidget(self.activate_btn)

        if license_manager.is_activated():
            self.deactivate_btn = QPushButton("清除授权")
            self.deactivate_btn.clicked.connect(self._deactivate)
            btn_layout.addWidget(self.deactivate_btn)

        btn_layout.addStretch()
        activate_layout.addLayout(btn_layout)

        layout.addWidget(activate_group)

        # ── 底部 ──
        layout.addStretch()

        close_layout = QHBoxLayout()
        close_layout.addStretch()
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        self.close_btn.setMinimumWidth(100)
        close_layout.addWidget(self.close_btn)
        layout.addLayout(close_layout)

    def _refresh_status(self):
        """刷新状态显示"""
        status = license_manager.get_status()

        if status == "activated":
            info = license_manager.get_license_info()
            self.status_label.setText("✅ 已授权 - 永久使用")
            self.status_label.setStyleSheet("font-size: 14px; color: #27ae60; font-weight: bold; padding: 8px;")
            if info:
                self.detail_label.setText(
                    f"激活时间: {info.get('activated_at', '')}\n"
                    f"到期日期: {info.get('expiry_date', '')}"
                )
            self.key_input.setEnabled(False)
            self.activate_btn.setEnabled(False)
        elif status == "trial":
            trial = license_manager.get_trial_info()
            self.status_label.setText(f"⏳ 试用期 - 剩余 {trial['days_left']} 天")
            self.status_label.setStyleSheet("font-size: 14px; color: #f39c12; font-weight: bold; padding: 8px;")
            self.detail_label.setText(
                f"首次使用: {trial['first_use_date']}\n"
                f"试用截止: {trial['trial_end_date']}\n"
                f"共 {trial['trial_days']} 天试用期"
            )
        else:
            self.status_label.setText("❌ 试用已过期")
            self.status_label.setStyleSheet("font-size: 14px; color: #e74c3c; font-weight: bold; padding: 8px;")
            trial = license_manager.get_trial_info()
            self.detail_label.setText(
                f"试用已于 {trial['trial_end_date']} 到期\n"
                f"请联系软件提供方获取授权码"
            )
            self.activate_btn.setStyleSheet(
                "QPushButton { background: #e74c3c; color: white; font-weight: bold; }"
            )

    def _activate(self):
        """激活授权码"""
        license_key = self.key_input.text().strip()
        if not license_key:
            QMessageBox.warning(self, "提示", "请输入授权码")
            return

        success, msg = license_manager.activate(license_key)
        if success:
            QMessageBox.information(self, "激活成功", f"🎉 {msg}\n\n授权码已成功激活！")
            self._refresh_status()
        else:
            QMessageBox.warning(self, "激活失败", msg)

    def _deactivate(self):
        """清除授权"""
        reply = QMessageBox.question(
            self, "确认",
            "清除授权后将恢复试用期状态。\n确定要清除吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            license_manager.deactivate()
            self._refresh_status()
            QMessageBox.information(self, "已清除", "授权信息已清除")


def show_license_dialog(parent=None):
    """便捷函数：显示授权对话框"""
    dialog = LicenseDialog(parent)
    dialog.exec_()
