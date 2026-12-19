from __future__ import annotations

import json
import math
import tkinter as tk
from tkinter import simpledialog
import tkinter.font as tkfont
import sys
import ctypes
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from uuid import uuid4


APP_NAME = "提示词库"
DATA_DIR = Path(__file__).resolve().parent / "data"
PROMPT_FILE = DATA_DIR / "prompts.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
ICON_FILE = Path(__file__).resolve().parent / "assets" / "prompt_cat_white.ico"

PALETTES = {
    "苔绿": {"bg": "#F2F5F1", "panel": "#FFFFFF", "panel2": "#E9F0EA", "text": "#20332C", "muted": "#78877E", "line": "#DDE6DE", "side": "#173C35", "side_text": "#E8F1EC", "accent": "#C9825D", "soft": "#F3E4DA"},
    "海盐蓝": {"bg": "#F0F5F7", "panel": "#FFFFFF", "panel2": "#E6EFF2", "text": "#1D3440", "muted": "#758994", "line": "#DBE6EA", "side": "#183D50", "side_text": "#E9F3F6", "accent": "#438FA0", "soft": "#DFEEF0"},
    "薰衣草": {"bg": "#F4F1F8", "panel": "#FFFFFF", "panel2": "#EEE8F5", "text": "#302A40", "muted": "#82798E", "line": "#E5DDED", "side": "#3D3154", "side_text": "#F2EDF8", "accent": "#927DB9", "soft": "#EAE3F4"},
    "暖陶色": {"bg": "#F8F2ED", "panel": "#FFFFFF", "panel2": "#F2E8E0", "text": "#3E302B", "muted": "#8C7B72", "line": "#EADFD6", "side": "#52392F", "side_text": "#F6EEE9", "accent": "#C66F52", "soft": "#F5E2D9"},
}


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def prompt_seed() -> list[dict]:
    entries = [
        ("core", "通用指令", "通用指令", "论文,常用", "请直接处理附件中的论文文件。先读取论文、作业要求及我提供的参考样例，再按所选任务模块修改并保存可编辑的 Word 版。只改本次目标涉及的部分；保留未要求修改的内容、研究事实、数据、公式、结论、图表及引用编号。不得编造数据、文献或证据；无法核实的内容标出供我确认，不要猜。区分原文事实、文献证据、分析推论和待验证假设。完成后简要列出改动及未能核实项。"),
        ("c1", "去除生硬的 AI 式表达并理顺全文", "论文内容", "去AI感,逻辑", "通读全文，修改重复、空泛、模板化或不自然的表达及段落衔接，使语言准确、简洁、自然且符合学术写作。删去无信息量的套话和不必要的防御性措辞；确需说明的局限集中在结论末段，不能因此隐去关键限制。调整句式和段落逻辑，不改变原意、数据、引文或结论；不为“更像人写”而增添个人经历、证据或观点。"),
        ("c2", "重写摘要（五要素、单段）", "论文内容", "摘要,结构", "将摘要改为一个连贯自然段，依次交代：研究背景及重要性、已有研究空白、本文做了什么/采用什么方法、关键结果（保留准确数据）、结论及意义。不加分项标题，不堆砌过程，不夸大结果；原文没有的信息不得补造。"),
        ("c3", "检查结构与论证逻辑", "论文内容", "结构,论证", "检查全文主线、章节顺序、段落衔接、重复内容及论据是否支撑结论。指出影响理解的具体问题并直接修订；每一节服务于研究问题，避免只罗列概念或文献。未经要求不大幅重写章节；无法由原文或现有文献支持的论点标出，不擅自补写。"),
        ("c4", "深化理论/案例分析", "论文内容", "理论,案例", "围绕每个核心案例，写清“具体事实或机制 → 如何影响对象/行为 → 产生何种结果或体验 → 理论如何解释”。理论应解释案例，不要只做概念分类。适用时补充对照或反事实分析，但须有材料依据。明确区分已证实事实与理论推测，不把推测写成实证结论。"),
        ("c5", "学术语言与术语校对", "论文内容", "语言,术语", "校对语法、搭配、冗长句、重复表述及口语化措辞；统一中英文术语、缩写、变量和符号。保留专业含义、论证强度、数据和引用。只改语言与一致性问题，不扩写内容。"),
        ("c6", "逐项核对引文与参考文献", "论文内容", "引用,文献", "逐条检查正文引文与文末条目是否对应，并按我给的期刊/论文样例统一作者、题名、刊名、年份、卷期、页码、DOI及编号格式。需要事实核验时查原始可靠来源；不以课件替代其背后的原始文献（若本次要求如此）。不得猜 DOI 或虚构来源；疑似错误、缺失或无法核实项单列出来。"),
        ("f1", "按参考论文统一全文格式", "论文格式", "模板,全篇", "以附件中的格式样例/期刊论文为准，逐项比对页面设置、字体字号、标题层级、段落与行距、页眉页脚、目录、图表、引文和参考文献，并统一全文。不要只套用通用模板；无法从样例判断的格式先沿用原稿并列出。内容修改范围：[仅格式 / 同时按内容模块修改]。"),
        ("f2", "修正正文引文及上下标", "论文格式", "引用,上下标", "按样例修正文内引用、图表来源和参考文献格式。正文文献编号与文末条目逐一对应；文末编号保持样例规定的普通/上标格式，不混淆。变量、单位、化学式和引用中的上下标在正文、表格、图注及附录保持一致；使用 Word 原生上标/下标格式，不用普通字符或下划线伪装。"),
        ("f3", "组图、图片引用与图注", "论文格式", "组图,图注", "按正文内容安排图片位置；正文在相关论述处逐幅引用每张子图，语句自然，不集中堆图号或生硬重复“如图所示”。组图按样例编号和排版，子图标记用英文半角括号如 (a)、(b)；图注逐幅说明并标明来源及原图号。需要从文献取图时只按要求截取原图并组合，不擅自重绘；检查裁切完整、清晰度、尺寸一致和排版紧凑。文献编号仍按样例格式。"),
        ("f4", "三线表与表格排版", "论文格式", "表格,三线表", "按参考样例逐表检查标题位置、表头、线条、字体、字号、对齐、列宽、单元格留白及跨页方式。若样例为三线表，去除竖线和多余横线，只保留规范顶线、表头线、底线。修正溢出版心、难读或不合理拆页；不改表格数据。"),
        ("f5", "版面检查与终稿核对", "论文格式", "PDF,终稿", "完成修改后导出 PDF 预览并逐页检查：异常空白、误设段前分页、标题孤行、图表/图注分离、图片裁切或模糊、表格拆分页、字体或字号不一致。按样例修复版面，不为压页数删改内容。最后核对引文与文献、图表编号、上下标和页码；报告检查范围及仍未解决项。若无法导出或查看 PDF，明确说明未做版面核查。"),
        ("ppt-core", "PPT 通用制作规则", "PPT制作", "PPT,通用,质量规则", "先从材料提炼核心结论和证据，再安排叙事；每页只讲一个重点，标题写结论。优先用示意图、流程、时间线、对比图和有来源的数据图替代大段文字；图表标清口径、单位、时间和来源。区分事实、推断与建议，不编造数据、引用或图片来源；缺证据处标待核实。保持版式、字号、留白和配色一致，优先用可编辑元素。交付前检查内容、逻辑、溢出、对齐、图注和页码。"),
        ("ppt-brief", "PPT 简报卡｜收集制作要求", "PPT制作", "PPT,简报,需求", "制作关于【主题】的 PPT。用途/听众：【】；时长或页数：【】；目标：【听众听完后理解、相信或采取什么行动】。材料：【附件、链接或请检索】；必须包含/避免：【】；风格/模板：【】；交付：【可编辑 PPTX、备注、PDF 等】。未知项用默认值并说明假设，不要连续追问。默认 16:9、中文、8–12 页、结论先行；服从用户给的要求和模板。"),
        ("ppt-directions", "PPT 可视化选方向｜先看样稿", "PPT制作", "PPT,视觉,决策", "先不做全稿。给出 3 个有实质差异的方向，各用一张封面和一张代表性内容页呈现，标出标题、信息区、图像/图表位置和主色。各用一句话说明叙事方式、适用场景和取舍，并推荐一个。可给 2–3 种结构选择（问题驱动、时间线、横向比较等）。允许组合选择，如“B 的案例图 + C 的结构”；我说“直接做”时按最佳方案推进。"),
        ("ppt-outline", "PPT 大纲｜检查故事线", "PPT制作", "PPT,大纲,结构", "根据简报和材料，按页给出：页码｜结论式标题｜本页要证明什么｜关键证据｜建议图示。控制在【页数/时长】内，检查重复、跳步和证据缺口；不确定事实单列待核实。先给大纲确认；我说“直接做”则继续制作。"),
        ("ppt-create", "PPT 直接制作｜从材料到成稿", "PPT制作", "PPT,制作,交付", "按【已确认方向/模板】制作完整 PPT：依据【材料】，面向【听众】，控制【页数/时长】。逐页给出结论标题、精简正文、视觉方案及必要来源/图注；另附【讲稿备注/逐字稿】。保留指定元素，内容可追溯，不确定处标注。优先保证故事线和证据；交付成品并简报检查结果。"),
        ("ppt-revise", "PPT 改稿｜按约束修订", "PPT制作", "PPT,改稿,模板", "修改附件 PPT，目标：【】。遵守老师/客户要求：【】；保留：【页码、图片、模板、品牌元素】；可调整：【】。改动明确时直接修订；不改变数据含义或删必要证据。检查修改页与前后衔接、引用、备注和渲染版式，并简述改动。"),
        ("ppt-tech", "论文/技术型 PPT｜证据与口径", "PPT制作", "PPT,论文,技术,证据", "将【论文/技术材料】转成面向【听众】的汇报，按“问题—方法/结构—关键证据—局限—意义”组织。数值保留条件、单位和来源，区分实测、仿真、目标与推断。跨研究比较须统一或说明样本、条件、定义和年份；口径不同就分组，不强行排名。优先用原图并标图号/来源；重绘不得改变数据。附引用和讲解备注。"),
        ("ppt-notes", "PPT 演讲备注｜逐页讲解", "PPT制作", "PPT,备注,讲稿", "为附件 PPT 按页写适配【时长】的演讲备注：解释本页主旨、图表读法及前后衔接；补充背景，不照抄整页。数据、术语和引用与幻灯片一致，标出建议强调处。超时先压缩重复背景，保留关键证据和结论。"),
        ("ppt-polish", "PPT 逐页打磨｜按反馈闭环", "PPT制作", "PPT,迭代,修改", "按反馈修改：【页码 + 反馈】。只改受影响部分，保留已确认内容；检查信息层级、文字密度、对齐留白、图表标注/来源及跨页一致性。反馈与原始数据或要求冲突时指出并给出最小改法，返回文件和变更摘要。"),
        ("ppt-review", "PPT 交付复核｜检查渲染", "PPT制作", "PPT,检查,终稿", "逐页检查最终渲染：文字越界/过小、遮挡、对齐边距、对比度、图片裁切、图表单位/图注、页码和备注。对照材料核内容、对照来源核引用，修复明确问题后复查受影响页。说明仍需人工确认项；不要只检查源文件对象而跳过渲染。"),
    ]
    result = []
    for pid, title, category, tags, body in entries:
        result.append({"id": pid, "title": title, "category": category, "tags": [x.strip() for x in tags.split(",")], "content": body, "is_custom": False, "created_at": now_text(), "updated_at": now_text(), "versions": [{"version": 1, "content": body, "note": "初始版本", "timestamp": now_text()}]})
    return result


