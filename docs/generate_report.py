from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = PROJECT_DIR / "docs" / "CampusSec_Lab_项目说明与复现手册.docx"

INK = RGBColor(23, 35, 48)
BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(85, 99, 112)
RISK = RGBColor(155, 28, 28)
SAFE = RGBColor(6, 118, 71)
TABLE_FILL = "E8EEF5"
CALLOUT_FILL = "F4F6F9"


def set_font(run, size=None, color=None, bold=None, name="Microsoft YaHei"):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd")) or OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}")) or OxmlElement(f"w:{margin}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)


def set_table_geometry(table, widths):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    tbl_w.set(qn("w:w"), "9360")
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        grid.append(grid_col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Inches(widths[idx] / 1440)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)


def style_paragraph(p, after=6, before=0, line=1.25):
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    for run in p.runs:
        set_font(run, size=11, color=INK)


def para(doc, text="", style=None, bold_prefix=None):
    p = doc.add_paragraph(style=style)
    if bold_prefix and text.startswith(bold_prefix):
        r1 = p.add_run(bold_prefix)
        set_font(r1, size=11, color=INK, bold=True)
        r2 = p.add_run(text[len(bold_prefix):])
        set_font(r2, size=11, color=INK)
    else:
        r = p.add_run(text)
        set_font(r, size=11, color=INK)
    style_paragraph(p)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(text)
    set_font(r, size=11, color=INK)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25


def numbered(doc, title, action, principle, result):
    p = doc.add_paragraph(style="List Number")
    r = p.add_run(title)
    set_font(r, size=11, color=DARK_BLUE, bold=True)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.25
    for label, text in (("操作：", action), ("原理：", principle), ("预期现象：", result)):
        q = doc.add_paragraph()
        q.paragraph_format.left_indent = Inches(0.38)
        q.paragraph_format.space_after = Pt(4)
        q.paragraph_format.line_spacing = 1.25
        a = q.add_run(label)
        set_font(a, size=10.5, color=MUTED, bold=True)
        b = q.add_run(text)
        set_font(b, size=10.5, color=INK)


def add_callout(doc, title, text, risk=False):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    shade_cell(cell, "FEF3F2" if risk else CALLOUT_FILL)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    set_font(r, size=11, color=RISK if risk else DARK_BLUE, bold=True)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.25
    set_font(p2.add_run(text), size=10.5, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths)
    for i, value in enumerate(headers):
        cell = table.cell(0, i)
        shade_cell(cell, TABLE_FILL)
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(value)
        set_font(r, size=10, color=DARK_BLUE, bold=True)
    for row_data in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row_data):
            cells[idx].width = Inches(widths[idx] / 1440)
            p = cells[idx].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            set_font(p.add_run(value), size=10, color=INK)
            set_cell_margins(cells[idx])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25
    for name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 14, 7),
        ("Heading 3", 12, DARK_BLUE, 10, 5),
    ):
        style = styles[name]
        style.font.name = "Microsoft YaHei"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    for name in ("List Bullet", "List Number"):
        style = styles[name]
        style.font.name = "Microsoft YaHei"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(11)
        style.paragraph_format.left_indent = Inches(0.375)
        style.paragraph_format.first_line_indent = Inches(-0.188)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.25


def setup_page(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)
    header = section.header.paragraphs[0]
    header.text = "CampusSec Lab  |  本地 Web 渗透测试项目说明"
    header.paragraph_format.space_after = Pt(0)
    set_font(header.runs[0], size=9, color=MUTED)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.text = "仅限本地授权实验  |  Portfolio Document"
    set_font(footer.runs[0], size=9, color=MUTED)


