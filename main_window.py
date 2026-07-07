"""
文档智能检查系统 - 主界面
提供文档上传、检查、结果展示的完整GUI
"""

import os
import sys
import threading
from pathlib import Path

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QFileDialog, QMessageBox, QProgressBar,
    QSplitter, QFrame, QGroupBox, QApplication, QStatusBar,
    QSizePolicy, QScrollArea
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QUrl
from PyQt5.QtGui import QFont, QDesktopServices, QIcon

from config import config_manager
from ai_client import ai_client
from theme import ThemeManager
from doc_reader import DocReader
from spell_checker import spell_checker
from contract_checker import contract_checker
from settings_dialog import SettingsDialog


class CheckWorker(QThread):
    """后台检查工作线程"""
    progress = pyqtSignal(str)
    finished = pyqtSignal(dict, str)  # result, check_type
    error = pyqtSignal(str)

    def __init__(self, content, check_type, party_name=None):
        super().__init__()
        self.content = content
        self.check_type = check_type
        self.party_name = party_name

    def run(self):
        try:
            if self.check_type == "spell":
                result = spell_checker.check(self.content, self.progress.emit)
                self.finished.emit(result, "spell")
            elif self.check_type == "contract":
                result = contract_checker.check(
                    self.content,
                    self.party_name,
                    self.progress.emit
                )
                self.finished.emit(result, "contract")
        except Exception as e:
            import traceback
            err_msg = str(e).replace('\n', ' ').strip()
            if not err_msg:
                err_msg = "未知错误，请检查API配置或重试"
            self.error.emit(err_msg)
            traceback.print_exc()


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.current_file = None
        self.current_content = ""
        self.spell_result = None
        self.contract_result = None
        self.worker = None

        self._init_ui()
        self._apply_theme()
        self._apply_font()

        # 自动加载上次文档
        if config_manager.get('ui.auto_load_last_doc', False):
            last_doc = config_manager.get('ui.last_doc_path', '')
            if last_doc and os.path.exists(last_doc):
                self._load_file(last_doc)

    def _init_ui(self):
        self.setWindowTitle("文档智能检查系统 v1.0")
        self.setMinimumSize(1100, 700)
        self.resize(
            config_manager.get('ui.window_width', 1200),
            config_manager.get('ui.window_height', 800)
        )

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(12, 12, 12, 12)

        # === 顶部工具栏 ===
        toolbar = QHBoxLayout()

        # 左侧按钮
        self.open_btn = QPushButton("打开文档")
        self.open_btn.clicked.connect(self._open_file)
        self.open_btn.setMinimumWidth(110)
        toolbar.addWidget(self.open_btn)

        self.clear_btn = QPushButton("清空")
        self.clear_btn.clicked.connect(self._clear_all)
        self.clear_btn.setMinimumWidth(80)
        toolbar.addWidget(self.clear_btn)

        toolbar.addStretch()

        # 右侧按钮
        self.settings_btn = QPushButton("模型配置")
        self.settings_btn.clicked.connect(self._open_settings)
        self.settings_btn.setMinimumWidth(100)
        toolbar.addWidget(self.settings_btn)

        self.check_btn = QPushButton("开始检查")
        self.check_btn.clicked.connect(self._start_check)
        self.check_btn.setMinimumWidth(120)
        self.check_btn.setProperty("class", "primary")
        self.check_btn.style().unpolish(self.check_btn)
        self.check_btn.style().polish(self.check_btn)
        toolbar.addWidget(self.check_btn)

        main_layout.addLayout(toolbar)

        # === 分隔线 ===
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(line)

        # === 进度条 ===
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        main_layout.addWidget(self.progress_bar)

        # === 主内容区（左右分割） ===
        splitter = QSplitter(Qt.Horizontal)

        # 左侧 - 文档预览
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        left_header = QHBoxLayout()
        self.file_label = QLabel("未打开文档")
        self.file_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        left_header.addWidget(self.file_label)
        left_header.addStretch()

        self.char_count_label = QLabel("")
        self.char_count_label.setStyleSheet("color: #888;")
        left_header.addWidget(self.char_count_label)

        left_layout.addLayout(left_header)

        self.doc_preview = QTextEdit()
        self.doc_preview.setReadOnly(True)
        self.doc_preview.setPlaceholderText(
            "请点击「打开文档」按钮选择需要检查的文档...\n\n"
            "支持格式: .txt / .docx / .pdf / .md / .html"
        )
        self.doc_preview.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 6px;
                padding: 10px;
                background: #fafafa;
                font-size: 13px;
                line-height: 1.6;
            }
        """)
        left_layout.addWidget(self.doc_preview)

        splitter.addWidget(left_widget)

        # 右侧 - 检查结果
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.result_label = QLabel("检查结果")
        self.result_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        right_layout.addWidget(self.result_label)

        # 使用QTextEdit显示HTML结果
        self.result_view = QTextEdit()
        self.result_view.setReadOnly(True)
        self.result_view.setPlaceholderText("检查结果将在此显示...")
        self.result_view.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 6px;
                padding: 10px;
                background: #ffffff;
                color: #333333;
                font-size: 13px;
            }
        """)
        right_layout.addWidget(self.result_view)

        # 导出按钮
        export_layout = QHBoxLayout()
        export_layout.addStretch()

        self.export_btn = QPushButton("导出报告")
        self.export_btn.clicked.connect(self._export_report)
        self.export_btn.setEnabled(False)
        self.export_btn.setProperty("class", "info")
        self.export_btn.style().unpolish(self.export_btn)
        self.export_btn.style().polish(self.export_btn)
        export_layout.addWidget(self.export_btn)

        right_layout.addLayout(export_layout)

        splitter.addWidget(right_widget)

        # 设置初始比例
        splitter.setSizes([500, 700])
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter)

        # === 状态栏 ===
        self.status_bar = QStatusBar()
        self.status_bar.showMessage("就绪 - 请先打开文档")
        self.setStatusBar(self.status_bar)

    def _apply_theme(self):
        """应用主题样式"""
        ThemeManager.apply_theme(self)

    def _apply_font(self):
        """应用字体设置"""
        font_family = config_manager.get('ui.font_family', 'Microsoft YaHei')
        font_size = config_manager.get('ui.font_size', 13)
        font = self.font()
        font.setFamily(font_family)
        font.setPointSize(font_size)
        QApplication.setFont(font)

    def _open_file(self):
        """打开文档文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择文档",
            "",
            f"文档文件 ({' '.join(['*' + ext for ext in DocReader.SUPPORTED_EXTENSIONS.keys()])});;所有文件 (*.*)"
        )
        if not file_path:
            return

        self._load_file(file_path)

    def _load_file(self, file_path):
        """加载文件内容"""
        self.status_bar.showMessage(f"正在加载: {os.path.basename(file_path)}...")

        success, content, error = DocReader.read_file(file_path)
        if not success:
            QMessageBox.critical(self, "读取失败", error)
            self.status_bar.showMessage("文件加载失败")
            return

        self.current_file = file_path
        self.current_content = content
        self.spell_result = None
        self.contract_result = None

        # 保存最后打开的文档路径
        config_manager.set('ui.last_doc_path', file_path)

        # 更新界面
        file_info = DocReader.get_file_info(file_path)
        self.file_label.setText(f"📄 {file_info['name']}")
        self.char_count_label.setText(
            f"类型: {file_info['type']} | 大小: {file_info['size_display']} | "
            f"字符数: {file_info['char_count']:,}"
        )

        # 显示预览（限制长度）
        preview = content[:5000]
        if len(content) > 5000:
            preview += f"\n\n... (共 {len(content):,} 字符，已截断预览)"
        self.doc_preview.setPlainText(preview)

        # 清空结果
        self.result_view.clear()
        self.result_view.setPlaceholderText("检查结果将在此显示...")
        self.export_btn.setEnabled(False)

        self.status_bar.showMessage(
            f"已加载: {file_info['name']} ({file_info['size_display']}) | "
            f"就绪，可开始检查"
        )

    def _clear_all(self):
        """清空所有内容"""
        self.current_file = None
        self.current_content = ""
        self.spell_result = None
        self.contract_result = None

        self.file_label.setText("📄 未打开文档")
        self.char_count_label.setText("")
        self.doc_preview.clear()
        self.doc_preview.setPlaceholderText(
            "请点击「打开文档」按钮选择需要检查的文档...\n\n"
            "支持格式: .txt / .docx / .pdf / .md / .html"
        )
        self.result_view.clear()
        self.result_view.setPlaceholderText("检查结果将在此显示...")
        self.export_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        self.status_bar.showMessage("就绪 - 请先打开文档")

    def _open_settings(self):
        """打开设置对话框"""
        dialog = SettingsDialog(self)
        if dialog.exec_():
            self._apply_theme()
            self._apply_font()
            self.status_bar.showMessage("配置已更新")

    def _start_check(self):
        """开始检查"""
        if not self.current_content:
            QMessageBox.warning(self, "提示", "请先打开文档")
            return

        # 检查配置
        api_key = config_manager.get('model.api_key', '')
        if not api_key:
            reply = QMessageBox.question(
                self, "未配置API Key",
                "请先配置大模型API Key才能进行检查。\n是否现在打开配置？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self._open_settings()
            return

        # 从配置读取检查类型
        do_spell = config_manager.get('check.spell_check', True)
        do_contract = config_manager.get('check.contract_check', True)
        check_types = []
        if do_spell:
            check_types.append("spell")
        if do_contract:
            check_types.append("contract")
        if not check_types:
            check_types = ["spell"]  # 至少检查一项

        party_name = config_manager.get('check.party_a_name', '甲方')

        # 禁用按钮
        self.check_btn.setEnabled(False)
        self.open_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.result_view.clear()

        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("正在检查...")

        # 启动检查
        self._run_checks(check_types, party_name)

    def _run_checks(self, check_types, party_name):
        """运行检查流程"""
        self.pending_checks = check_types.copy()
        self.total_checks = len(check_types)

        # 启动第一个检查
        self._run_next_check(party_name)

    def _run_next_check(self, party_name):
        """运行下一个检查"""
        if not self.pending_checks:
            self._on_all_checks_done()
            return

        check_type = self.pending_checks.pop(0)
        self.current_check_type = check_type

        if check_type == "spell":
            self.status_bar.showMessage("正在进行错别字/语法检查...")
            self.progress_bar.setFormat("正在进行错别字/语法检查...")
        else:
            self.status_bar.showMessage("正在进行合同法律审查...")
            self.progress_bar.setFormat("正在进行合同法律审查...")

        self.progress_bar.setRange(0, 0)  # 不确定进度

        self.worker = CheckWorker(self.current_content, check_type, party_name)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_check_finished)
        self.worker.error.connect(self._on_check_error)
        self.worker.start()

    def _on_progress(self, msg):
        """进度更新"""
        self.progress_bar.setFormat(msg)
        self.status_bar.showMessage(msg)

    def _on_check_finished(self, result, check_type):
        """检查完成"""
        if check_type == "spell":
            self.spell_result = result
        elif check_type == "contract":
            self.contract_result = result

        # 运行下一个检查
        self._run_next_check(config_manager.get('check.party_a_name', '甲方'))

    def _on_check_error(self, error_msg):
        """检查出错"""
        QMessageBox.warning(self, "检查出错", f"检查过程中出现错误:\n{error_msg}")
        self._on_all_checks_done()

    def _on_all_checks_done(self):
        """所有检查完成"""
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat("检查完成")

        # 恢复按钮
        self.check_btn.setEnabled(True)
        self.open_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)

        # 显示结果
        self._display_results()

        self.status_bar.showMessage("检查完成")
        # 隐藏进度条
        import time
        def hide_progress():
            time.sleep(2)
            self.progress_bar.setVisible(False)
        threading.Thread(target=hide_progress, daemon=True).start()

    def _display_results(self):
        """显示检查结果"""
        html_parts = []
        result_style = config_manager.get('ui.result_display_style', 'detailed')

        # 错别字检查结果
        if self.spell_result and self.spell_result.get("success"):
            html_parts.append(spell_checker.generate_html_report(self.spell_result, style=result_style))

        # 合同审查结果
        if self.contract_result and self.contract_result.get("success"):
            html_parts.append(contract_checker.generate_html_report(self.contract_result, style=result_style))

        if html_parts:
            separator = "<hr style='margin:20px 0;border:1px solid #e8e8e8;'>" if result_style == "compact" else "<hr style='margin:30px 0;border:1px dashed #ddd;'>"
            full_html = "<html><body>" + separator.join(html_parts) + "</body></html>"
            self.result_view.setHtml(full_html)
            self.export_btn.setEnabled(True)
        else:
            self.result_view.setHtml(
                "<div style='text-align:center;padding:40px;color:#e74c3c;'>"
                "<h3>检查未能完成</h3>"
                "<p>请检查API配置和网络连接后重试</p>"
                "</div>"
            )

    def _export_report(self):
        """导出报告"""
        if not self.spell_result and not self.contract_result:
            QMessageBox.warning(self, "提示", "没有可导出的报告")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出报告",
            "文档检查报告.html",
            "HTML文件 (*.html);;文本文件 (*.txt)"
        )
        if not file_path:
            return

        try:
            html_parts = []

            # 报告头部
            html_parts.append("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>文档智能检查报告</title>
</head>
<body>
""")

            if self.current_file:
                file_info = DocReader.get_file_info(self.current_file)
                html_parts.append(f"""
<div style="text-align:center;padding:20px;background:#2c3e50;color:white;border-radius:8px;margin-bottom:20px;">
    <h1>📋 文档智能检查报告</h1>
    <p>文件: {file_info['name']} | 类型: {file_info['type']} | 字符数: {file_info['char_count']:,}</p>
    <p>生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
</div>
""")

            result_style = config_manager.get('ui.result_display_style', 'detailed')
            if self.spell_result and self.spell_result.get("success"):
                html_parts.append(spell_checker.generate_html_report(self.spell_result, style=result_style))

            if self.contract_result and self.contract_result.get("success"):
                html_parts.append("<hr style='margin:30px 0;border:2px dashed #1890ff;'>")
                html_parts.append(contract_checker.generate_html_report(self.contract_result, style=result_style))

            html_parts.append("</body></html>")

            full_html = "\n".join(html_parts)

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(full_html)

            QMessageBox.information(self, "导出成功", f"报告已导出到:\n{file_path}")

            # 询问是否打开
            reply = QMessageBox.question(
                self, "打开报告",
                "是否在浏览器中打开报告？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                QDesktopServices.openUrl(QUrl.fromLocalFile(file_path))

        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"导出报告时出错:\n{str(e)}")

    def resizeEvent(self, event):
        """窗口大小改变时保存尺寸"""
        super().resizeEvent(event)
        # 延迟保存避免频繁写入
        config_manager.set('ui.window_width', self.width())
        config_manager.set('ui.window_height', self.height())

    def closeEvent(self, event):
        """关闭窗口"""
        config_manager.save()
        event.accept()