VIEWS = ("全部提示词", "我的收藏", "我的提示词")
INBOX = "未分类"


class PromptApp(tk.Tk):
    def __init__(self):
        if sys.platform == "win32":
            ctypes.windll.user32.SetProcessDPIAware()
        super().__init__()
        self.title(APP_NAME)
        if ICON_FILE.exists():
            try:
                self.iconbitmap(default=str(ICON_FILE))
            except tk.TclError:
                pass
        self.scale_ui = max(1, self.winfo_fpixels("1i") / 96)
        self.px = lambda n: round(n * self.scale_ui)
        self.geometry(f"{min(self.px(1280), self.winfo_screenwidth()-32)}x{min(self.px(820), self.winfo_screenheight()-100)}")
        self.minsize(980, 600)
        self.categories = ["论文内容", "论文格式", "PPT制作", "通用指令", "自定义"]
        self.paper_categories = ["论文内容", "论文格式"]
        self.drag = None
        self.scroll_job = None
        self.prompts = self.load_prompts()
        self.merge_categories([], self.prompts)
        self.settings = self.load_settings()
        self.filter_category = "全部提示词"
        self.search_text = tk.StringVar()
        self.selected_ids: set[str] = set()
        self.current_id = "c1"
        self.status_var = tk.StringVar(value="提示词保存在本机；编辑后会自动记录版本。")
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.bind("<Control-n>", lambda _e: self.open_editor())
        self.bind("<Control-f>", lambda _e: self.search_entry.focus_set())
        self.bind("<Control-k>", self.quick)
        self.search_text.trace_add('write',lambda *args:self.refresh_list())
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.rebuild_ui()

    def load_prompts(self) -> list[dict]:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if not PROMPT_FILE.exists():
            prompts = prompt_seed()
            self.write_json(PROMPT_FILE, {"schema_version": 1, "prompts": prompts})
            return prompts
        try:
            data = json.loads(PROMPT_FILE.read_text(encoding="utf-8"))
            prompts = data.get("prompts", [])
            self.categories = data.get("categories", self.categories)
            self.paper_categories = data.get("paper_categories", self.paper_categories)
            for item in prompts:
                item.setdefault("versions", [{"version": 1, "content": item.get("content", ""), "note": "导入", "timestamp": now_text()}])
                item.setdefault("is_custom", False)
            return prompts
        except (OSError, json.JSONDecodeError, AttributeError) as exc:
            messagebox.showwarning("提示词库读取失败", f"无法读取本地数据：{exc}\n程序会载入内置初始库。原数据文件不会被覆盖。")
            return prompt_seed()

    def load_settings(self) -> dict:
        defaults = {"palette": "苔绿", "dark": False, "banner": ""}
        try:
            if SETTINGS_FILE.exists():
                defaults.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            pass
        if defaults.get("palette") not in PALETTES:
            defaults["palette"] = "苔绿"
        return defaults

    @staticmethod
    def write_json(path: Path, data: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = path.with_suffix(path.suffix + ".tmp")
        temp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp_path.replace(path)

    def merge_categories(self, names, items):
        for name in names:
            if isinstance(name, str) and name.strip() and name not in (*VIEWS, INBOX, *self.categories):
                self.categories.append(name)
        for item in items:
            name = item.get("category")
            if not isinstance(name, str) or not name.strip() or name in VIEWS:
                item["category"] = INBOX
            elif name != INBOX and name not in self.categories:
                self.categories.append(name)

    def library_data(self):
        return {"schema_version": 2, "categories": self.categories,
                "paper_categories": self.paper_categories, "prompts": self.prompts}

    def save_library(self) -> None:
        self.write_json(PROMPT_FILE, self.library_data())

    def save_settings(self) -> None:
        self.write_json(SETTINGS_FILE, self.settings)

    def palette(self) -> dict:
        p = PALETTES[self.settings["palette"]].copy()
        if self.settings.get("dark"):
            p.update({"bg": "#151D1A", "panel": "#1D2823", "panel2": "#24312B", "text": "#ECF3EE", "muted": "#A0AEA5", "line": "#35453C", "soft": "#3C3028", "side": "#0F1714", "side_text": "#E7F0EA"})
        return p

    def rebuild_ui(self):
        self.p = p = self.palette()
        for child in self.winfo_children():
            child.destroy()
        if self.settings['palette']=='苔绿' and not self.settings['dark']:
            p.update(bg='#f6f9f7',panel2='#eef3ef',soft='#dfefe6',accent='#23694f',text='#222926',muted='#647069',line='#e3e9e5')
        self.configure(bg=p['line'])
        self.style.configure("TEntry",padding=7)
        self.style.configure("TCombobox",padding=6)
        self.style.configure("Vertical.TScrollbar",arrowsize=10)
        self.columnconfigure(2,weight=1)
        self.rowconfigure(0,weight=1)
        x=self.px
        self.heading=tkfont.Font(self,family="Microsoft YaHei UI",size=11,weight="bold")
        self.sub=tkfont.Font(self,family="Microsoft YaHei UI",size=10)
        self.nav=tk.Frame(self,bg=p['panel2'],width=x(194))
        self.nav.grid(row=0,column=0,sticky='ns')
        self.nav.pack_propagate(False)
        top=tk.Frame(self.nav,bg=p['panel2'])
        top.pack(fill='x',padx=x(23),pady=x(27))
        self.label(top,'语',16,True,'white',bg=p['accent'],width=2,pady=x(3)).pack(side='left')
        self.label(top,'提示词库',15,True).pack(side='left',padx=x(10))
        self.label(self.nav,'工作空间',10,False,p['muted']).pack(anchor='w',padx=x(23),pady=x(12))
        self.nav_box=tk.Frame(self.nav,bg=p['panel2'])
        self.nav_box.pack(fill='x',padx=x(12))
        for name,cmd in [('⚙　外观与设置',self.settings_menu),('◇　提示词工坊',self.open_workshop),('⌕　快捷搜索   Ctrl K',self.quick)]:
            self.nav_button(self.nav,name,cmd).pack(side='bottom',fill='x',padx=x(12),pady=x(4))
        bar=tk.Frame(self.nav,bg=p['panel2'])
        bar.pack(fill='x',padx=x(18),pady=(x(10),x(4)))
        self.label(bar,'分类',10,False,p['muted']).pack(side='left')
        self.category_count_label=self.label(bar,'',9,False,p['muted'])
        self.category_count_label.pack(side='left',padx=(x(5),0))
        tk.Button(bar,text='＋',command=self.edit_category,bg=p['soft'],fg=p['accent'],bd=0,cursor='hand2',font=self.sub,width=2,pady=x(3)).pack(side='right')
        area=tk.Frame(self.nav,bg=p['panel2'])
        area.pack(fill='both',expand=True,padx=x(10))
        self.folders=lb=tk.Canvas(area,width=x(174),bg=p['panel2'],highlightthickness=0,cursor='hand2')
        scroll=ttk.Scrollbar(area,command=lb.yview)
        scroll.pack(side='right',fill='y')
        lb.config(yscrollcommand=scroll.set)
        lb.pack(fill='both',expand=True)
        lb.bind('<Button-1>',self.pick_folder)
        lb.bind('<Button-3>',self.folder_menu)
        lb.bind('<MouseWheel>',lambda e:lb.yview_scroll(-int(e.delta/120),'units'))
        lb.bind('<Configure>',lambda e:self.draw_folder_rows())
        mid=tk.Frame(self,width=x(336),bg=p['panel'])
        mid.grid(row=0,column=1,sticky='ns',padx=(0,1))
        mid.pack_propagate(False)
        row=tk.Frame(mid,bg=p['panel'])
        row.pack(fill='x',padx=x(21),pady=x(25))
        self.list_count=self.label(row,'',14,True)
        self.list_count.pack(side='left')
        self.button(row,'＋',self.open_editor,'primary').pack(side='right')
        search=tk.Frame(mid,bg=p['bg'],highlightthickness=1,highlightbackground=p['line'])
        search.pack(fill='x',padx=x(20),pady=(0,x(16)))
        self.icon(search,'⌕',p['bg']).pack(side='left',padx=x(8))
        self.label(search,'Ctrl F',9,False,p['muted']).pack(side='right',padx=x(8))
        self.search_entry=tk.Entry(search,textvariable=self.search_text,bg=p['bg'],fg=p['text'],insertbackground=p['text'],font=self.sub,bd=0,width=10)
        self.search_entry.pack(fill='x',expand=True,side='left',ipady=x(10))
        self.search_entry.bind('<Escape>',lambda e:self.search_text.set(''))
        self.list_canvas=c=tk.Canvas(mid,highlightthickness=0,bg=p['panel'],cursor='hand2')
        c.pack(fill='both',expand=True,padx=x(12))
        c.bind('<Button-1>',self.select_card)
        c.bind('<B1-Motion>',self.drag_move)
        c.bind('<ButtonRelease-1>',self.drag_end)
        self.bind('<Escape>',lambda e:self.cancel_drag())
        c.bind('<MouseWheel>',lambda e:c.yview_scroll(-int(e.delta/120),'units'))
        c.configure(yscrollincrement=x(32))
        self.detail=d=tk.Frame(self,bg=p['panel'],padx=x(36),pady=x(26))
        d.grid(row=0,column=2,sticky='nsew')
        row=tk.Frame(d,bg=p['panel'])
        row.pack(fill='x')
        self.button(row,'复制提示词',self.copy_modules,'primary').pack(side='right')
        self.button(row,'编辑',self.open_editor_current).pack(side='right',padx=x(8))
        self.star=self.button(row,'☆',self.favorite,'plain')
        self.star.pack(side='right')
        self.detail_category=self.label(row,'',10,False,p['muted'])
        self.detail_category.pack(side='left')
        self.detail_title=self.label(d,'',20,True,justify='left',anchor='w',wraplength=x(470))
        self.detail_title.pack(fill='x',pady=(x(49),x(10)))
        d.bind('<Configure>',lambda e:self.detail_title.config(wraplength=max(100,e.width-x(78))))
        self.detail_meta=self.label(d,'',10,False,p['muted'],anchor='w')
        self.detail_meta.pack(fill='x')
        tk.Frame(d,height=1,bg=p['line']).pack(fill='x',pady=x(26))
        self.banner=tk.Canvas(d,height=112,highlightthickness=0)
        if self.settings['banner']:
            self.banner.pack(fill='x')
            self.banner.bind('<Configure>',lambda e:self.draw_banner())
        self.status_var.set('拖到左侧分类即可移动   ·   右键分类可管理')
        self.label(d,'',9,False,p['muted'],textvariable=self.status_var).pack(side='bottom',anchor='w',pady=(x(12),0))
        bottom=tk.Frame(d,bg=p['panel'])
        bottom.pack(side='bottom',fill='x')
        self.button(bottom,'组合复制',self.copy_complete).pack(side='left')
        self.button(bottom,'版本记录',self.open_versions,'plain').pack(side='right')
        self.button(bottom,'AI 优化',self.open_workshop,'plain').pack(side='right')
        self.prompt_view=tk.Text(d,width=1,height=1,bg=p['panel'],fg=p['text'],bd=0,highlightthickness=0,font=('Microsoft YaHei UI',13),wrap='char',spacing2=x(9),spacing3=x(13))
        self.prompt_view.pack(fill='both',expand=True,pady=(0,x(15)))
        self.refresh_sidebar()
        self.refresh_list()

    def label(self,parent,text,size=11,bold=False,color=None,**kw):
        return tk.Label(parent,text=text,bg=kw.pop('bg',parent['bg']),fg=color or self.p['text'],font=('Microsoft YaHei UI',size,'bold' if bold else 'normal'),**kw)

    def icon(self,parent,key,bg):
        x=self.px
        c=tk.Canvas(parent,width=x(20),height=x(20),bg=bg,highlightthickness=0)
        color=self.p['muted']
        def line(*pts):
            c.create_line(*map(x,pts),fill=color,width=x(1))
        if key in '⌕⚙':
            c.create_oval(x(3),x(3),x(15),x(15),outline=color,width=x(1))
            if key=='⌕':
                line(13,13,18,18)
            else:
                c.create_oval(x(7),x(7),x(11),x(11),outline=color)
                for angle in range(0,360,45):
                    u,v=math.cos(math.radians(angle)),math.sin(math.radians(angle))
                    line(9+6*u,9+6*v,9+9*u,9+9*v)
        elif key=='◇':
            line(10,2,18,10,10,18,2,10,10,2)
        elif key=='☆':
            line(10,1,13,7,19,7,14,12,16,18,10,15,4,18,6,12,1,7,7,7,10,1)
        else:
            line(3,3,17,3,17,17,3,17,3,3)
            if key in '▦◫': line(10,3,10,17)
            if key in '▦▤': line(3,10,17,10)
        return c

    def nav_button(self,parent,title,cmd,active=False):
        bg=self.p['soft' if active else 'panel2']
        f=tk.Frame(parent,bg=bg,cursor='hand2',padx=self.px(10),pady=self.px(10))
        self.icon(f,title[0],bg).pack(side='left')
        self.label(f,title[1:].strip(),11,False,self.p['accent' if active else 'text']).pack(side='left',padx=self.px(8))
        for widget in [f,*f.winfo_children()]:
            widget.bind('<Button-1>',lambda e:cmd())
        return f

    def refresh_sidebar(self):
        for b in self.nav_box.winfo_children():
            b.destroy()
        for icon,name in zip('▦☆◇',VIEWS):
            self.nav_button(self.nav_box,icon+'　'+name,lambda n=name:self.set_category(n),self.filter_category==name).pack(fill='x',pady=self.px(2))
        self.folder_names = [*self.categories, INBOX]
        self.category_count_label.configure(text=f'· {len(self.folder_names)}')
        self.highlight_folder(self.filter_category)

    def highlight_folder(self, name):
        self.folder_highlight = name
        if hasattr(self,'folders') and self.folders.winfo_exists():
            self.draw_folder_rows()

    def draw_folder_rows(self):
        if not hasattr(self,'folders') or not self.folders.winfo_exists():
            return
        canvas=self.folders
        canvas.delete('all')
        x=self.px
        actual_width=canvas.winfo_width()
        width=actual_width if actual_width>x(80) else x(174)
        row_height=x(38)
        stride=x(43)
        self.folder_row_boxes={}
        for index,name in enumerate(self.folder_names):
            top=x(2)+index*stride
            bottom=top+row_height
            selected=name==getattr(self,'folder_highlight',self.filter_category)
            fill=self.p['soft'] if selected else self.p['panel2']
            ink=self.p['accent'] if selected else self.p['muted']
            box=canvas.create_rectangle(x(1),top,width-x(2),bottom,fill=fill,outline='',width=0)
            self.folder_row_boxes[name]=box
            # Small outlined folder icon, drawn as vector strokes for crisp scaling.
            left=x(12); icon_y=top+x(13)
            canvas.create_rectangle(left,icon_y+x(3),left+x(15),icon_y+x(14),outline=ink,width=x(1))
            canvas.create_rectangle(left+x(1),icon_y,left+x(8),icon_y+x(4),outline=ink,width=x(1),fill=fill)
            count=sum(1 for item in self.prompts if item.get('category')==name)
            badge_text=f'{count:02d}' if count<100 else '99+'
            badge_w=x(27 if count<100 else 31)
            badge_x=width-x(42)-badge_w
            canvas.create_rectangle(badge_x,top+x(10),badge_x+badge_w,bottom-x(10),fill=self.p['panel'] if selected else self.p['line'],outline='')
            canvas.create_text(badge_x+badge_w/2,(top+bottom)/2,text=badge_text,fill=self.p['muted'],font=('Microsoft YaHei UI',8))
            name_x=left+x(24)
            name_max=max(x(26),badge_x-name_x-x(8))
            display=name
            while display and self.sub.measure(display)>name_max:
                display=display[:-2]+'…' if len(display)>2 else display[:-1]
            canvas.create_text(name_x,(top+bottom)/2,text=display,anchor='w',fill=self.p['accent'] if selected else self.p['text'],font=self.sub)
            canvas.create_text(width-x(14),(top+bottom)/2,text='⋯',fill=ink,font=('Microsoft YaHei UI',x(12)))
        canvas.configure(scrollregion=(0,0,width,x(4)+len(self.folder_names)*stride))

    def folder_at(self, y):
        canvas_y=self.folders.canvasy(y)
        stride=self.px(43)
        index=int((canvas_y-self.px(2))//stride)
        if 0<=index<len(self.folder_names):
            top=self.px(2)+index*stride
            if top<=canvas_y<top+self.px(38):
                return self.folder_names[index]

    def pick_folder(self,event):
        name=self.folder_at(event.y)
        if name:
            if event.x>=self.folders.winfo_width()-self.px(30):
                self.open_folder_menu(name,event.x_root,event.y_root)
            else:
                self.set_category(name)
        return 'break'

    def folder_menu(self,event):
        name=self.folder_at(event.y)
        if name:
            self.open_folder_menu(name,event.x_root,event.y_root)
        return 'break'

    def open_folder_menu(self,name,x,y):
        menu=tk.Menu(self,tearoff=False,font=self.sub)
        menu.add_command(label='新建分类',command=self.edit_category)
        if name in self.categories:
            menu.add_command(label='重命名',command=lambda:self.edit_category(name))
            menu.add_command(label='删除分类',command=lambda:self.delete_category(name))
        menu.tk_popup(x,y)

    def edit_category(self,old=None):
        name=simpledialog.askstring('重命名分类' if old else '新建分类','分类名称',initialvalue=old or '',parent=self)
        if name is None:
            return
        name=name.strip()
        if old==name:
            return
        if not name or any(name.casefold()==n.casefold() and n!=old for n in (*VIEWS,*self.folder_names)):
            messagebox.showwarning('分类名称','请输入非空且不重复的分类名称。',parent=self)
            return
        if old:
            self.replace_category(old,name)
        else:
            self.categories.append(name)
        self.save_library()
        self.set_category(name)

    def replace_category(self,old,new):
        for names in (self.categories,self.paper_categories):
            if old in names:
                if new==INBOX:
                    names.remove(old)
                else:
                    names[names.index(old)]=new
        for item in self.prompts:
            if item['category']==old:
                item['category']=new

    def delete_category(self,name):
        count=len(self.filtered_by_category(name))
        if messagebox.askyesno('删除分类',f'删除“{name}”吗？其中的 {count} 条提示词将移至“未分类”，版本记录保留。',parent=self):
            self.replace_category(name,INBOX)
            self.save_library()
            self.set_category(INBOX)

    def drag_target(self,event):
        lb=self.folders
        x,y=event.x_root-lb.winfo_rootx(),event.y_root-lb.winfo_rooty()
        if 0<=x<lb.winfo_width() and 0<=y<lb.winfo_height():
            return self.folder_at(y)

    def drag_move(self,event):
        if not self.drag:
            return
        if self.scroll_job:
            self.after_cancel(self.scroll_job)
            self.scroll_job=None
        key,x,y=self.drag
        if abs(event.x_root-x)+abs(event.y_root-y)<self.px(6):
            return
        target=self.drag_target(event)
        lb=self.folders
        dy=event.y_root-lb.winfo_rooty()
        if target and (dy<self.px(12) or dy>lb.winfo_height()-self.px(12)):
            direction=-1 if dy<self.px(12) else 1
            def scroll():
                self.scroll_job=None
                if self.drag:
                    lb.yview_scroll(direction,'units')
                    self.drag_move(event)
            self.scroll_job=self.after(220,scroll)
        self.highlight_folder(target)
        self.list_canvas.config(cursor='fleur')
        self.status_var.set('松开移至 '+target if target else '拖到左侧分类，按 Esc 取消')

    def cancel_drag(self):
        self.drag=None
        if self.scroll_job:
            self.after_cancel(self.scroll_job)
            self.scroll_job=None
        self.list_canvas.config(cursor='hand2')
        self.highlight_folder(self.filter_category)
        self.status_var.set('拖到左侧分类即可移动   ·   右键分类可管理')

    def drag_end(self,event):
        if not self.drag:
            return
        key,x,y=self.drag
        target=self.drag_target(event)
        self.cancel_drag()
        if not target or abs(event.x_root-x)+abs(event.y_root-y)<self.px(6):
            self.status_var.set('Ctrl + 单击多选组合   ·   拖动可更改分类')
            return
        item=next((v for v in self.prompts if v['id']==key),None)
        if item and item['category']!=target:
            item['category']=target
            self.save_library()
            self.refresh_sidebar()
            self.refresh_list()
        self.status_var.set('所属分类   '+target)

    def favorite(self):
        if self.current_id:
            ids=set(self.settings.get('favorites',[]))
            ids.symmetric_difference_update([self.current_id])
            self.settings['favorites']=list(ids)
            self.save_settings()
            self.refresh_list()

    def settings_menu(self):
        menu=tk.Menu(self,tearoff=False,font=self.sub)
        def change(name):
            self.settings['palette']=name
            self.save_settings()
            self.rebuild_ui()
        for name in PALETTES:
            menu.add_command(label=name,command=lambda k=name:change(k))
        menu.add_separator()
        for title,cmd in [('切换明暗',self.toggle_dark),('更换封面',self.choose_banner),('隐藏封面',self.clear_banner),('导入提示词',self.import_prompts),('导出提示词',self.export_prompts)]:
            menu.add_command(label=title,command=cmd)
        menu.tk_popup(self.winfo_pointerx(),self.winfo_pointery())

    def shorten(self,value,font,width):
        limit=width/self.px(16 if font is self.heading else 14)
        used=0
        for n,ch in enumerate(value):
            used+=0.65 if ch.isascii() else 1
            if used>limit:
                return value[:max(1,n-1)]+'…'
        return value

    def refresh_list(self):
        c=self.list_canvas
        c.delete('all')
        x,p=self.px,self.p
        self.rows=items=self.visible_prompts()
        self.list_count.config(text=f'{self.filter_category}  {len(items)}')
        ids={v['id'] for v in items}
        self.selected_ids.intersection_update(ids)
        if self.current_id not in ids:
            self.current_id=items[0]['id'] if items else None
            self.selected_ids={self.current_id} if items else set()
        if self.current_id and not self.selected_ids:
            self.selected_ids.add(self.current_id)
        self.cards={}
        for i,v in enumerate(items):
            y=x(85)*i
            k=v['id']
            self.cards[k]=c.create_rectangle(0,y,x(311),y+x(77),fill=p['soft' if k in self.selected_ids else 'panel'],outline='')
            for offset,val,font,col in [(23,v['title'],self.heading,'text'),(53,v['content'][:50].replace('\n',' '),self.sub,'muted')]:
                c.create_text(x(14),y+x(offset),text=self.shorten(val,font,x(280)),anchor='w',font=font,fill=p[col])
        if not items:
            c.create_text(x(18),x(28),anchor='w',text='没有匹配的提示词',fill=p['muted'],font=self.sub)
        c.config(scrollregion=(0,0,x(311),len(items)*x(85)))
        self.render_detail()

    def select_card(self,event):
        self.drag=None
        idx=int(self.list_canvas.canvasy(event.y)//self.px(85))
        if not 0<=idx<len(self.rows):
            return
        key=self.rows[idx]['id']
        self.drag=(key,event.x_root,event.y_root)
        if event.state & 4:
            self.selected_ids.symmetric_difference_update([key])
        else:
            self.selected_ids={key}
        if not self.selected_ids:
            self.selected_ids.add(key)
        self.current_id=key if key in self.selected_ids else next(iter(self.selected_ids))
        for k,box in self.cards.items():
            self.list_canvas.itemconfig(box,fill=self.p['soft' if k in self.selected_ids else 'panel'])
        self.render_detail()

    def quick(self,event=None):
        w=tk.Toplevel(self)
        p,x=self.p,self.px
        w.title('快捷搜索')
        w.transient(self)
        w.configure(bg=p['panel'],padx=x(18),pady=x(16))
        w.geometry(f"{x(690)}x{x(472)}+{self.winfo_rootx()+(self.winfo_width()-x(690))//2}+{self.winfo_rooty()+x(74)}")
        w.grab_set()
        q=tk.StringVar()
        entry=tk.Entry(w,textvariable=q,font=('Microsoft YaHei UI',15),bg=p['bg'],fg=p['text'],insertbackground=p['text'],bd=0)
        entry.pack(fill='x',ipady=x(12))
        self.label(w,'↑ ↓ 选择     空格 预览     Enter 复制     Esc 关闭',10,False,p['muted']).pack(side='bottom',pady=x(7))
        preview=tk.Text(w,height=5,wrap='char',font=self.sub,bg=p['bg'],fg=p['text'],bd=0,padx=x(10),pady=x(7))
        results=tk.Listbox(w,font=self.heading,bg=p['panel'],fg=p['text'],selectbackground=p['soft'],selectforeground=p['text'],bd=0,highlightthickness=0,activestyle='none',exportselection=False)
        results.pack(fill='both',expand=True,pady=x(10))
        matches=[]
        def index():
            return (results.curselection() or [0])[0]
        def move(delta):
            if matches:
                pos=(index()+delta)%len(matches)
                results.selection_clear(0,'end')
                results.selection_set(pos)
                results.see(pos)
                if preview.winfo_manager():
                    show()
            return 'break'
        def show(e=None):
            if matches:
                preview.config(state='normal')
                preview.delete('1.0','end')
                preview.insert('1.0',matches[index()]['content'])
                preview.config(state='disabled')
                preview.pack(side='bottom',fill='x',before=results)
            return 'break'
        def search(*args):
            preview.pack_forget()
            words=q.get().casefold().split()
            matches[:]=[v for v in self.prompts if all(word in ' '.join([v['title'],v['category'],*v['tags'],v['content']]).casefold() for word in words)]
            matches.sort(key=lambda v:q.get().casefold() not in v['title'].casefold())
            results.delete(0,'end')
            for v in matches:
                results.insert('end','  '+v['title']+'     ·    '+v['category'])
            if not matches:
                results.insert('end','没有匹配的提示词')
            move(0)
        def accept(e):
            if matches:
                v=matches[index()]
                w.destroy()
                self.copy_text(v['content'],'已复制 '+v['title'])
            return 'break'
        q.trace_add('write',search)
        search()
        for obj in (entry,results):
            obj.bind('<Up>',lambda e:move(-1))
            obj.bind('<Down>',lambda e:move(1))
            obj.bind('<space>',show)
            obj.bind('<Return>',accept)
        results.bind('<Double-Button-1>',accept)
        results.bind('<<ListboxSelect>>',lambda e:show() if preview.winfo_manager() else None)
        w.bind('<Escape>',lambda e:w.destroy())
        entry.focus_set()


    def button(self, parent, text: str, command, kind="soft", **kwargs):
        colors = {
            "primary": (self.p["accent"], "#FFFFFF", self.p["accent"]),
            "soft": (self.p["panel2"], self.p["text"], self.p["soft"]),
            "plain": (self.p["panel"], self.p["muted"], self.p["panel2"]),
            "danger": ("#A44742", "#FFFFFF", "#BD5B55"),
        }
        bg, fg, active = colors[kind]
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg, activebackground=active, activeforeground=fg, relief="flat", bd=0, padx=12, pady=8, cursor="hand2", font=("Microsoft YaHei UI", 9, "bold" if kind == "primary" else "normal"), **kwargs)

    def draw_banner(self) -> None:
        if not hasattr(self, "banner") or not self.banner.winfo_exists():
            return
        canvas = self.banner
        w = canvas.winfo_width()
        if w < 2:
            return
        h = 112
        canvas.delete("all")
        canvas.create_rectangle(0, 0, w, h, fill=self.p["panel2"], outline="")
        canvas.create_oval(w - 240, -120, w - 30, 90, fill=self.p["soft"], outline="")
        canvas.create_oval(w - 170, 18, w - 15, 175, fill=self.p["accent"], outline="")
        canvas.create_oval(w - 124, 29, w - 39, 114, fill=self.p["panel"], outline="")
        canvas.create_arc(w - 205, 18, w - 55, 168, start=28, extent=105, style="arc", outline=self.p["accent"], width=3)
        canvas.create_text(24, 38, anchor="w", text="WRITE  ·  REFINE  ·  REUSE", fill=self.p["muted"], font=("Segoe UI", 9, "bold"))
        canvas.create_text(24, 68, anchor="w", text="让好用的提示词，随时可复用。", fill=self.p["text"], font=("Microsoft YaHei UI", 13, "bold"))
        path = self.settings.get("banner", "")
        if path and Path(path).is_file():
            try:
                if getattr(self, "_cover_path", None) != path:
                    image = tk.PhotoImage(file=path)
                    factor = max(1, math.ceil(image.width() / 180), math.ceil(image.height() / 92))
                    self.banner_image = image.subsample(factor, factor) if factor > 1 else image
                    self._cover_path = path
                canvas.create_image(w - 96, 56, image=self.banner_image, anchor="center")
            except tk.TclError:
                self.settings["banner"] = ""

    def filtered_by_category(self, category: str) -> list[dict]:
        if category == "我的收藏":
            return [v for v in self.prompts if v['id'] in self.settings.get('favorites',[])]
        if category == "全部提示词":
            return self.prompts
        if category == "论文内容":
            return [x for x in self.prompts if x.get("category") == category]
        if category == "论文格式":
            return [x for x in self.prompts if x.get("category") == category]
        if category == "我的提示词":
            return [x for x in self.prompts if x.get("is_custom")]
        return [x for x in self.prompts if x.get("category") == category]

    def visible_prompts(self) -> list[dict]:
        items = self.filtered_by_category(self.filter_category)
        query = self.search_text.get().strip().casefold()
        if query:
            items = [p for p in items if query in (p.get("title", "") + " " + p.get("category", "") + " " + " ".join(p.get("tags", [])) + " " + p.get("content", "")).casefold()]
        return items

    def current_prompt(self) -> dict | None:
        return next((p for p in self.prompts if p["id"] == self.current_id), None)

    def render_detail(self) -> None:
        item = self.current_prompt()
        if item:
            self.detail_category.configure(text=item.get("category", INBOX))
            self.detail_title.configure(text=item.get("title", "未命名提示词"))
            tags = " · ".join(item.get("tags", []))
            self.detail_meta.configure(text=f"{tags or '无标签'}  ·  更新于 {item.get('updated_at', '—')}")
            self.star.config(text='★' if item['id'] in self.settings.get('favorites',[]) else '☆')
            body = item.get("content", "")
        else:
            self.detail_category.configure(text="提示词工作台")
            self.detail_title.configure(text="你的写作工具箱")
            self.detail_meta.configure(text="从左侧选择一条提示词，或在工坊里创作并迭代。")
            self.star.config(text="☆")
            body = "这里预置了论文、PPT 制作等提示词模块。\n\n选择模块后，可复制单条指令，或组合通用规则与所选模块。PPT 分类包含需求简报、视觉选方向、大纲、制作、改稿、讲稿和交付复核。你也可以添加自己的提示词，编辑时会保存版本记录。"
        self.prompt_view.configure(state="normal")
        self.prompt_view.delete("1.0", "end")
        self.prompt_view.insert("1.0", body)
        self.prompt_view.configure(state="disabled")
    def compose(self, items: list[dict], include_core: bool) -> str:
        unique = []
        seen = set()
        for item in items:
            if item["id"] not in seen:
                unique.append(item)
                seen.add(item["id"])
        core = next((p for p in self.prompts if p["id"] == "core"), None)
        ppt_core = next((p for p in self.prompts if p["id"] == "ppt-core"), None)
        parts = []
        has_core = any(p["id"] == "core" for p in unique)
        selected_categories = {v.get("category") for v in unique}
        if include_core and not has_core:
            if core and selected_categories.intersection(self.paper_categories):
                parts.append(core.get("content", ""))
            elif ppt_core and "PPT制作" in selected_categories and not any(v.get("id") == "ppt-core" for v in unique):
                parts.append(ppt_core.get("content", ""))
        for item in unique:
            if item["id"] == "core":
                parts.append(item.get("content", ""))
            else:
                parts.append(f"【{item.get('title', '提示词模块')}】\n{item.get('content', '')}")
        return "\n\n".join(part for part in parts if part.strip())

    def copy_text(self, text: str, status: str) -> None:
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.status_var.set(status)

    def copy_modules(self) -> None:
        items = [p for p in self.prompts if p["id"] in self.selected_ids]
        if not items and self.current_prompt():
            items = [self.current_prompt()]
        self.copy_text(items[0]['content'] if len(items)==1 else self.compose(items, include_core=False), f"已复制 {len(items)} 条模块。")

    def copy_complete(self) -> None:
        items = [p for p in self.prompts if p["id"] in self.selected_ids]
        if not items and self.current_prompt():
            items = [self.current_prompt()]
        self.copy_text(self.compose(items, include_core=True), f"已复制完整组合提示词（{len(items)} 个模块）。")

    def refresh_after_save(self, prompt_id: str) -> None:
        self.save_library()
        self.current_id = prompt_id
        self.selected_ids = {prompt_id}
        self.filter_category = next(v['category'] for v in self.prompts if v['id']==prompt_id)
        self.search_text.set('')
        self.refresh_sidebar()
        self.refresh_list()
        self.status_var.set("已保存到本机提示词库。")

    def upsert_prompt(self, *, prompt_id: str | None, title: str, category: str, tags: list[str], content: str, note: str = "编辑", make_new: bool = False) -> str:
        if prompt_id and not make_new:
            item = next((p for p in self.prompts if p["id"] == prompt_id), None)
        else:
            item = None
        category = category if category in self.folder_names else INBOX
        if item:
            if content != item.get("content", ""):
                versions = item.setdefault("versions", [])
                versions.append({"version": len(versions) + 1, "content": content, "note": note or "内容优化", "timestamp": now_text()})
            item.update({"title": title, "category": category, "tags": tags, "content": content, "updated_at": now_text()})
            saved_id = item["id"]
        else:
            saved_id = str(uuid4())
            timestamp = now_text()
            self.prompts.append({"id": saved_id, "title": title, "category": category, "tags": tags, "content": content, "is_custom": True, "created_at": timestamp, "updated_at": timestamp, "versions": [{"version": 1, "content": content, "note": note or "新建", "timestamp": timestamp}]})
        self.refresh_after_save(saved_id)
        return saved_id

    def open_editor(self, item: dict | None = None) -> None:
        PromptEditor(self, item=item, on_save=lambda data: self.upsert_prompt(prompt_id=item["id"] if item else None, **data))

    def open_editor_current(self) -> None:
        item = self.current_prompt()
        if item:
            self.open_editor(item)

    def open_versions(self) -> None:
        item = self.current_prompt()
        if item:
            VersionDialog(self, item, self.restore_version)

    def restore_version(self, prompt_id: str, version: dict) -> None:
        item = next((p for p in self.prompts if p["id"] == prompt_id), None)
        if not item:
            return
        if messagebox.askyesno("恢复版本", f"将 v{version.get('version')} 的内容恢复为新版本？\n现有版本会保留。", parent=self):
            self.upsert_prompt(prompt_id=prompt_id, title=item["title"], category=item["category"], tags=item.get("tags", []), content=version.get("content", ""), note=f"从 v{version.get('version')} 恢复")

    def delete_current(self) -> None:
        item = self.current_prompt()
        if item:
            self.delete_prompt(item["id"])

    def delete_prompt(self, prompt_id: str, confirm: bool = True) -> None:
        item = next((p for p in self.prompts if p["id"] == prompt_id), None)
        if not item:
            return
        if item["id"] == "core":
            messagebox.showinfo("不能删除", "通用指令是组合复制的基础模块，不能删除。你可以编辑它。", parent=self)
            return
        if not confirm or messagebox.askyesno("删除提示词", f"确定删除“{item['title']}”及其版本记录吗？", parent=self):
            self.prompts = [p for p in self.prompts if p["id"] != prompt_id]
            self.selected_ids.discard(prompt_id)
            self.current_id = None
            self.save_library()
            self.refresh_sidebar()
            self.refresh_list()
            self.status_var.set("提示词已删除。")

    def set_category(self, category: str) -> None:
        self.filter_category = category
        self.search_text.set("")
        self.list_canvas.yview_moveto(0)
        self.refresh_sidebar()
        self.refresh_list()

    def change_palette(self, _event=None) -> None:
        self.settings["palette"] = self.palette_var.get()
        self.save_settings()
        self.rebuild_ui()

    def toggle_dark(self) -> None:
        self.settings["dark"] = not self.settings.get("dark", False)
        self.save_settings()
        self.rebuild_ui()

    def choose_banner(self) -> None:
        path = filedialog.askopenfilename(parent=self, title="选择封面插画", filetypes=[("PNG / GIF 图片", "*.png *.gif"), ("所有文件", "*.*")])
        if path:
            self.settings["banner"] = path
            self.rebuild_ui()
            self.save_settings()
            self.draw_banner()

    def clear_banner(self) -> None:
        self.settings["banner"] = ""
        self.save_settings()
        self.banner.pack_forget()

    def import_prompts(self) -> None:
        path = filedialog.askopenfilename(parent=self, title="导入提示词 JSON", filetypes=[("JSON 文件", "*.json")])
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            incoming = data.get("prompts", [])
            self.merge_categories(data.get('categories',[]),[])
            for name in data.get('paper_categories',[]):
                if name in self.categories and name not in self.paper_categories:
                    self.paper_categories.append(name)
            existing_ids = {p["id"] for p in self.prompts}
            added = 0
            for item in incoming:
                if not isinstance(item, dict) or not item.get("title") or not item.get("content"):
                    continue
                item = dict(item)
                if item.get("id") in existing_ids:
                    item["id"] = str(uuid4())
                item.setdefault("id", str(uuid4()))
                item.setdefault("category", "自定义")
                self.merge_categories([], [item])
                item.setdefault("tags", [])
                item.setdefault("is_custom", True)
                item.setdefault("created_at", now_text())
                item.setdefault("updated_at", now_text())
                item.setdefault("versions", [{"version": 1, "content": item["content"], "note": "导入", "timestamp": now_text()}])
                self.prompts.append(item)
                existing_ids.add(item["id"])
                added += 1
            self.save_library()
            self.refresh_sidebar()
            self.refresh_list()
            self.status_var.set(f"导入完成：新增 {added} 条，现有内容已保留。")
        except (OSError, json.JSONDecodeError, AttributeError) as exc:
            messagebox.showerror("导入失败", f"文件无法读取或格式不正确：\n{exc}", parent=self)

    def export_prompts(self) -> None:
        path = filedialog.asksaveasfilename(parent=self, title="导出提示词库", defaultextension=".json", initialfile="语集_提示词库.json", filetypes=[("JSON 文件", "*.json")])
        if not path:
            return
        try:
            self.write_json(Path(path), self.library_data())
            self.status_var.set("提示词库已导出。")
        except OSError as exc:
            messagebox.showerror("导出失败", str(exc), parent=self)

    def open_workshop(self) -> None:
        PromptWorkshop(self, source=self.current_prompt(), on_save=self.upsert_prompt)

    def on_close(self) -> None:
        self.destroy()


class PromptEditor(tk.Toplevel):
    def __init__(self, parent: PromptApp, item: dict | None, on_save):
        super().__init__(parent)
        self.parent_app = parent
        self.item = item
        self.on_save = on_save
        p = parent.p
        self.title("编辑提示词" if item else "新建提示词")
        self.geometry("720x650")
        self.minsize(600, 520)
        self.configure(bg=p["bg"])
        self.transient(parent)
        self.grab_set()
        wrap = tk.Frame(self, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)
        tk.Label(wrap, text="提示词详情", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w")
        tk.Label(wrap, text="编辑后会保留历史版本；标题、标签和正文都可以继续调整。", bg=p["bg"], fg=p["muted"], font=("Microsoft YaHei UI", 9)).pack(anchor="w", pady=(4, 14))
        tk.Label(wrap, text="标题", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 9, "bold")).pack(anchor="w")
        self.title_var = tk.StringVar(value=item.get("title", "") if item else "")
        ttk.Entry(wrap, textvariable=self.title_var).pack(fill="x", pady=(5, 12))
        row = tk.Frame(wrap, bg=p["bg"])
        row.pack(fill="x", pady=(0, 12))
        tk.Label(row, text="分类", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 9, "bold")).pack(side="left")
        self.category_var = tk.StringVar(value=item['category'] if item else parent.filter_category if parent.filter_category in parent.folder_names else INBOX)
        category = ttk.Combobox(row, textvariable=self.category_var, values=parent.folder_names, state="readonly", width=17)
        category.pack(side="left", padx=(8, 22))
        tk.Label(row, text="标签（用逗号分隔）", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 9, "bold")).pack(side="left")
        self.tags_var = tk.StringVar(value=", ".join(item.get("tags", [])) if item else "")
        ttk.Entry(row, textvariable=self.tags_var).pack(side="left", fill="x", expand=True, padx=(8, 0))
        tk.Label(wrap, text="提示词正文", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 9, "bold")).pack(anchor="w")
        text_wrap = tk.Frame(wrap, bg=p["panel"], highlightbackground=p["line"], highlightthickness=1)
        text_wrap.pack(fill="both", expand=True, pady=(5, 12))
        self.body = tk.Text(text_wrap, wrap="word", bd=0, relief="flat", padx=12, pady=10, bg=p["panel"], fg=p["text"], font=("Microsoft YaHei UI", 10), insertbackground=p["text"])
        self.body.pack(fill="both", expand=True)
        if item:
            self.body.insert("1.0", item.get("content", ""))
        tk.Label(wrap, text="本次修改说明（用于版本记录）", bg=p["bg"], fg=p["muted"], font=("Microsoft YaHei UI", 9)).pack(anchor="w")
        self.note_var = tk.StringVar(value="编辑优化")
        ttk.Entry(wrap, textvariable=self.note_var).pack(fill="x", pady=(4, 12))
        buttons = tk.Frame(wrap, bg=p["bg"])
        buttons.pack(fill="x")
        if item and item["id"] != "core":
            parent.button(buttons, "删除", self.delete_item, kind="danger").pack(side="left")
        parent.button(buttons, "取消", self.destroy, kind="plain").pack(side="right", padx=(7, 0))
        parent.button(buttons, "保存", self.save, kind="primary").pack(side="right")
        self.bind("<Control-Return>", lambda _e: self.save())

    def save(self):
        title = self.title_var.get().strip()
        content = self.body.get("1.0", "end-1c").strip()
        if not title or not content:
            messagebox.showwarning("还缺少内容", "请填写提示词标题和正文。", parent=self)
            return
        tags = [x.strip() for x in self.tags_var.get().split(",") if x.strip()]
        self.on_save({"title": title, "category": self.category_var.get(), "tags": tags, "content": content, "note": self.note_var.get().strip()})
        self.destroy()

    def delete_item(self):
        if self.item and messagebox.askyesno("删除提示词", f"确定删除“{self.item['title']}”及其版本记录吗？", parent=self):
            self.parent_app.delete_prompt(self.item["id"], confirm=False)
            self.destroy()


