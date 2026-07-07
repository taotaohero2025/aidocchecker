"""
文档读取模块 - 支持多种格式文档的文本提取
支持: .txt, .docx, .pdf, .md, .html
"""

import os
from typing import Optional


class DocReader:
    """文档读取器，支持多种格式"""

    SUPPORTED_EXTENSIONS = {
        '.txt': '纯文本文件',
        '.docx': 'Word文档',
        '.pdf': 'PDF文档',
        '.md': 'Markdown文件',
        '.html': 'HTML文件',
        '.htm': 'HTML文件',
    }

    @staticmethod
    def get_supported_formats() -> str:
        """获取支持的文件格式描述"""
        return " | ".join([f"*{ext} ({desc})" for ext, desc in DocReader.SUPPORTED_EXTENSIONS.items()])

    @staticmethod
    def read_file(file_path: str) -> tuple:
        """
        读取文件内容
        返回: (success: bool, content: str, error: str)
        """
        if not os.path.exists(file_path):
            return False, "", f"文件不存在: {file_path}"

        ext = os.path.splitext(file_path)[1].lower()
        if ext not in DocReader.SUPPORTED_EXTENSIONS:
            return False, "", f"不支持的文件格式: {ext}，支持: {', '.join(DocReader.SUPPORTED_EXTENSIONS.keys())}"

        try:
            if ext == '.txt' or ext == '.md' or ext == '.html' or ext == '.htm':
                return DocReader._read_text(file_path)
            elif ext == '.docx':
                return DocReader._read_docx(file_path)
            elif ext == '.pdf':
                return DocReader._read_pdf(file_path)
            else:
                return False, "", f"不支持的文件格式: {ext}"
        except Exception as e:
            return False, "", f"读取文件失败: {str(e)}"

    @staticmethod
    def _read_text(file_path: str) -> tuple:
        """读取纯文本文件"""
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        for enc in encodings:
            try:
                with open(file_path, 'r', encoding=enc) as f:
                    content = f.read()
                return True, content, ""
            except UnicodeDecodeError:
                continue
        return False, "", "无法识别文件编码，请使用UTF-8或GBK编码"

    @staticmethod
    def _read_docx(file_path: str) -> tuple:
        """读取Word文档"""
        try:
            from docx import Document
            doc = Document(file_path)
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            # 同时读取表格中的文本
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text)
            content = '\n'.join(paragraphs)
            return True, content, ""
        except ImportError:
            return False, "", "请安装python-docx: pip install python-docx"

    @staticmethod
    def _read_pdf(file_path: str) -> tuple:
        """读取PDF文档"""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(file_path)
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text and text.strip():
                    pages.append(text.strip())
            content = '\n\n'.join(pages)
            return True, content, ""
        except ImportError:
            return False, "", "请安装PyPDF2: pip install PyPDF2"

    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """获取文件信息"""
        if not os.path.exists(file_path):
            return {"error": "文件不存在"}

        stat = os.stat(file_path)
        ext = os.path.splitext(file_path)[1].lower()

        # 计算字符数
        success, content, _ = DocReader.read_file(file_path)
        char_count = len(content) if success else 0

        return {
            "name": os.path.basename(file_path),
            "path": file_path,
            "size": stat.st_size,
            "size_display": DocReader._format_size(stat.st_size),
            "extension": ext,
            "type": DocReader.SUPPORTED_EXTENSIONS.get(ext, "未知格式"),
            "char_count": char_count,
        }

    @staticmethod
    def _format_size(size: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
