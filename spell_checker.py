"""
文档错别字和语法检查模块
使用大模型进行智能纠错和语法分析
"""

from typing import List, Dict, Any

from ai_client import ai_client
from config import config_manager


# 错别字和语法检查的系统提示词
SPELL_CHECK_SYSTEM_PROMPT = """你是一位专业的中文文档校对专家，精通中文语法、错别字纠正和标点符号规范。

请仔细检查以下文档内容，找出所有错别字、语法错误、标点符号错误和表达不当之处。

【检查规则】
1. 错别字：同音字、形近字误用（如：的/地/得、在/再、做/作等）
2. 语法错误：搭配不当、成分残缺、语序不当、句式杂糅
3. 标点错误：中英文标点混用、标点缺失或多余、引号不匹配
4. 表达问题：重复啰嗦、歧义表达、口语化严重
5. 数字格式：日期格式不统一、数字大小写混用

【输出格式要求】
请以JSON格式输出，格式如下：
{
  "summary": {
    "total_issues": 总问题数,
    "typo_count": 错别字数,
    "grammar_count": 语法错误数,
    "punctuation_count": 标点错误数,
    "expression_count": 表达问题数,
    "overall_assessment": "整体评价（100字以内）"
  },
  "issues": [
    {
      "id": 序号,
      "type": "typo|grammar|punctuation|expression",
      "severity": "high|medium|low",
      "location": "原文位置描述（第X段/第X句）",
      "original": "原文片段（含错误的部分，不超过50字）",
      "correction": "修改建议",
      "explanation": "错误说明（简明扼要）"
    }
  ]
}

注意：
- 如果文档没有发现任何问题，issues数组为空，total_issues为0
- 每个问题只报告一次，不要重复
- original字段要包含足够上下文以便定位
- 按严重程度排序：high > medium > low"""


