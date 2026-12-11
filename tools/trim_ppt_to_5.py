"""把 12 页答辩 PPT 精简为老师要求的 5 页（一次性脚本，含删页 + 改文案 + 讲稿备注）。

注意：只从 sldIdLst 里删元素会留下孤儿关系，保存时会出现
"Duplicate name: ppt/slides/_rels/slideN.xml.rels"，Word/PowerPoint 打不开。
必须同时 prs.part.drop_rel(rId) 把关系删掉。
"""

import copy

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

SRC = r"D:\deepseek\course-design\docs\演示PPT-12页详版.pptx"
DST = r"D:\deepseek\course-design\docs\演示PPT.pptx"

PURPLE = RGBColor(0x67, 0x50, 0xA4)
INK = RGBColor(0x1C, 0x1B, 0x1F)
GREY = RGBColor(0x49, 0x47, 0x53)

prs = Presentation(SRC)

KEEP = [0, 2, 5, 8, 11]  # 封面 / 功能 / 算法 / 伴生模块 / 交付

sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
for index, sld in enumerate(ids):
    if index in KEEP:
        continue
    prs.part.drop_rel(sld.rId)   # 关键：连关系一起删
    sldIdLst.remove(sld)

assert len(prs.slides._sldIdLst) == 5

# ---------- 页码 01..05 ----------
page_numbers = ["01", "02", "03", "04", "05"]
for page_index, slide in enumerate(prs.slides):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text.strip()
        if text.isdigit() and len(text) == 2 and shape.left > Inches(11):
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.text = page_numbers[page_index]

# ---------- 第 4 页：伴生模块（提醒 + 小组件） ----------
slide4 = prs.slides[3]
for shape in slide4.shapes:
    if not shape.has_text_frame:
        continue
    block = shape.text_frame.text
    if "通知：每日提醒" in block:
        shape.text_frame.paragraphs[0].runs[0].text = "伴生模块：每日提醒 + 三个动作 + 桌面小组件"
        for extra in shape.text_frame.paragraphs[0].runs[1:]:
            extra.text = ""
    elif block.strip() == "NOTIFICATION":
        shape.text_frame.paragraphs[0].runs[0].text = "COMPANION MODULE"

table_shape = next((s for s in slide4.shapes if s.has_table), None)
if table_shape is not None:
    tbl = table_shape.table
    for row in tbl.rows:
        row.height = Inches(0.62)
    new_tr = copy.deepcopy(tbl._tbl.tr_lst[-1])
    tbl._tbl.append(new_tr)
    row = tbl.rows[len(tbl.rows) - 1]
    row.height = Inches(0.62)
    values = [
        ("独立入口", 13),
        ("桌面小组件：显示今日待复习与总词数，点「去复习」直达复习页", 12),
        ("主 App 暴露只读 ContentProvider（total / due，exported=false），主 App 回前台自动刷新", 12),
    ]
    for index, (text, size) in enumerate(values):
        cell = row.cells[index]
        cell.text = ""
        frame = cell.text_frame
        frame.word_wrap = True
        run = frame.paragraphs[0].add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.color.rgb = INK
    # 表格整体上移一点，给多出来的一行留空间
    table_shape.top = Inches(2.05)

# ---------- 第 5 页：技术栈 + 收尾口径 ----------
slide5 = prs.slides[4]

box = slide5.shapes.add_textbox(Inches(0.85), Inches(5.45), Inches(11.6), Inches(0.7))
frame = box.text_frame
frame.word_wrap = True
run = frame.paragraphs[0].add_run()
run.text = (
    "技术栈：单 Activity + MVVM + Repository；AGP 9 内置 Kotlin · Room 2.8.5 + KSP · "
    "WorkManager 2.12.0 · OkHttp 5.5.1 + Gson；domain 层纯 Kotlin，可 JVM 单测"
)
run.font.size = Pt(12)
run.font.color.rgb = GREY

