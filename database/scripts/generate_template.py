"""
生成 Excel 题目导入模板文件。

Usage:
    python database/scripts/generate_template.py

Output:
    database/seeds/question_template.xlsx
"""

import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation


def generate():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "题库"

    # 表头
    headers = [
        "题目类型", "题目内容", "选项A", "选项B",
        "选项C", "选项D", "正确答案", "分值",
    ]
    ws.append(headers)

    # 表头样式
    fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    font = Font(bold=True, size=11, color="FFFFFF")
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = font
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center")

    # 示例数据
    examples = [
        ["单选", "以下哪个是中国的首都？", "北京", "上海", "广州", "深圳", "A", 1],
        ["单选", "HTML中用于定义超链接的标签是？", "<link>", "<a>", "<href>", "<url>", "B", 2],
        ["多选", "以下哪些是JavaScript的数据类型？", "String", "Number", "Array", "Boolean", "ABD", 3],
        ["多选", "以下哪些属于前端技术？", "HTML", "CSS", "Java", "JavaScript", "ABD", 2],
    ]
    for row in examples:
        ws.append(row)

    # 列宽
    col_widths = [12, 40, 20, 20, 20, 20, 12, 10]
    for i, w in enumerate(col_widths, 65):
        ws.column_dimensions[chr(i)].width = w

    # 题目类型下拉
    type_dv = DataValidation(
        type="list", formula1='"单选,多选"',
        allow_blank=False, showErrorMessage=True,
        errorTitle="输入错误", error="请选择 '单选' 或 '多选'",
    )
    ws.add_data_validation(type_dv)
    type_dv.add("A2:A1000")

    # 分值数字验证
    score_dv = DataValidation(
        type="whole", operator="greaterThan", formula1="0",
        allow_blank=True, showErrorMessage=True,
        errorTitle="分值错误", error="分值必须是大于 0 的整数",
    )
    ws.add_data_validation(score_dv)
    score_dv.add("H2:H1000")

    # 保存
    output_dir = os.path.join(os.path.dirname(__file__), "..", "seeds")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "question_template.xlsx")
    wb.save(output_path)
    print(f"Template saved to: {output_path}")


if __name__ == "__main__":
    generate()
