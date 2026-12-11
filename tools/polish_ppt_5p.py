"""5 页版微调：第 4 页改成「伴生模块 = 提醒 + 小组件」，第 5 页收尾改成无线下答辩的口径。"""

import copy

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

PPTX = r"D:\deepseek\course-design\docs\演示PPT.pptx"
INK = RGBColor(0x1C, 0x1B, 0x1F)

prs = Presentation(PPTX)


def set_runs(shape, text):
    """保留第一个 run 的格式，替换整段文字。"""
    frame = shape.text_frame
    paragraph = frame.paragraphs[0]
    if paragraph.runs:
        paragraph.runs[0].text = text
        for extra in paragraph.runs[1:]:
            extra.text = ""
    else:
        run = paragraph.add_run()
        run.text = text


def set_cell(cell, text, size=12):
    cell.text = ""
    frame = cell.text_frame
    frame.word_wrap = True
    run = frame.paragraphs[0].add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = INK


# ---------- 第 4 页：伴生模块 ----------
slide4 = prs.slides[3]
for shape in slide4.shapes:
    if not shape.has_text_frame:
        continue
    text = shape.text_frame.text
    if "通知：每日提醒" in text:
        set_runs(shape, "伴生模块：每日提醒 + 三个动作 + 桌面小组件")
    elif text.strip() == "NOTIFICATION":
        set_runs(shape, "COMPANION MODULE")

table_shape = None
for shape in slide4.shapes:
    if shape.has_table:
        table_shape = shape
        break

if table_shape is not None:
    tbl = table_shape.table
    if len(tbl.rows) == 5:  # 表头 + 4 行
        for row in tbl.rows:
            row.height = Inches(0.62)
        new_tr = copy.deepcopy(tbl._tbl.tr_lst[-1])
        tbl._tbl.append(new_tr)
        row = tbl.rows[len(tbl.rows) - 1]
        row.height = Inches(0.62)
        set_cell(row.cells[0], "独立入口", size=13)
        set_cell(row.cells[1], "桌面小组件：显示今日待复习与总词数，点「去复习」直达复习页", size=12)
        set_cell(row.cells[2], "主 App 暴露只读 ContentProvider（total / due，exported=false），主 App 回前台自动刷新", size=12)

# ---------- 第 5 页：收尾口径 ----------
slide5 = prs.slides[4]
for shape in slide5.shapes:
    if not shape.has_text_frame:
        continue
    for paragraph in shape.text_frame.paragraphs:
        full = "".join(run.text for run in paragraph.runs)
        if "录屏（两段" in full:
            for index, run in enumerate(paragraph.runs):
                if index == 0:
                    run.text = (
                        "演示视频两段：主 App 走复习/测试/统计/联网；伴生模块拍桌面小组件与主 App 打通。"
                        "本次按老师要求不做线下答辩，材料以仓库 + 文档 + 视频为准"
                    )
                else:
                    run.text = ""

prs.save(PPTX)
print("saved")