for shape in slide5.shapes:
    if not shape.has_text_frame:
        continue
    for paragraph in shape.text_frame.paragraphs:
        full = "".join(r.text for r in paragraph.runs)
        if "录屏（两段" in full:
            paragraph.runs[0].text = (
                "演示视频两段：主 App 走复习 / 测试 / 统计 / 联网；伴生模块拍桌面小组件与主 App 打通。"
                "按老师要求不做线下答辩，材料以仓库 + 开发文档 + 视频为准"
            )
            for extra in paragraph.runs[1:]:
                extra.text = ""

# ---------- 讲稿备注 ----------
NOTES = [
    "第 1 页 · 封面（约 30 秒）\n"
    "我是徐聪，202405100228，物联网 242。选题 B4 单词记忆，同时交主 App（2 学分）和伴生模块（1 学分）。"
    "一句话定位：本地优先的艾宾浩斯复习 App，词库、进度全部在手机本地，联网只用来补例句和发音。"
    "仓库 github.com/XuCong-0920/course-design，40 次提交，v1.0.0 已签名。后面五页只有四块内容：功能覆盖、自定义算法、伴生模块、交付质量；界面细节看演示视频。",

    "第 2 页 · 功能与课程最低复杂度（约 70 秒）\n"
    "七块功能：词库管理、CSV/JSON 导入、每日复习、测试模式、学习统计、联网能力、桌面小组件。"
    "重点看底部这条对照：课程 7 条最低标准逐条打勾——界面含列表到详情、Room 持久化、通知、协程 + ViewModel、权限降级、"
    "自定义算法、加载/空/错误三态。测试模式要强调一句：它不写库，避免刷题把间隔刷到 180 天。",

    "第 3 页 · 自定义算法：简化 SM-2（约 70 秒）\n"
    "三档反馈映射到 q：不认识 2、模糊 3、认识 5。不认识就归零并 10 分钟后重来；模糊和认识都算通过，间隔按 1 天、3 天、"
    "之后「旧间隔 × 旧 EF」增长；EF 按这条公式增减，夹在 1.3 到 2.8，间隔再夹在 1 到 180 天。"
    "上限防止背熟后再也见不到，下限防止同一天反复刷。算法层不认识 WordEntity，时间由调用方注入 now，所以跨闰日这类断言能写死。"
    "这条逻辑有 11 个纯 JVM 用例；真机上点一次「认识」后库里 EF 2.6、到期时间正好加 86,400,000 毫秒。",

    "第 4 页 · 伴生模块（约 80 秒）\n"
    "伴生模块选题 P3 通知提醒中心：负责什么时候提醒、提醒什么、点了去哪。调度用 WorkManager 周期任务，首次延迟到下一个 20:00，"
    "进程被杀、重启都能自恢复，所以不申请精确闹钟权限；触发前先查 countDue，为 0 就不发，避免空提醒被关权限；"
    "通知三个动作：去复习、10 分钟后、今天不提醒；权限被拒不崩溃不反复弹，我的页红字说明。"
    "最后一行是独立入口：桌面小组件，不打开 App 就能看到今日待复习，点「去复习」直接进复习页，数据走主 App 的只读 ContentProvider。"
    "实测 id=1001、channel=review_reminder、importance=3、actions=3，WorkSpec 里 interval=86400000 与 delay=600000 两行都对得上。",

    "第 5 页 · 交付质量与仓库（约 50 秒）\n"
    "66 个纯 JVM 单测加 9 个仪器化测试全绿；40 次有意义的提交，按数据层、逻辑层、UI 联调拆分；"
    "四类踩坑都写进了 README：AGP 9 内置 Kotlin、KSP 的 sourceSets、复习页三档按钮被遮挡、Gson 取值类型。"
    "clone 下来 ./gradlew :app:assembleDebug 就能出包，release 包在 docs/release 下，签名 V2。"
    "下面请看两段演示视频。",
]

for page_index, slide in enumerate(prs.slides):
    slide.notes_slide.notes_text_frame.text = NOTES[page_index]

prs.save(DST)
print("saved", DST, "pages:", len(prs.slides._sldIdLst))