class SpellChecker:
    """文档错别字和语法检查器"""

    def __init__(self):
        self.ai = ai_client

    def check(self, content: str, progress_callback=None) -> Dict[str, Any]:
        """
        执行文档检查
        content: 文档文本内容
        progress_callback: 进度回调函数
        返回检查结果字典
        """
        if progress_callback:
            progress_callback("正在分析文档内容...")

        # 对于长文档，分段处理
        max_chunk_size = 6000  # 每段最大字符数
        chunks = self._split_content(content, max_chunk_size)

        if progress_callback:
            progress_callback(f"文档分为{len(chunks)}段进行处理...")

        all_issues = []
        total_summary = {
            "total_issues": 0,
            "typo_count": 0,
            "grammar_count": 0,
            "punctuation_count": 0,
            "expression_count": 0,
            "overall_assessment": "",
        }

        for i, chunk in enumerate(chunks):
            if progress_callback:
                progress_callback(f"正在检查第{i+1}/{len(chunks)}段...")

            result = self._check_chunk(chunk, i + 1, len(chunks))
            if result.get("success"):
                issues = result.get("issues", [])
                summary = result.get("summary", {})
                # 调整issue的id避免重复
                base_id = len(all_issues)
                for issue in issues:
                    issue["id"] = base_id + issue.get("id", 0)
                all_issues.extend(issues)
                total_summary["total_issues"] += summary.get("total_issues", 0)
                total_summary["typo_count"] += summary.get("typo_count", 0)
                total_summary["grammar_count"] += summary.get("grammar_count", 0)
                total_summary["punctuation_count"] += summary.get("punctuation_count", 0)
                total_summary["expression_count"] += summary.get("expression_count", 0)
            else:
                if progress_callback:
                    progress_callback(f"第{i+1}段检查出错: {result.get('error')}")

        # 汇总评价
        total_summary["overall_assessment"] = self._generate_overall_assessment(total_summary, len(content))

        return {
            "success": True,
            "summary": total_summary,
            "issues": all_issues,
            "content_length": len(content),
            "chunks_processed": len(chunks),
        }

    def _split_content(self, content: str, max_size: int) -> List[str]:
        """将长文本分段"""
        if len(content) <= max_size:
            return [content]

        chunks = []
        paragraphs = content.split('\n')
        current_chunk = ""

        for para in paragraphs:
            if len(current_chunk) + len(para) > max_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = para
            else:
                if current_chunk:
                    current_chunk += '\n' + para
                else:
                    current_chunk = para

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks

    def _check_chunk(self, chunk: str, chunk_num: int, total_chunks: int) -> Dict[str, Any]:
        """检查单个文本块"""
        user_prompt = f"""请检查以下文档内容（第{chunk_num}/{total_chunks}段）：

---
{chunk}
---

请严格按照JSON格式返回检查结果。"""

        response = self.ai.chat(SPELL_CHECK_SYSTEM_PROMPT, user_prompt)

        if not response.get("success"):
            return {"success": False, "error": response.get("error")}

        # 解析JSON响应
        content = response.get("content", "")
        return self._parse_json_response(content)

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """解析模型返回的JSON"""
        import json
        import re

        # 先尝试去掉 markdown 代码块标记
        cleaned = text
        # 去掉 ```json ... ``` 包裹
        md_match = re.search(r'```(?:json)?\s*\n?([\s\S]*?)\n?```', text)
        if md_match:
            cleaned = md_match.group(1)

        # 尝试多种策略提取JSON
        for strategy in [
            lambda t: t.strip(),                          # 直接解析
            lambda t: re.search(r'\{[\s\S]*\}', t),       # 正则提取最外层大括号
        ]:
            try:
                if callable(strategy):
                    match = strategy(cleaned)
                    if isinstance(match, str):
                        json_str = match
                    elif match:
                        json_str = match.group()
                    else:
                        continue
                else:
                    json_str = str(strategy)

                result = json.loads(json_str)
                # 验证必要字段存在
                if "summary" in result or "issues" in result:
                    return {"success": True, **result}
            except (json.JSONDecodeError, ValueError, AttributeError):
                continue

        # 如果完全无法解析，构造一个空的合法结果，避免程序崩溃
        return {
            "success": False,
            "error": "AI返回结果解析失败",
            "summary": {"total_issues": 0, "typo_count": 0, "grammar_count": 0,
                        "punctuation_count": 0, "expression_count": 0,
                        "overall_assessment": "解析失败，请重试"},
            "issues": [],
        }

    def _generate_overall_assessment(self, summary: dict, content_length: int) -> str:
        """生成整体评价"""
        total = summary.get("total_issues", 0)
        if total == 0:
            return "文档整体质量良好，未发现明显错误。"
        elif total <= 3:
            return f"文档整体质量较好，存在少量问题（{total}处），建议修正后使用。"
        elif total <= 10:
            return f"文档存在一定数量的问题（{total}处），建议仔细校对后再使用。"
        else:
            return f"文档问题较多（{total}处），需要认真修改。建议重点关注错别字和语法错误。"

    def generate_html_report(self, result: Dict[str, Any], style: str = "detailed") -> str:
        """生成HTML格式的检查报告（兼容Qt QTextEdit渲染引擎）"""
        if not result.get("success"):
            return f"<p style='color:#e74c3c;padding:20px;'>检查失败: {result.get('error', '未知错误')}</p>"

        summary = result.get("summary", {})
        issues = result.get("issues", [])
        total = summary.get('total_issues', 0)
        typo = summary.get('typo_count', 0)
        grammar = summary.get('grammar_count', 0)
        punct = summary.get('punctuation_count', 0)
        expr = summary.get('expression_count', 0)
        assessment = summary.get('overall_assessment', '')
        content_len = result.get('content_length', 0)
        chunks = result.get('chunks_processed', 0)

        severity_colors = {"high": "#e74c3c", "medium": "#f39c12", "low": "#1890ff"}
        severity_labels = {"high": "严重", "medium": "中等", "low": "轻微"}
        type_labels = {"typo": "错别字", "grammar": "语法错误", "punctuation": "标点错误", "expression": "表达问题"}

        # ── 构建HTML（纯内联样式，不使用CSS类，确保Qt兼容）──
        html = ""

        # 统计卡片区（蓝色背景 + 5个白色数字卡片）
        html += f"""
        <table width='100%' cellpadding='0' cellspacing='0' style='background-color:#1890ff;margin-bottom:12px;'>
            <tr>
                <td style='padding:14px 16px 10px 16px;'>
                    <p style='margin:0 0 8px 0;font-size:17px;font-weight:bold;color:#ffffff;'>文档检查报告</p>
                    <table cellpadding='4' cellspacing='4'>
                        <tr>
        """
        for n, lbl in [(total, "问题总数"), (typo, "错别字"), (grammar, "语法错误"), (punct, "标点错误"), (expr, "表达问题")]:
            html += f"""
                            <td align='center' width='70' style='background-color:#3399ff;padding:8px 10px;'>
                                <span style='font-size:22px;font-weight:bold;color:#ffffff;'>{n}</span><br>
                                <span style='font-size:11px;color:#d6e8ff;'>{lbl}</span>
                            </td>
            """
        html += f"""
                        </tr>
                    </table>
                    <p style='margin:8px 0 0 0;padding:8px;background-color:#2a8ae0;color:#eef6ff;font-size:12px;'>{assessment}</p>
                    <p style='margin:6px 0 0 0;font-size:11px;color:#a0c8f0;border-top:1px solid #3399ff;padding-top:6px;'>
                        文档长度: {content_len:,} 字符 | 处理分段: {chunks}
                    </p>
                </td>
            </tr>
        </table>
        """

        # 问题列表
        if not issues:
            html += """
            <table width='100%' cellpadding='0' cellspacing='0'>
                <tr><td align='center' style='padding:30px 0;'>
                    <p style='font-size:15px;font-weight:bold;color:#27ae60;margin:0;'>未发现问题</p>
                    <p style='font-size:12px;color:#888888;margin:4px 0 0 0;'>文档质量良好，没有发现错别字或语法错误</p>
                </td></tr>
            </table>
            """
        else:
            html += f"<p style='margin:12px 0 6px 0;font-size:14px;font-weight:bold;color:#333333;'>详细问题列表（共 {len(issues)} 项）</p>"

            # 用表格实现多列布局：每行2个问题卡片
            pairs = []
            row = []
            for issue in issues:
                row.append(issue)
                if len(row) == 2:
                    pairs.append(row)
                    row = []
            if row:
                pairs.append(row)

            html += "<table width='100%' cellpadding='3' cellspacing='0'>"
            for pair in pairs:
                html += "<tr>"
                for issue in pair:
                    severity = issue.get('severity', 'low')
                    issue_type = issue.get('type', 'unknown')
                    color = severity_colors.get(severity, '#999999')
                    sev_name = severity_labels.get(severity, severity)
                    type_name = type_labels.get(issue_type, issue_type)
                    issue_id = issue.get('id', '?')
                    location = issue.get('location', '')
                    original = issue.get('original', '')
                    correction = issue.get('correction', '')
                    explanation = issue.get('explanation', '')

                    html += f"""
                    <td width='50%' valign='top' style='padding:4px;'>
                        <table width='100%' cellpadding='0' cellspacing='0' style='border:1px solid #e0e0e0;border-left:3px solid {color};'>
                            <tr><td style='padding:8px 10px;background-color:#ffffff;'>
                                <p style='margin:0 0 4px 0;font-size:12px;'>
                                    <b style='color:#1890ff;'>#{issue_id}</b>&nbsp;
                                    <span style='background-color:{color};color:#ffffff;font-size:10px;font-weight:bold;padding:1px 6px;'>{sev_name}</span>&nbsp;
                                    <span style='background-color:#f0f0f0;color:#666666;font-size:10px;padding:1px 6px;'>{type_name}</span>&nbsp;
                                    <span style='color:#aaaaaa;font-size:10px;'>{location}</span>
                                </p>
                                <p style='margin:4px 0;padding:5px 8px;background-color:#fff5f5;border-left:2px solid #e74c3c;font-size:11px;color:#333333;'>
                                    <b style='color:#c0392b;'>原文：</b>{original}
                                </p>
                                <p style='margin:4px 0;padding:5px 8px;background-color:#f0fff0;border-left:2px solid #27ae60;font-size:11px;color:#2d7a2d;'>
                                    <b style='color:#2d7a2d;'>建议：</b>{correction}
                                </p>
                                <p style='margin:2px 0 0 0;font-size:10px;color:#999999;'>说明: {explanation}</p>
                            </td></tr>
                        </table>
                    </td>
                    """
                # 如果是奇数个，补一个空单元格
                if len(pair) == 1:
                    html += "<td width='50%' valign='top' style='padding:4px;'></td>"
                html += "</tr>"
            html += "</table>"

        return html


# 全局实例
spell_checker = SpellChecker()
