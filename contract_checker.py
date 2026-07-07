"""
合同法律条款检查模块
功能：
1. 合同关键条款完整性检查
2. 条款法律风险分析
3. 甲方/乙方利益偏向分析
4. 缺失关键条款提醒
5. 不合理条款提示
"""

from typing import List, Dict, Any, Optional

from ai_client import ai_client
from config import config_manager


# 合同检查的系统提示词
CONTRACT_CHECK_SYSTEM_PROMPT = """你是一位资深的企业法律顾问和合同审查专家，精通中国《民法典》、《合同法》、《公司法》等法律法规。

请仔细审查以下合同条款，从{party}的角度进行全面的法律风险评估。

【审查维度】
1. **条款完整性**：检查合同是否包含所有必要条款
   - 合同主体信息（名称、地址、法定代表人等）
   - 合同标的（产品或服务的明确描述）
   - 数量和质量标准
   - 价款或报酬及支付方式
   - 履行期限、地点和方式
   - 违约责任条款
   - 争议解决方式
   - 保密条款（如涉及商业秘密）
   - 知识产权归属（如涉及技术开发）
   - 不可抗力条款
   - 合同变更与解除条件

2. **法律风险评估**（按严重程度分级）
   - 高风险(high)：可能导致重大经济损失、法律诉讼或行政处罚的条款
   - 中风险(medium)：可能导致一般性经济损失或履约困难的条款
   - 低风险(low)：表述不够严谨、存在轻微歧义的条款

3. **利益偏向分析**：从{party}立场分析
   - 有利条款：对{party}明显有利的约定
   - 不利条款：对{party}明显不利或存在陷阱的约定
   - 对等条款：双方权利义务平衡的约定
   - 需要争取修改的条款

4. **常见风险点特别关注**：
   - 违约金比例是否过高
   - 付款条件是否对{party}不利
   - 验收标准和期限是否合理
   - 免责条款是否过度免除对方责任
   - 管辖法院约定是否对{party}不便
   - 单方解除权是否公平
   - 自动续约条款是否存在
   - 知识产权归属是否清晰

【输出格式要求】
请以JSON格式输出，格式如下：
{{
  "summary": {{
    "total_risk_count": 总风险点数,
    "high_risk_count": 高风险点数,
    "medium_risk_count": 中风险点数,
    "low_risk_count": 低风险点数,
    "favorable_count": 对{party}有利的条款数,
    "unfavorable_count": 对{party}不利的条款数,
    "missing_clause_count": 缺失的关键条款数,
    "overall_risk_level": "high|medium|low",
    "overall_assessment": "整体评价（200字以内）",
    "recommendation": "综合建议（100字以内）"
  }},
  "completeness": {{
    "existing_clauses": ["已有的关键条款名称列表"],
    "missing_clauses": ["缺失的关键条款名称列表"],
    "completeness_score": 完整性评分(1-100)
  }},
  "risks": [
    {{
      "id": 序号,
      "category": "legal_risk|favorable_term|unfavorable_term|missing_clause|wording_issue",
      "severity": "high|medium|low",
      "clause_name": "涉及的条款名称",
      "original_text": "原文摘录（如有，不超过100字）",
      "issue_description": "问题描述",
      "risk_analysis": "风险分析",
      "suggestion": "修改建议",
      "legal_basis": "法律依据（如适用）"
    }}
  ],
  "party_analysis": {{
    "party_name": "{party}",
    "favorable_points": ["对{party}有利的关键点"],
    "unfavorable_points": ["对{party}不利的关键点"],
    "negotiation_priorities": ["建议优先争取修改的条款"],
    "bottom_lines": ["不可让步的底线条款"]
  }}
}}

注意：请严格按照JSON格式输出，不要添加额外说明文字。"""