class VersionDialog(tk.Toplevel):
    def __init__(self, parent: PromptApp, item: dict, on_restore):
        super().__init__(parent)
        self.parent_app = parent
        self.item = item
        self.on_restore = on_restore
        p = parent.p
        self.title(f"版本记录 · {item['title']}")
        self.geometry("760x540")
        self.configure(bg=p["bg"])
        self.transient(parent)
        self.grab_set()
        outer = tk.Frame(self, bg=p["bg"], padx=20, pady=18)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="版本历史", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 17, "bold")).pack(anchor="w")
        body = tk.Frame(outer, bg=p["bg"])
        body.pack(fill="both", expand=True, pady=(14, 12))
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self.listbox = tk.Listbox(body, width=25, bg=p["panel"], fg=p["text"], selectbackground=p["accent"], selectforeground="#FFFFFF", relief="flat", highlightthickness=1, highlightbackground=p["line"], font=("Microsoft YaHei UI", 9))
        self.listbox.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.preview = tk.Text(body, wrap="word", bg=p["panel"], fg=p["text"], relief="flat", padx=12, pady=10, font=("Microsoft YaHei UI", 10))
        self.preview.grid(row=0, column=1, sticky="nsew")
        self.versions = item.get("versions", [])
        for v in reversed(self.versions):
            self.listbox.insert("end", f"v{v.get('version')}  ·  {v.get('timestamp', '')}\n   {v.get('note', '')}")
        self.listbox.bind("<<ListboxSelect>>", self.show_version)
        if self.versions:
            self.listbox.selection_set(0)
            self.show_version()
        buttons = tk.Frame(outer, bg=p["bg"])
        buttons.pack(fill="x")
        parent.button(buttons, "恢复为新版本", self.restore, kind="primary").pack(side="right")
        parent.button(buttons, "关闭", self.destroy, kind="plain").pack(side="right", padx=7)

    def selected_version(self):
        selection = self.listbox.curselection()
        if not selection:
            return None
        return list(reversed(self.versions))[selection[0]]

    def show_version(self, _event=None):
        version = self.selected_version()
        if version:
            self.preview.delete("1.0", "end")
            self.preview.insert("1.0", version.get("content", ""))

    def restore(self):
        version = self.selected_version()
        if version:
            self.on_restore(self.item["id"], version)
            self.destroy()


