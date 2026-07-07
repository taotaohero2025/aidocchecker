# 📋 文档智能检查系统 (AiDocChecker)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![PyQt5](https://img.shields.io/badge/GUI-PyQt5-green.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

基于大语言模型（LLM）的智能文档检查桌面应用，支持**错别字/语法校对**与**合同法律条款审查**两大核心功能，帮助用户快速发现文档中的文字错误和法律风险。

---

## ✨ 功能亮点

### 1. 🔍 智能错别字与语法检查
- **错别字检测** — 识别同音字、形近字误用（如 的/地/得、在/再、做/作）
- **语法分析** — 发现搭配不当、成分残缺、语序不当等问题
- **标点校对** — 检测中英文标点混用、标点缺失、引号不匹配
- **表达优化** — 标记重复啰嗦、歧义表达、口语化语句
- **数字格式** — 检查日期格式、数字大小写混用

### 2. 📝 合同法律条款审查
- **条款完整性检查** — 自动识别合同必备条款是否齐全
- **法律风险评估** — 按高/中/低风险分级，标注关键风险点
- **利益偏向分析** — 从甲方/乙方视角分析有利/不利条款
- **缺失条款提醒** — 列出缺失的关键条款并给出补充建议
- **修改建议生成** — 针对不合理条款提供具体的修改建议
- **法律依据索引** — 自动关联适用的法律法规

### 3. 🎨 优质交互体验
- **多格式支持** — 支持 `.txt` / `.docx` / `.pdf` / `.md` / `.html`
- **长文档处理** — 自动分段处理，支持大型文档
- **可视化报告** — 以 HTML 格式生成彩色检查报告
- **双主题** — 内置浅色/深色主题，自由切换
- **一键导出** — 检查结果可导出为 HTML 文件

---

## ⚙️ 技术架构

```
┌─────────────────────────────────────────────┐
│              PyQt5 GUI 桌面应用               │
│     (main_window.py / settings_dialog.py)    │
├───────────────┬─────────────────────────────┤
│  错别字检查器  │      合同审查器              │
│ (spell_checker)│   (contract_checker)        │
├───────────────┴─────────────────────────────┤
│           AI Client (ai_client.py)           │
│     统一 API 接口 / OpenAI 兼容协议           │
├─────────────────────────────────────────────┤
│              LLM 模型层                      │
│   GPT-4o │ DeepSeek │ GLM │ Kimi │ 通义千问  │
└─────────────────────────────────────────────┘
```

- **GUI 框架**：PyQt5 + 自定义 QSS 样式表
- **AI 接口**：通过 OpenAI 兼容 API 调用大模型
- **文档解析**：python-docx（Word）、PyPDF2（PDF）、原生读取（TXT/MD/HTML）

---

## 🚀 快速开始

### 环境要求

- **Python** 3.8 或更高版本
- **操作系统**：Windows / macOS / Linux

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/taotaohero2025/aidocchecker.git
cd aidocchecker

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动应用
python main.py
```

### 首次使用

启动后请先配置大模型 API Key：

1. 点击工具栏 **「模型配置」** 按钮
2. 选择模型提供商（OpenAI / DeepSeek / 智谱 / Kimi / 通义千问等）
3. 填写 API Key 和 API 地址
4. 点击 **「测试连接」** 确认配置正确
5. 点击 **「保存配置」**

> 💡 也支持任何兼容 OpenAI API 协议的第三方服务（如 OneAPI、LobeChat 等），选择「自定义兼容 API」即可。

---

## 📦 项目结构

```
DocChecker/
├── main.py                 # 程序入口
├── main_window.py          # 主界面（文档预览、检查控制、结果展示）
├── ai_client.py            # AI 接口层（通用 OpenAI 兼容 API 调用）
├── spell_checker.py        # 错别字/语法检查引擎
├── contract_checker.py     # 合同法律审查引擎
├── doc_reader.py           # 多格式文档读取器
├── settings_dialog.py      # 模型/检查/界面配置对话框
├── config.py               # 全局配置管理
├── theme.py                # 浅色/深色主题 QSS 样式
├── license_manager.py      # 授权管理（预留）
├── license_dialog.py       # 授权对话框（预留）
├── license_keygen.py       # 授权码生成工具（预留）
├── build.py                # PyInstaller 打包脚本
├── requirements.txt        # Python 依赖清单
└── README.md               # 项目说明文档
```

---

## 🔧 支持的模型

| 提供商 | 模型 | 默认 API 地址 |
|--------|------|--------------|
| OpenAI | gpt-4o / gpt-4o-mini / gpt-4-turbo / gpt-3.5-turbo | `https://api.openai.com/v1` |
| DeepSeek | deepseek-chat / deepseek-reasoner | `https://api.deepseek.com/v1` |
| 智谱 AI | glm-4-plus / glm-4-flash | `https://open.bigmodel.cn/api/paas/v4` |
| 月之暗面 | moonshot-v1-8k / -32k / -128k | `https://api.moonshot.cn/v1` |
| 通义千问 | qwen-plus / qwen-max / qwen-turbo | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 自定义 | 任意 OpenAI 兼容模型 | `http://localhost:8000/v1` |

---

## 🛠️ 开发指南

### 打包为可执行文件

```bash
python build.py
```

打包后的文件将生成在 `dist/` 目录下。

### 配置持久化

所有配置保存在用户目录下的 `~/.doc_checker_config.json` 中，包括：
- 模型 API Key 和端点信息
- 检查选项和参数
- 界面主题和字体设置

---

## 📸 界面预览

*（运行效果截图待补充）*

主界面分为左右两栏：
- **左侧**：文档预览区，支持打开/预览多格式文档
- **右侧**：检查结果显示区，以 HTML 彩色报告展示检查结果

---

## 🗺️ 路线图

- [x] 错别字和语法检查
- [x] 合同法律条款审查
- [x] 多格式文档支持（TXT/DOCX/PDF/MD/HTML）
- [x] HTML 可视化报告导出
- [x] 长文档自动分段处理
- [x] 浅色/深色主题切换
- [ ] 批量文档检查
- [ ] 自定义检查规则模板
- [ ] 检查结果对比（修改前后）
- [ ] 英文文档拼写检查
- [ ] 插件系统

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

---

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源。

---

## ⚠️ 免责声明

本工具基于大语言模型生成检查结果，仅供参考和辅助用途。AI 生成的结果可能存在不准确之处，在使用前请务必由专业人员复核确认。对于因使用本工具而产生的一切后果，开发者不承担任何法律责任。

合同法律审查结果不构成正式法律意见，对于重大合同请咨询专业律师。

---

## 💬 联系方式

如有问题或建议，请通过 GitHub Issues 联系。
或者 添加微信 lygtaojia
---

*Made with ❤️ by Hechuang Team*