class ContractChecker:
    """合同法律条款检查器"""

    def __init__(self):
        self.ai = ai_client

    def check(self, content: str, party_name: str = None, progress_callback=None) -> Dict[str, Any]:
        """
        执行合同检查
        content: 合同文本内容
        party_name: 甲方名称（用于利益分析）
        progress_callback: 进度回调
        """
        if party_name is None:
            party_name = config_manager.get('check.party_a_name', '甲方')

        if progress_callback:
            progress_callback("正在分析合同内容...")

        # 合同文本通常较长，需要分段处理
        # 先进行初步分析确定合同类型和结构
        if progress_callback:
            progress_callback("正在进行合同结构分析...")

        max_chunk_size = 8000
        chunks = self._split_content(content, max_chunk_size)

        if progress_callback:
            progress_callback(f"合同文本分为{len(chunks)}段进行深度审查...")

        all_risks = []
        total_summary = {
            "total_risk_count": 0,
            "high_risk_count": 0,
            "medium_risk_count": 0,
            "low_risk_count": 0,
            "favorable_count": 0,
            "unfavorable_count": 0,
            "missing_clause_count": 0,
            "overall_risk_level": "low",
            "overall_assessment": "",
            "recommendation": "",
        }
        all_completeness = {
            "existing_clauses": [],
            "missing_clauses": [],
            "completeness_score": 0,
        }
        all_party_analysis = {
            "party_name": party_name,
            "favorable_points": [],
            "unfavorable_points": [],
            "negotiation_priorities": [],
            "bottom_lines": [],
        }

        for i, chunk in enumerate(chunks):
            if progress_callback:
                progress_callback(f"正在审查第{i+1}/{len(chunks)}段...")

            system_prompt = CONTRACT_CHECK_SYSTEM_PROMPT.format(party=party_name)
            user_prompt = f"""请审查以下合同文本（第{i+1}/{len(chunks)}段）：

---
{chunk}
---

请严格按照JSON格式返回审查结果。"""

            response = self.ai.chat(system_prompt, user_prompt)

            if response.get("success"):
                result = self._parse_json_response(response.get("content", ""))
                if result.get("success"):
                    self._merge_results(
                        all_risks, total_summary, all_completeness,
                        all_party_analysis, result
                    )
                else:
                    if progress_callback:
                        progress_callback(f"第{i+1}段解析失败，跳过...")
            else:
                if progress_callback:
                    progress_callback(f"第{i+1}段检查出错: {response.get('error')}")

        # 去重和整理
        all_risks = self._deduplicate_risks(all_risks)
        all_completeness["existing_clauses"] = list(set(all_completeness["existing_clauses"]))
        all_completeness["missing_clauses"] = list(set(all_completeness["missing_clauses"]))

        # 重新计算完整性评分
        if all_completeness["existing_clauses"]:
            total_expected = len(all_completeness["existing_clauses"]) + len(all_completeness["missing_clauses"])
            if total_expected > 0:
                all_completeness["completeness_score"] = int(
                    len(all_completeness["existing_clauses"]) / total_expected * 100
                )

        # 重新分配ID
        for idx, risk in enumerate(all_risks, 1):
            risk["id"] = idx

        # 计算最终统计
        total_summary["total_risk_count"] = len(all_risks)
        total_summary["high_risk_count"] = sum(1 for r in all_risks if r.get("severity") == "high")
        total_summary["medium_risk_count"] = sum(1 for r in all_risks if r.get("severity") == "medium")
        total_summary["low_risk_count"] = sum(1 for r in all_risks if r.get("severity") == "low")
        total_summary["favorable_count"] = sum(1 for r in all_risks if r.get("category") == "favorable_term")
        total_summary["unfavorable_count"] = sum(1 for r in all_risks if r.get("category") == "unfavorable_term")
        total_summary["missing_clause_count"] = len(all_completeness.get("missing_clauses", []))

        # 判定整体风险等级
        if total_summary["high_risk_count"] >= 3:
            total_summary["overall_risk_level"] = "high"
        elif total_summary["high_risk_count"] >= 1 or total_summary["medium_risk_count"] >= 5:
            total_summary["overall_risk_level"] = "medium"
        else:
            total_summary["overall_risk_level"] = "low"

        return {
            "success": True,
            "summary": total_summary,
            "completeness": all_completeness,
            "risks": all_risks,
            "party_analysis": all_party_analysis,
            "content_length": len(content),
            "chunks_processed": len(chunks),
        }

    def _split_content(self, content: str, max_size: int) -> List[str]:
        """将长文本分段"""
        if len(content) <= max_size:
            return [content]
        chunks = []
        paragraphs = content.split('\n')
        current = ""
        for para in paragraphs:
            if len(current) + len(para) > max_size and current:
                chunks.append(current.strip())
                current = para
            else:
                current = current + '\n' + para if current else para
        if current.strip():
            chunks.append(current.strip())
        return chunks

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """解析JSON响应"""
        import json
        import re

        # 先尝试去掉 markdown 代码块标记
        cleaned = text
        md_match = re.search(r'```(?:json)?\s*\n?([\s\S]*?)\n?```', text)
        if md_match:
            cleaned = md_match.group(1)

        # 尝试多种策略提取JSON
        for strategy in [
            lambda t: t.strip(),
            lambda t: re.search(r'\{[\s\S]*\}', t),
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
                if "summary" in result or "risks" in result:
                    return {"success": True, **result}
            except (json.JSONDecodeError, ValueError, AttributeError):
                continue

        return {
            "success": False,
            "error": "AI返回结果解析失败",
            "summary": {"total_risk_count": 0, "high_risk_count": 0, "medium_risk_count": 0,
                        "low_risk_count": 0, "favorable_count": 0, "unfavorable_count": 0,
                        "missing_clause_count": 0, "overall_risk_level": "low",
                        "overall_assessment": "解析失败，请重试", "recommendation": ""},
            "completeness": {"existing_clauses": [], "missing_clauses": [], "completeness_score": 0},
            "risks": [],
            "party_analysis": {"party_name": "甲方", "favorable_points": [],
                               "unfavorable_points": [], "negotiation_priorities": [], "bottom_lines": []},
        }

    def _merge_results(self, all_risks, summary, completeness, party_analysis, new_result):
        """合并多个分段的检查结果"""
        # 合并风险点
        new_risks = new_result.get("risks", [])
        if new_risks:
            base_id = len(all_risks)
            for risk in new_risks:
                risk["id"] = base_id + risk.get("id", 0)
            all_risks.extend(new_risks)

        # 合并完整性信息
        new_completeness = new_result.get("completeness", {})
        completeness["existing_clauses"].extend(new_completeness.get("existing_clauses", []))
        completeness["missing_clauses"].extend(new_completeness.get("missing_clauses", []))

        # 合并利益分析
        new_party = new_result.get("party_analysis", {})
        party_analysis["favorable_points"].extend(new_party.get("favorable_points", []))
        party_analysis["unfavorable_points"].extend(new_party.get("unfavorable_points", []))
        party_analysis["negotiation_priorities"].extend(new_party.get("negotiation_priorities", []))
        party_analysis["bottom_lines"].extend(new_party.get("bottom_lines", []))

    def _deduplicate_risks(self, risks: List[Dict]) -> List[Dict]:
        """去重风险点"""
        seen = set()
        unique = []
        for risk in risks:
            key = (risk.get("category", ""), risk.get("clause_name", ""), risk.get("issue_description", "")[:50])
            if key not in seen:
                seen.add(key)
                unique.append(risk)
        return unique

    def generate_html_report(self, result: Dict[str, Any], style: str = "detailed") -> str:
        """生成HTML格式的合同审查报告（兼容Qt QTextEdit渲染引擎）"""
        if not result.get("success"):
            return f"<p style='color:#e74c3c;padding:20px;'>审查失败: {result.get('error', '未知错误')}</p>"

        summary = result.get("summary", {})
        completeness = result.get("completeness", {})
        risks = result.get("risks", [])
        party_analysis = result.get("party_analysis", {})

        severity_colors = {"high": "#e74c3c", "medium": "#f39c12", "low": "#1890ff"}
        severity_labels = {"high": "高风险", "medium": "中风险", "low": "低风险"}
        category_labels = {
            "legal_risk": "法律风险", "favorable_term": "有利条款",
            "unfavorable_term": "不利条款", "missing_clause": "缺失条款",
            "wording_issue": "表述问题"
        }

        risk_level = summary.get("overall_risk_level", "low")
        risk_level_colors = {"high": "#e74c3c", "medium": "#f39c12", "low": "#27ae60"}
        risk_level_texts = {"high": "高风险 - 建议重点修改后再签署", "medium": "中等风险 - 建议部分条款修改", "low": "低风险 - 可正常签署"}

        high_risk = summary.get('high_risk_count', 0)
        med_risk = summary.get('medium_risk_count', 0)
        low_risk = summary.get('low_risk_count', 0)
        favor = summary.get('favorable_count', 0)
        unfavor = summary.get('unfavorable_count', 0)
        missing_cnt = summary.get('missing_clause_count', 0)
        overall = summary.get('overall_assessment', '')
        recommend = summary.get('recommendation', '')
        risk_color = risk_level_colors.get(risk_level, "#999999")
        risk_text = risk_level_texts.get(risk_level, "")

        html = ""

        # ── 概要区（蓝色背景，统计卡片）──
        html += f"""
        <table width='100%' cellpadding='0' cellspacing='0' style='background-color:#1890ff;margin-bottom:12px;'>
            <tr>
                <td style='padding:14px 16px 10px 16px;'>
                    <p style='margin:0 0 6px 0;font-size:17px;font-weight:bold;color:#ffffff;'>合同法律审查报告</p>
                    <p style='margin:4px 0;'>
                        <span style='background-color:{risk_color};color:#ffffff;font-size:12px;font-weight:bold;padding:3px 10px;'>{risk_text}</span>
                    </p>
                    <table cellpadding='3' cellspacing='3'>
                        <tr>
        """
        for n, lbl in [(high_risk, "高风险"), (med_risk, "中风险"), (low_risk, "低风险"),
                       (favor, "有利条款"), (unfavor, "不利条款"), (missing_cnt, "缺失条款")]:
            html += f"""
                            <td align='center' width='65' style='background-color:#3399ff;padding:6px 8px;'>
                                <span style='font-size:20px;font-weight:bold;color:#ffffff;'>{n}</span><br>
                                <span style='font-size:10px;color:#d6e8ff;'>{lbl}</span>
                            </td>
            """
        html += f"""
                        </tr>
                    </table>
                    <p style='margin:6px 0 0 0;padding:8px;background-color:#2a8ae0;color:#eef6ff;font-size:12px;'>
                        <b>整体评价：</b>{overall}<br>
                        <b>综合建议：</b>{recommend}
                    </p>
                </td>
            </tr>
        </table>
        """

        # ── 条款完整性 ──
        existing = completeness.get("existing_clauses", [])
        missing = completeness.get("missing_clauses", [])
        score = completeness.get("completeness_score", 0)
        fill_color = "#e74c3c" if score < 60 else ("#f39c12" if score < 80 else "#27ae60")

        html += f"""
        <p style='margin:14px 0 6px 0;font-size:14px;font-weight:bold;color:#1890ff;border-bottom:2px solid #e0e0e0;padding-bottom:4px;'>合同条款完整性</p>
        <table width='100%' cellpadding='0' cellspacing='0'>
            <tr>
                <td width='80' style='font-weight:bold;color:#333333;font-size:13px;'>完整度：{score}%</td>
                <td>
                    <table width='100%' cellpadding='0' cellspacing='0' style='background-color:#e8e8e8;height:12px;'>
                        <tr><td width='{score}%' style='background-color:{fill_color};height:12px;'></td><td></td></tr>
                    </table>
                </td>
            </tr>
        </table>
        """
        if existing:
            html += "<p style='margin:6px 0 2px 0;font-weight:bold;color:#333333;font-size:12px;'>已有条款：</p><p style='margin:2px 0;'>"
            for clause in existing:
                html += f"<span style='background-color:#e8f5e9;color:#2e7d32;font-size:11px;padding:2px 8px;margin:2px;border:1px solid #c8e6c9;'>{clause}</span> "
            html += "</p>"
        if missing:
            html += "<p style='margin:6px 0 2px 0;font-weight:bold;color:#333333;font-size:12px;'>缺失条款：</p><p style='margin:2px 0;'>"
            for clause in missing:
                html += f"<span style='background-color:#fce4ec;color:#c62828;font-size:11px;padding:2px 8px;margin:2px;border:1px solid #f5c0c0;'>{clause}</span> "
            html += "</p>"

        # ── 利益分析（两列表格）──
        party_name = party_analysis.get('party_name', '甲方')
        html += f"""
        <p style='margin:14px 0 6px 0;font-size:14px;font-weight:bold;color:#1890ff;border-bottom:2px solid #e0e0e0;padding-bottom:4px;'>{party_name} 利益分析</p>
        <table width='100%' cellpadding='4' cellspacing='0'>
            <tr>
        """

        fav_points = "<br>".join(f"• {p}" for p in party_analysis.get("favorable_points", []))
        unfav_points = "<br>".join(f"• {p}" for p in party_analysis.get("unfavorable_points", []))
        if not fav_points:
            fav_points = "<i style='color:#888888;'>暂无</i>"
        if not unfav_points:
            unfav_points = "<i style='color:#888888;'>暂无</i>"

        html += f"""
                <td width='50%' valign='top' style='padding:4px;'>
                    <table width='100%' cellpadding='0' cellspacing='0' style='background-color:#e8f5e9;border:1px solid #c8e6c9;'>
                        <tr><td style='padding:10px 12px;'>
                            <p style='margin:0 0 6px 0;font-weight:bold;color:#2e7d32;font-size:13px;'>有利条款</p>
                            <p style='margin:0;font-size:12px;color:#333333;line-height:1.6;'>{fav_points}</p>
                        </td></tr>
                    </table>
                </td>
                <td width='50%' valign='top' style='padding:4px;'>
                    <table width='100%' cellpadding='0' cellspacing='0' style='background-color:#fce4ec;border:1px solid #f5c0c0;'>
                        <tr><td style='padding:10px 12px;'>
                            <p style='margin:0 0 6px 0;font-weight:bold;color:#c62828;font-size:13px;'>不利条款</p>
                            <p style='margin:0;font-size:12px;color:#333333;line-height:1.6;'>{unfav_points}</p>
                        </td></tr>
                    </table>
                </td>
            </tr>
        </table>
        """

        # 谈判优先级
        priorities = party_analysis.get("negotiation_priorities", [])
        if priorities:
            html += "<p style='margin:10px 0 2px 0;font-weight:bold;color:#333333;font-size:12px;'>建议优先争取修改的条款：</p><ol style='margin:2px 0;padding-left:20px;'>"
            for p in priorities:
                html += f"<li style='margin:3px 0;padding:5px 8px;background-color:#fff8e1;border-left:3px solid #ff9800;font-size:11px;color:#333333;'>{p}</li>"
            html += "</ol>"

        # 底线条款
        bottom_lines = party_analysis.get("bottom_lines", [])
        if bottom_lines:
            html += """
            <table width='100%' cellpadding='0' cellspacing='0' style='background-color:#ffebee;border:1px solid #f5c0c0;margin-top:8px;'>
                <tr><td style='padding:10px 14px;'>
                    <p style='margin:0 0 6px 0;font-weight:bold;color:#c62828;font-size:13px;'>不可让步的底线条款</p>
                    <ul style='margin:0;padding-left:16px;'>
            """
            for bl in bottom_lines:
                html += f"<li style='color:#333333;font-size:11px;line-height:1.5;margin-bottom:2px;'>{bl}</li>"
            html += "</ul></td></tr></table>"

        # ── 风险列表（两列表格布局）──
        if risks:
            html += f"""
            <p style='margin:14px 0 6px 0;font-size:14px;font-weight:bold;color:#1890ff;border-bottom:2px solid #e0e0e0;padding-bottom:4px;'>详细风险与条款分析（共 {len(risks)} 项）</p>
            """

            # 每行2个风险卡片
            pairs = []
            row_items = []
            for risk in risks:
                row_items.append(risk)
                if len(row_items) == 2:
                    pairs.append(row_items)
                    row_items = []
            if row_items:
                pairs.append(row_items)

            html += "<table width='100%' cellpadding='3' cellspacing='0'>"
            for pair in pairs:
                html += "<tr>"
                for risk in pair:
                    severity = risk.get("severity", "low")
                    category = risk.get("category", "unknown")
                    color = severity_colors.get(severity, "#999999")
                    sev_name = severity_labels.get(severity, severity)
                    cat_name = category_labels.get(category, category)
                    risk_id = risk.get('id', '?')
                    clause_name = risk.get('clause_name', '')
                    original_text = risk.get('original_text', '')
                    risk_analysis = risk.get('risk_analysis', risk.get('issue_description', ''))
                    suggestion = risk.get('suggestion', '')
                    legal_basis = risk.get('legal_basis', '')

                    parts = []
                    parts.append(f"<p style='margin:0 0 4px 0;font-size:11px;'>")
                    parts.append(f"<b style='color:#1890ff;'>#{risk_id}</b>&nbsp;")
                    parts.append(f"<span style='background-color:{color};color:#ffffff;font-size:10px;font-weight:bold;padding:1px 6px;'>{sev_name}</span>&nbsp;")
                    parts.append(f"<span style='background-color:#f0f0f0;color:#666666;font-size:10px;padding:1px 6px;'>{cat_name}</span>&nbsp;")
                    parts.append(f"<span style='color:#aaaaaa;font-size:10px;'>{clause_name}</span>")
                    parts.append("</p>")

                    if original_text:
                        parts.append(f"<p style='margin:3px 0;padding:5px 8px;background-color:#fff8e1;border-left:2px solid #f39c12;font-size:11px;color:#333333;'><b style='color:#e65100;'>原文：</b>{original_text}</p>")

                    parts.append(f"<p style='margin:3px 0;padding:5px 8px;background-color:#fff0f0;border-left:2px solid #e74c3c;font-size:11px;color:#333333;'><b style='color:#c0392b;'>风险：</b>{risk_analysis}</p>")
                    parts.append(f"<p style='margin:3px 0;padding:5px 8px;background-color:#f0fff0;border-left:2px solid #27ae60;font-size:11px;color:#2d7a2d;'><b>建议：</b>{suggestion}</p>")

                    if legal_basis:
                        parts.append(f"<p style='margin:2px 0 0 0;font-size:10px;color:#999999;'>法律依据: {legal_basis}</p>")

                    inner = "".join(parts)
                    html += f"""
                    <td width='50%' valign='top' style='padding:4px;'>
                        <table width='100%' cellpadding='0' cellspacing='0' style='border:1px solid #e0e0e0;border-left:3px solid {color};'>
                            <tr><td style='padding:8px 10px;background-color:#ffffff;'>{inner}</td></tr>
                        </table>
                    </td>
                    """
                if len(pair) == 1:
                    html += "<td width='50%' valign='top' style='padding:4px;'></td>"
                html += "</tr>"
            html += "</table>"
        else:
            html += """
            <table width='100%' cellpadding='0' cellspacing='0' style='margin-top:12px;'>
                <tr><td align='center' style='padding:20px 0;'>
                    <p style='font-size:14px;font-weight:bold;color:#27ae60;margin:0;'>未发现明显风险</p>
                </td></tr>
            </table>
            """

        return html


# 全局实例
contract_checker = ContractChecker()