def build_document():
    doc = Document()
    configure_styles(doc)
    setup_page(doc)

    kicker = doc.add_paragraph()
    kicker.paragraph_format.space_after = Pt(8)
    set_font(kicker.add_run("CYBERSECURITY INTERNSHIP PORTFOLIO"), size=10, color=BLUE, bold=True)
    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    set_font(title.add_run("CampusSec Lab"), size=25, color=INK, bold=True)
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(18)
    set_font(subtitle.add_run("校园二手交易平台 Web 渗透测试、修复与复测操作手册"), size=14, color=MUTED)
    para(doc, "适用场景：大二学生网络安全实习项目展示  |  技术栈：Python + Flask + SQLite + unittest")
    add_callout(
        doc,
        "授权与安全边界",
        "本文档中的全部测试步骤只针对自建本地应用 http://127.0.0.1:5000。"
        "任何真实网站、学校系统或他人设备均不属于测试范围；未经授权不得实施测试。",
        risk=True,
    )

    heading(doc, "1. 项目概述", 1)
    para(
        doc,
        "本项目模拟一个校园二手交易平台，提供商品搜索、反馈预览与订单查看功能。"
        "项目故意保留三类可控脆弱逻辑，并提供同页面安全模式对照，使测试者能够完整展示“发现、验证、修复、复测”的工作流程。",
    )
    heading(doc, "1.1 简历可用描述", 2)
    para(
        doc,
        "独立搭建基于 Flask/SQLite 的本地 Web 靶场，对 SQL 注入、反射型 XSS 与 IDOR 越权进行验证和风险分析；"
        "实现参数化查询、模板输出编码与对象级权限校验修复方案，并以 4 项自动化复测用例验证安全闭环。",
    )
    heading(doc, "1.2 成果清单", 2)
    for item in [
        "可在本机运行的模拟业务靶场，具备脆弱模式与安全模式切换。",
        "三项漏洞的操作步骤、技术原理、影响分析与修复对照。",
        "自动化复测脚本，验证安全模式能够拦截既有攻击输入。",
        "适用于作品集展示和面试讲解的结构化说明材料。",
    ]:
        bullet(doc, item)

    heading(doc, "2. 环境与启动", 1)
    add_table(
        doc,
        ["项目项", "说明"],
        [
            ("项目目录", r"D:\CyberSec_Internship_Pentest_Lab"),
            ("运行环境", "Windows、Python 3.10+、浏览器"),
            ("本地地址", "http://127.0.0.1:5000"),
            ("演示账号", "alice / alice123；bob / bob123"),
        ],
        [2100, 7260],
    )
    numbered(doc, "启动项目", r"双击项目根目录的 run_lab.bat；或在 PowerShell 执行 .\.venv\Scripts\python.exe app.py。", "Flask 在本地创建 HTTP 服务，SQLite 数据库保存演示数据；应用仅绑定环回地址，外部设备无法直接访问。", "控制台显示 Local training lab，浏览器可打开首页。")
    numbered(doc, "确认授权范围", "仅在浏览器地址栏使用 127.0.0.1:5000 页面进行实验。", "渗透测试的第一原则是先有明确授权，再执行验证；本项目用本地隔离范围训练方法论。", "首页顶部持续显示本地实验警示。")
    numbered(doc, "重置实验数据", "需要恢复初始状态时，在首页点击“重置演示数据”。", "可重复实验必须具有确定的初始数据，避免上一次操作影响证据和复测结论。", "退出登录，商品和订单恢复为默认记录。")

    heading(doc, "3. 测试方法与风险分级", 1)
    para(doc, "本项目采用黑盒操作复现结合白盒代码对照的方法：先从页面输入和响应判断漏洞，再查看脆弱/安全分支的实现差异，最后以自动化用例确认修复结果。")
    add_table(
        doc,
        ["编号", "漏洞", "风险", "核心影响", "修复原则"],
        [
            ("V-01", "SQL 注入", "高", "越权读取商品记录", "参数化查询"),
            ("V-02", "反射型 XSS", "中", "浏览器执行非预期脚本", "输出编码"),
            ("V-03", "IDOR 越权", "高", "读取他人订单隐私", "对象级授权"),
        ],
        [800, 1850, 850, 2920, 2940],
    )

    heading(doc, "4. 漏洞一：SQL 注入", 1)
    heading(doc, "4.1 目标与原理", 2)
    para(doc, "商品搜索页面在脆弱模式下将用户输入直接拼入 SQL 查询语句。当输入包含 SQL 控制符时，原本应作为“搜索数据”的内容会被数据库解释为“查询逻辑”，导致过滤条件失效。")
    numbered(doc, "进入实验页面", "从首页选择“SQL 注入”，保持“脆弱模式”。", "先明确被测入口和当前代码状态，才能形成可重复证据。", "页面出现关键词输入框与执行逻辑区域。")
    numbered(doc, "执行正常检索基线", "输入“教材”并搜索。", "基线请求用于证明功能正常行为，便于后续与异常结果对比。", "仅返回“网络安全教材”记录。")
    numbered(doc, "输入本地验证载荷", r"输入 ' OR 1=1 --  并搜索。", "单引号结束原字符串；OR 1=1 使条件恒真；注释符使后续残余语句失效。", "脆弱模式显示 3 条商品记录，包括本不应通过关键词搜索得到的记录。")
    numbered(doc, "切换安全模式复测", "保留同一输入，点击“安全模式”。", "参数化查询将输入当作普通文本参数，而非 SQL 结构，因此控制符无法改变查询语义。", "页面返回 0 条结果，攻击输入失效。")
    add_callout(doc, "修复要点", "代码中安全分支使用 `WHERE name LIKE ? OR description LIKE ?` 并传入绑定参数。参数化查询是阻止注入的首要控制，输入过滤不能替代它。")

    heading(doc, "5. 漏洞二：反射型 XSS", 1)
    heading(doc, "5.1 目标与原理", 2)
    para(doc, "反馈预览功能会将本次提交内容回显到 HTML 页面。若程序将用户内容作为可信 HTML 直接输出，浏览器就可能把其中脚本当作页面代码执行，这类现象称为反射型跨站脚本漏洞。")
    numbered(doc, "进入反馈预览", "从首页进入“反射型 XSS”，保持“脆弱模式”。", "测试关注的是输入从请求进入 HTML 响应的输出点。", "页面出现反馈输入框和预览区域。")
    numbered(doc, "输入验证载荷", r"输入 <script>document.body.dataset.xss='triggered'</script> 并点击“预览反馈”。", "该载荷不联网、不读取隐私，仅设置页面属性，用于确认脚本执行事实。", "脆弱模式下脚本作为 HTML 被解释执行。")
    numbered(doc, "切换安全模式复测", "点击“安全模式”，再次提交同样文本。", "模板自动转义会把尖括号编码为文本表示，浏览器不再把内容解析为脚本标签。", "预览区域显示脚本文本而非执行脚本。")
    add_callout(doc, "修复要点", "不要对不可信输入使用绕过转义的渲染方式；应根据 HTML、属性、JavaScript 或 URL 等输出上下文采用对应编码，并结合 CSP 作为纵深防护。")

    heading(doc, "6. 漏洞三：IDOR 对象级越权", 1)
    heading(doc, "6.1 目标与原理", 2)
    para(doc, "IDOR（不安全直接对象引用）发生于应用仅根据 URL 中的对象编号返回数据，却没有校验当前用户是否有权访问该对象。用户已经登录并不代表可以读取任何订单。")
    numbered(doc, "登录测试账号", "点击登录，使用 alice / alice123。", "越权测试需要建立已认证但权限有限的身份，区别于未登录访问。", "顶部导航显示 Alice Zhang。")
    numbered(doc, "查看本人订单", "访问订单编号 1001 的脆弱模式页面。", "先证明 Alice 对自身资源拥有合法访问权限。", "显示 Alice 的地址与电话。")
    numbered(doc, "更换对象编号", "将订单切换到编号 1002，仍保持脆弱模式。", "攻击者常通过递增或猜测资源标识符尝试访问他人对象；根因是缺少资源归属校验。", "页面泄露 Bob 的地址与电话，证明存在越权。")
    numbered(doc, "安全模式复测", "切换到安全模式后再次访问订单 1002。", "服务端在返回订单前比较 owner_id 与当前会话用户 id，不满足归属关系即拒绝。", "返回 403，订单数据不再泄露。")
    add_callout(doc, "修复要点", "每一次读取、修改或删除对象时都应执行服务端授权判断。随机化 ID 可以降低猜测效率，但不能替代授权控制。")

    heading(doc, "7. 自动化复测与证据记录", 1)
    para(doc, "人工复现用于说明问题，自动化复测用于确保修复后同类风险不会在后续修改中回归。")
    numbered(doc, "执行复测脚本", r"在 PowerShell 中进入项目目录，执行 .\.venv\Scripts\python.exe -m unittest discover -s tests -v。", "测试客户端直接向 Flask 路由发送确定请求，快速对比脆弱和安全分支响应。", "命令行输出 4 项测试通过并以 OK 结束。")
    add_table(
        doc,
        ["测试用例", "验证内容", "通过标准"],
        [
            ("test_sqli...", "同一注入载荷在两模式的结果差异", "脆弱返回 3 条；安全返回 0 条"),
            ("test_xss...", "安全模式是否执行/回显脚本", "安全响应只含转义文本"),
            ("test_idor...", "Alice 是否能读取 Bob 订单", "安全模式返回 403"),
            ("test_remote...", "靶场是否限制到本机", "非环回来源返回 403"),
        ],
        [2450, 3780, 3130],
    )
    heading(doc, "7.1 建议保存的作品集证据", 2)
    for item in [
        "首页及三个漏洞页面在脆弱/安全模式下的对比截图。",
        "自动化测试全部通过的控制台截图。",
        "本说明文书与 README 中的简历项目描述。",
        "面试时只展示本地实验地址与授权边界声明。",
    ]:
        bullet(doc, item)

    heading(doc, "8. 知识点速记与面试问答", 1)
    add_table(
        doc,
        ["问题", "回答要点"],
        [
            ("参数化查询为何有效？", "SQL 结构预先确定，输入只作为参数值绑定，无法改变查询语义。"),
            ("XSS 与 SQL 注入共同点？", "不可信数据被错误解释成可执行代码；防护必须对应解释上下文。"),
            ("登录后为何仍会越权？", "认证确认“你是谁”，授权判断“你能访问什么”，二者不能混同。"),
            ("如何证明修复有效？", "使用相同载荷复测，并将预期拦截行为固化为自动化回归测试。"),
        ],
        [2600, 6760],
    )

    heading(doc, "9. 复现记录模板", 1)
    para(doc, "完成每个实验后，可以按以下格式记录，形成个人测试报告素材。")
    add_table(
        doc,
        ["字段", "填写内容"],
        [
            ("漏洞编号/名称", "例如：V-01 / SQL 注入"),
            ("入口与前置条件", "页面路径、登录账号、脆弱或安全模式"),
            ("测试输入", "仅记录本地实验使用的载荷或操作"),
            ("观察结果与影响", "返回数据、页面现象、泄露字段"),
            ("根因与修复建议", "代码原因、对应防护原则"),
            ("复测结论", "安全模式结果、自动化测试结果"),
        ],
        [2500, 6860],
    )

    heading(doc, "附录 A：常用命令", 1)
    for command in [
        r"cd D:\CyberSec_Internship_Pentest_Lab",
        r".\run_lab.bat",
        r".\.venv\Scripts\python.exe -m unittest discover -s tests -v",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.left_indent = Inches(0.18)
        r = p.add_run(command)
        set_font(r, size=10.5, color=INK, name="Consolas")

    heading(doc, "附录 B：交付文件", 1)
    para(doc, r"项目目录：D:\CyberSec_Internship_Pentest_Lab")
    para(doc, r"说明文书：D:\CyberSec_Internship_Pentest_Lab\docs\CampusSec_Lab_项目说明与复现手册.docx")
    para(doc, "版本说明：本项目为教学用途的本地安全实验，不包含对外部目标的扫描或攻击能力。")

    doc.save(OUT_PATH)
    return OUT_PATH


if __name__ == "__main__":
    result = build_document()
    print(result)