class PromptWorkshop(tk.Toplevel):
    def __init__(self, parent: PromptApp, source: dict | None, on_save):
        super().__init__(parent)
        self.parent_app = parent
        self.source = source
        self.on_save = on_save
        p = parent.p
        self.title("提示词工坊")
        self.geometry("820x740")
        self.minsize(660, 600)
        self.configure(bg=p["bg"])
        self.transient(parent)
        self.grab_set()
        outer = tk.Frame(self, bg=p["bg"], padx=24, pady=20)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="提示词工坊", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 19, "bold")).pack(anchor="w")
        tk.Label(outer, text="描述新用途或改进方向，复制创作指令给 AI；把 AI 的结果粘贴回来即可保存。", bg=p["bg"], fg=p["muted"], font=("Microsoft YaHei UI", 9), wraplength=760, justify="left").pack(anchor="w", pady=(4, 13))
        self.title_var = tk.StringVar(value=(source.get("title", "") if source else "新提示词"))
        self.category_var = tk.StringVar(value=source['category'] if source else parent.filter_category if parent.filter_category in parent.folder_names else INBOX)
        row = tk.Frame(outer, bg=p["bg"])
        row.pack(fill="x", pady=(0, 10))
        tk.Label(row, text="标题", bg=p["bg"], fg=p["text"]).pack(side="left")
        ttk.Entry(row, textvariable=self.title_var).pack(side="left", fill="x", expand=True, padx=(7, 18))
        tk.Label(row, text="分类", bg=p["bg"], fg=p["text"]).pack(side="left")
        ttk.Combobox(row, textvariable=self.category_var, values=parent.folder_names, state="readonly", width=15).pack(side="left", padx=(7, 0))
        tk.Label(outer, text="本次需求 / 优化意见", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 9, "bold")).pack(anchor="w")
        self.request = tk.Text(outer, height=5, wrap="word", bd=0, padx=10, pady=8, bg=p["panel"], fg=p["text"], font=("Microsoft YaHei UI", 10), insertbackground=p["text"])
        self.request.pack(fill="x", pady=(4, 11))
        if source:
            self.request.insert("1.0", "请按我的新要求调整这条提示词，并说明本次主要改变。")
        tk.Label(outer, text="AI 生成结果（粘贴到此处）", bg=p["bg"], fg=p["text"], font=("Microsoft YaHei UI", 9, "bold")).pack(anchor="w")
        self.result = tk.Text(outer, wrap="word", bd=0, padx=10, pady=9, bg=p["panel"], fg=p["text"], font=("Microsoft YaHei UI", 10), insertbackground=p["text"])
        self.result.pack(fill="both", expand=True, pady=(4, 10))
        if source:
            self.result.insert("1.0", source.get("content", ""))
        actions = tk.Frame(outer, bg=p["bg"])
        actions.pack(fill="x")
        parent.button(actions, "复制给 AI", self.copy_request, kind="soft").pack(side="left")
        if source:
            parent.button(actions, "保存为新版本", self.save_update, kind="primary").pack(side="right")
        parent.button(actions, "另存为新提示词", self.save_new, kind="primary" if not source else "plain").pack(side="right", padx=7)
        parent.button(actions, "关闭", self.destroy, kind="plain").pack(side="right", padx=(0, 7))

    def copy_request(self):
        request_text = self.request.get("1.0", "end-1c").strip() or "请为下述用途设计一条简洁、可直接使用的提示词。"
        source_text = self.source.get("content", "（新建提示词，无旧版本）") if self.source else "（新建提示词）"
        text = f"请为我创作或优化一条高质量提示词。优先明确任务、输入、约束和输出格式，语言简洁，尽量节省 token；不要编造要求，不要附加无关解释。请只输出可复制使用的提示词正文。\n\n【标题】\n{self.title_var.get().strip() or '待命名'}\n\n【原提示词】\n{source_text}\n\n【本次需求】\n{request_text}"
        self.parent_app.copy_text(text, "创作指令已复制。发给 AI 后，将结果粘贴到下方。")

    def get_result(self):
        title = self.title_var.get().strip()
        content = self.result.get("1.0", "end-1c").strip()
        if not title or not content:
            messagebox.showwarning("还缺少内容", "请填写标题，并将 AI 返回的提示词粘贴到结果框。", parent=self)
            return None
        return title, content

    def save_update(self):
        data = self.get_result()
        if not data or not self.source:
            return
        title, content = data
        note = self.request.get("1.0", "end-1c").strip()[:100] or "提示词优化"
        self.on_save(prompt_id=self.source["id"], title=title, category=self.category_var.get(), tags=self.source.get("tags", []), content=content, note=note)
        self.destroy()

    def save_new(self):
        data = self.get_result()
        if not data:
            return
        title, content = data
        self.on_save(prompt_id=None, title=title, category=self.category_var.get(), tags=["工坊"], content=content, note="工坊新建", make_new=True)
        self.destroy()


if __name__ == "__main__":
    PromptApp().mainloop()
