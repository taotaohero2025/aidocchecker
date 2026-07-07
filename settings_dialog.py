"""
模型配置对话框 - 让用户配置大模型参数
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QSpinBox, QDoubleSpinBox, QGroupBox,
    QFormLayout, QMessageBox, QTabWidget, QWidget, QCheckBox,
    QApplication
)
from PyQt5.QtCore import Qt

from config import config_manager, PROVIDER_DEFAULTS
from ai_client import ai_client
from theme import ThemeManager


class SettingsDialog(QDialog):
    """配置对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("模型配置")
        self.setMinimumWidth(600)
        self.setMinimumHeight(500)
        self._init_ui()
        self._load_config()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # 标签页
        tabs = QTabWidget()

        # === 模型配置标签页 ===
        model_tab = QWidget()
        model_layout = QVBoxLayout(model_tab)

        # 模型提供商组
        provider_group = QGroupBox("模型提供商")
        provider_form = QFormLayout()

        self.provider_combo = QComboBox()
        providers = list(PROVIDER_DEFAULTS.keys())
        provider_names = {
            "openai": "OpenAI (GPT系列)",
            "azure": "Azure OpenAI",
            "deepseek": "DeepSeek (深度求索)",
            "zhipu": "智谱AI (GLM系列)",
            "moonshot": "月之暗面 (Kimi)",
            "qwen": "通义千问 (阿里云)",
            "custom": "自定义兼容API",
        }
        for p in providers:
            self.provider_combo.addItem(provider_names.get(p, p), p)
        self.provider_combo.currentIndexChanged.connect(self._on_provider_changed)
        provider_form.addRow("提供商:", self.provider_combo)

        self.api_base_input = QLineEdit()
        self.api_base_input.setPlaceholderText("例如: https://api.openai.com/v1")
        provider_form.addRow("API地址:", self.api_base_input)

        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("请输入API Key")
        self.api_key_input.setEchoMode(QLineEdit.Password)
        provider_form.addRow("API Key:", self.api_key_input)

        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.setInsertPolicy(QComboBox.NoInsert)
        provider_form.addRow("模型名称:", self.model_combo)

        provider_group.setLayout(provider_form)
        model_layout.addWidget(provider_group)

        # 参数设置组
        param_group = QGroupBox("请求参数")
        param_form = QFormLayout()

        self.temp_spin = QDoubleSpinBox()
        self.temp_spin.setRange(0.0, 2.0)
        self.temp_spin.setSingleStep(0.1)
        self.temp_spin.setValue(0.3)
        self.temp_spin.setDecimals(2)
        param_form.addRow("温度 (Temperature):", self.temp_spin)

        self.max_tokens_spin = QSpinBox()
        self.max_tokens_spin.setRange(100, 128000)
        self.max_tokens_spin.setSingleStep(500)
        self.max_tokens_spin.setValue(4096)
        param_form.addRow("最大Token数:", self.max_tokens_spin)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(10, 300)
        self.timeout_spin.setValue(60)
        self.timeout_spin.setSuffix(" 秒")
        param_form.addRow("超时时间:", self.timeout_spin)

        param_group.setLayout(param_form)
        model_layout.addWidget(param_group)
        model_layout.addStretch()

        tabs.addTab(model_tab, "模型配置")

        # === 检查设置标签页 ===
        check_tab = QWidget()
        check_layout = QVBoxLayout(check_tab)

        check_group = QGroupBox("检查选项")
        check_form = QFormLayout()

        self.spell_check_cb = QCheckBox("启用文档错别字/语法检查")
        self.spell_check_cb.setChecked(True)
        check_form.addRow(self.spell_check_cb)

        self.contract_check_cb = QCheckBox("启用合同法律条款审查")
        self.contract_check_cb.setChecked(True)
        check_form.addRow(self.contract_check_cb)

        self.party_name_input = QLineEdit()
        self.party_name_input.setPlaceholderText("甲方（可自定义，如：买方、出租方等）")
        self.party_name_input.setText("甲方")
        check_form.addRow("我方身份:", self.party_name_input)

        self.output_format_combo = QComboBox()
        self.output_format_combo.addItems(["HTML报告", "Markdown文本"])
        check_form.addRow("输出格式:", self.output_format_combo)

        check_group.setLayout(check_form)
        check_layout.addWidget(check_group)
        check_layout.addStretch()

        tabs.addTab(check_tab, "检查设置")

        # === 界面设置标签页 ===
        ui_tab = QWidget()
        ui_layout = QVBoxLayout(ui_tab)

        # 主题设置组
        theme_group = QGroupBox("主题设置")
        theme_form = QFormLayout()

        self.theme_combo = QComboBox()
        self.theme_combo.addItem("浅色主题", "light")
        self.theme_combo.addItem("深色主题", "dark")
        theme_form.addRow("界面主题:", self.theme_combo)

        self.language_combo = QComboBox()
        self.language_combo.addItem("中文", "zh")
        self.language_combo.addItem("English", "en")
        theme_form.addRow("界面语言:", self.language_combo)

        theme_group.setLayout(theme_form)
        ui_layout.addWidget(theme_group)

        # 字体设置组
        font_group = QGroupBox("字体设置")
        font_form = QFormLayout()

        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 24)
        self.font_size_spin.setValue(13)
        font_form.addRow("字体大小:", self.font_size_spin)

        self.font_family_combo = QComboBox()
        self.font_family_combo.addItems([
            "Microsoft YaHei",
            "SimSun",
            "SimHei",
            "KaiTi",
            "FangSong",
            "Arial",
            "Times New Roman",
            "Courier New",
        ])
        font_form.addRow("字体族:", self.font_family_combo)

        font_group.setLayout(font_form)
        ui_layout.addWidget(font_group)

        # 行为设置组
        behavior_group = QGroupBox("行为设置")
        behavior_form = QFormLayout()

        self.auto_load_cb = QCheckBox("启动时自动加载上次打开的文档")
        self.auto_load_cb.setChecked(False)
        behavior_form.addRow(self.auto_load_cb)

        self.result_style_combo = QComboBox()
        self.result_style_combo.addItem("详细模式", "detailed")
        self.result_style_combo.addItem("紧凑模式", "compact")
        behavior_form.addRow("结果显示样式:", self.result_style_combo)

        behavior_group.setLayout(behavior_form)
        ui_layout.addWidget(behavior_group)

        ui_layout.addStretch()

        tabs.addTab(ui_tab, "界面设置")

        layout.addWidget(tabs)

        # 底部按钮
        btn_layout = QHBoxLayout()

        self.test_btn = QPushButton("测试连接")
        self.test_btn.clicked.connect(self._test_connection)
        self.test_btn.setProperty("class", "info")
        self.test_btn.style().unpolish(self.test_btn)
        self.test_btn.style().polish(self.test_btn)
        btn_layout.addWidget(self.test_btn)

        btn_layout.addStretch()

        self.save_btn = QPushButton("保存配置")
        self.save_btn.clicked.connect(self._save_config)
        self.save_btn.setProperty("class", "success")
        self.save_btn.style().unpolish(self.save_btn)
        self.save_btn.style().polish(self.save_btn)
        btn_layout.addWidget(self.save_btn)

        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        layout.addLayout(btn_layout)

    def _load_config(self):
        """加载当前配置到界面"""
        # 模型配置
        provider = config_manager.get('model.provider', 'openai')
        idx = self.provider_combo.findData(provider)
        if idx >= 0:
            self.provider_combo.setCurrentIndex(idx)

        self.api_base_input.setText(config_manager.get('model.api_base', ''))
        self.api_key_input.setText(config_manager.get('model.api_key', ''))
        self.temp_spin.setValue(config_manager.get('model.temperature', 0.3))
        self.max_tokens_spin.setValue(config_manager.get('model.max_tokens', 4096))
        self.timeout_spin.setValue(config_manager.get('model.timeout', 60))

        # 检查设置
        self.spell_check_cb.setChecked(config_manager.get('check.spell_check', True))
        self.contract_check_cb.setChecked(config_manager.get('check.contract_check', True))
        self.party_name_input.setText(config_manager.get('check.party_a_name', '甲方'))

        fmt = config_manager.get('check.output_format', 'html')
        self.output_format_combo.setCurrentIndex(0 if fmt == 'html' else 1)

        # 先更新模型列表，再用保存的模型名覆盖
        saved_model = config_manager.get('model.model_name', 'gpt-4o')
        self._update_model_list(preserve_model=saved_model)

        # 界面设置
        theme = config_manager.get('ui.theme', 'light')
        idx = self.theme_combo.findData(theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)

        language = config_manager.get('ui.language', 'zh')
        idx = self.language_combo.findData(language)
        if idx >= 0:
            self.language_combo.setCurrentIndex(idx)

        self.font_size_spin.setValue(config_manager.get('ui.font_size', 13))

        font_family = config_manager.get('ui.font_family', 'Microsoft YaHei')
        idx = self.font_family_combo.findText(font_family)
        if idx >= 0:
            self.font_family_combo.setCurrentIndex(idx)

        self.auto_load_cb.setChecked(config_manager.get('ui.auto_load_last_doc', False))

        result_style = config_manager.get('ui.result_display_style', 'detailed')
        idx = self.result_style_combo.findData(result_style)
        if idx >= 0:
            self.result_style_combo.setCurrentIndex(idx)

    def _on_provider_changed(self, idx):
        """提供商切换"""
        provider = self.provider_combo.currentData()
        if provider:
            # 更新API地址
            default_base = config_manager.get_provider_default_base(provider)
            self.api_base_input.setText(default_base)
            # 更新模型列表，保留当前已输入的模型名（用户可能自定义过）
            current_model = self.model_combo.currentText()
            self._update_model_list(preserve_model=current_model)

    def _update_model_list(self, preserve_model=None):
        """更新模型列表

        Args:
            preserve_model: 优先保留的模型名称。如果该名称在默认列表中则选中它，
                           否则将其插入列表并选中。
        """
        provider = self.provider_combo.currentData()
        if provider:
            models = config_manager.get_provider_models(provider)
            self.model_combo.clear()
            self.model_combo.addItems(models)

            if preserve_model:
                if preserve_model in models:
                    self.model_combo.setCurrentText(preserve_model)
                else:
                    # 用户自定义的模型名，插入到列表顶部并选中
                    self.model_combo.insertItem(0, preserve_model)
                    self.model_combo.setCurrentIndex(0)
            elif models:
                self.model_combo.setCurrentIndex(0)

    def _test_connection(self):
        """测试API连接"""
        # 临时保存当前参数用于测试
        self._apply_config_to_manager()

        self.test_btn.setEnabled(False)
        self.test_btn.setText("测试中...")
        QApplication.processEvents()

        success, msg = ai_client.test_connection()

        self.test_btn.setEnabled(True)
        self.test_btn.setText("测试连接")

        if success:
            QMessageBox.information(self, "连接成功", msg)
        else:
            QMessageBox.warning(self, "连接失败", msg)

    def _apply_config_to_manager(self):
        """将界面配置应用到配置管理器"""
        config_manager.set('model.provider', self.provider_combo.currentData())
        config_manager.set('model.api_base', self.api_base_input.text().strip())
        config_manager.set('model.api_key', self.api_key_input.text().strip())
        config_manager.set('model.model_name', self.model_combo.currentText().strip())
        config_manager.set('model.temperature', self.temp_spin.value())
        config_manager.set('model.max_tokens', self.max_tokens_spin.value())
        config_manager.set('model.timeout', self.timeout_spin.value())

        config_manager.set('check.spell_check', self.spell_check_cb.isChecked())
        config_manager.set('check.contract_check', self.contract_check_cb.isChecked())
        config_manager.set('check.party_a_name', self.party_name_input.text().strip() or '甲方')
        config_manager.set('check.output_format', 'html' if self.output_format_combo.currentIndex() == 0 else 'markdown')

        # 界面设置
        config_manager.set('ui.theme', self.theme_combo.currentData())
        config_manager.set('ui.language', self.language_combo.currentData())
        config_manager.set('ui.font_size', self.font_size_spin.value())
        config_manager.set('ui.font_family', self.font_family_combo.currentText())
        config_manager.set('ui.auto_load_last_doc', self.auto_load_cb.isChecked())
        config_manager.set('ui.result_display_style', self.result_style_combo.currentData())

    def _save_config(self):
        """保存配置"""
        # 验证必填项
        if not self.api_key_input.text().strip():
            QMessageBox.warning(self, "配置不完整", "请输入API Key")
            return
        if not self.api_base_input.text().strip():
            QMessageBox.warning(self, "配置不完整", "请输入API地址")
            return

        self._apply_config_to_manager()
        config_manager.save()
        ai_client.refresh_config()

        QMessageBox.information(self, "保存成功", "配置已保存！\n配置文件位置: ~/.doc_checker_config.json")
        self.accept()

    def closeEvent(self, event):
        """关闭事件 - 不保存"""
        event.accept()

