"""生成课件中的线框示意图与状态机图。

全部画面均为虚构界面草图，不使用任何真实系统截图；数据为虚构样例。
输出：docs/wireframes/*.png 与 docs/wireframes/svg/*.svg。
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "docs" / "wireframes"
OUT_SVG = OUT / "svg"

plt.rcParams["font.family"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

INK = "#1F2937"
MUTED = "#6B7280"
LINE = "#CBD5E1"
BG = "#FFFFFF"
CANVAS = "#EEF2F6"
PRIMARY = "#1F3A5F"
NAVY = "#0F2438"
ACCENT = "#2E9E8F"
WARN = "#C2703D"
SOFT = "#F8FAFC"

W, H = 1280, 800

STATUS_COLOR = {
    "草稿": ("#E2E8F0", "#334155"),
    "已发布": ("#DBEAFE", "#1D4ED8"),
    "报名截止": ("#FEF3C7", "#92400E"),
    "进行中": ("#D1FAE5", "#047857"),
    "已结束": ("#E0E7FF", "#3730A3"),
    "已复盘": ("#F1F5F9", "#475569"),
}


def new_fig(w=W, h=H):
    fig = plt.figure(figsize=(w / 100.0, h / 100.0), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, color=CANVAS))
    return fig, ax


def rbox(ax, x, y, w, h, text="", fc=BG, ec=LINE, lw=1.2, fs=13, color=INK,
         weight="normal", ha="left", pad=14, radius=8, va="center", ls="solid"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%d" % radius,
                                fc=fc, ec=ec, lw=lw, linestyle=ls))
    if text:
        tx = x + pad if ha == "left" else x + w / 2.0
        ax.text(tx, y + h / 2.0, text, fontsize=fs, color=color, va=va, ha=ha,
                weight=weight, linespacing=1.6)


def label(ax, x, y, text, fs=13, color=INK, weight="normal", ha="left"):
    ax.text(x, y, text, fontsize=fs, color=color, va="center", ha=ha, weight=weight)


def chip(ax, x, y, text, fs=12, w=None, h=30):
    fc, tc = STATUS_COLOR.get(text, ("#E2E8F0", "#334155"))
    w = w or (16 + 15 * len(text))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=14", fc=fc, ec=fc))
    ax.text(x + w / 2.0, y + h / 2.0, text, fontsize=fs, color=tc, ha="center", va="center")
    return w


def shell(ax, breadcrumb, tabs=None, active_tab=0):
    ax.add_patch(Rectangle((0, 0), W, 56, color=PRIMARY))
    label(ax, 24, 28, "会员空间平台 · 员工工作台", fs=15, color="white", weight="bold")
    label(ax, W - 24, 28, "运营专员 · 华东站点", fs=12, color="#CBD5E1", ha="right")
    ax.add_patch(Rectangle((0, 56), 190, H - 56, color=NAVY))
    nav = ["首页", "会员", "活动", "商机", "知识库", "报表", "设置"]
    for i, item in enumerate(nav):
        y = 92 + i * 54
        if item == "活动":
            ax.add_patch(Rectangle((0, y), 190, 44, color="#173C5C"))
            ax.add_patch(Rectangle((0, y), 4, 44, color=ACCENT))
            label(ax, 30, y + 22, item, fs=13, color="white", weight="bold")
        else:
            label(ax, 30, y + 22, item, fs=13, color="#9DB2C6")
    label(ax, 220, 90, breadcrumb, fs=12, color=MUTED)
    if tabs:
        x = 220
        for i, t in enumerate(tabs):
            w = 26 + 20 * len(t)
            if i == active_tab:
                ax.add_patch(FancyBboxPatch((x, 108), w, 34, boxstyle="round,pad=0,rounding_size=6",
                                            fc=PRIMARY, ec=PRIMARY))
                ax.text(x + w / 2.0, 125, t, fontsize=12, color="white", ha="center", va="center")
            else:
                ax.text(x + w / 2.0, 125, t, fontsize=12, color=MUTED, ha="center", va="center")
            x += w + 12


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    OUT_SVG.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / (name + ".png"), dpi=100, facecolor=CANVAS)
    fig.savefig(OUT_SVG / (name + ".svg"), facecolor=CANVAS)
    plt.close(fig)
    print("wrote", name)


def draw_state_machine():
    fig, ax = new_fig(1280, 430)
    order = ["草稿", "已发布", "报名截止", "进行中", "已结束", "已复盘"]
    desc = [
        "方案 8 项填完\n提交审批",
        "审批通过\n邀约与报名开启",
        "到达截止时间\n或名额满后锁定",
        "活动开始\n签到与记录",
        "活动结束\n数据归档",
        "复盘填写完成\n商机抽取启动",
    ]
    bw, bh = 170, 92
    for i, (name, d) in enumerate(zip(order, desc)):
        x = 56 + i * 196
        rbox(ax, x, 34, bw, bh, "", fc=BG, ec=LINE, lw=1.4)
        fc, tc = STATUS_COLOR[name]
        ax.add_patch(FancyBboxPatch((x + 14, 46), bw - 28, 28, boxstyle="round,pad=0,rounding_size=14", fc=fc, ec=fc))
        ax.text(x + bw / 2.0, 60, name, fontsize=13, color=tc, ha="center", va="center", weight="bold")
        ax.text(x + bw / 2.0, 96, d, fontsize=9.5, color=MUTED, ha="center", va="center", linespacing=1.5)
        if i < 5:
            ax.annotate("", xy=(x + bw + 24, 80), xytext=(x + bw + 2, 80),
                        arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.5))
    label(ax, 56, 168, "回退与例外规则", fs=14, weight="bold", color=PRIMARY)
    rules = [
        ("已发布 → 草稿", "未产生报名时可撤回修改；已产生报名只能补充说明，不删改历史记录"),
        ("报名截止 → 已发布", "仅运营主管可延长截止时间一次，需在活动日志写明原因"),
        ("进行中 → 已结束", "以签到关闭为准；未签到名单自动进入待核对清单"),
        ("已结束 → 已复盘", "复盘指标与结论齐全后进入已复盘；超 3 个工作日未复盘进入待办提醒"),
    ]
    for i, (a, b) in enumerate(rules):
        x = 56 + (i % 2) * 612
        y = 196 + (i // 2) * 108
        rbox(ax, x, y, 596, 92, "", fc=BG, ec=LINE)
        rbox(ax, x + 16, y + 14, 236, 28, a, fc="#EEF4F8", ec="#EEF4F8", fs=11, color=PRIMARY, weight="bold")
        label(ax, x + 16, y + 64, b, fs=10.5, color=INK)
    save(fig, "state_machine")

def draw_activity_list():
    fig, ax = new_fig()
    shell(ax, "活动 / 活动列表", tabs=None)
    label(ax, 220, 168, "活动列表", fs=22, weight="bold")
    rbox(ax, 940, 146, 130, 38, "新建活动", fc=PRIMARY, ec=PRIMARY, fs=13, color="white", ha="center")
    rbox(ax, 1084, 146, 150, 38, "导出名单", fc=BG, ec=LINE, fs=13, color=INK, ha="center")
    filters = ["状态：全部", "类型：全部", "时间：本月", "关键词"]
    x = 220
    for f in filters:
        w = 90 + 14 * len(f)
        rbox(ax, x, 208, w, 34, f, fc=BG, ec=LINE, fs=12, color=MUTED, ha="center")
        x += w + 12
    cols = [("活动名称", 220, 300), ("类型", 520, 120), ("时间", 640, 190),
            ("报名 / 名额", 830, 150), ("状态", 980, 120), ("操作", 1100, 130)]
    ax.add_patch(Rectangle((220, 260), 1012, 40, color="#E2E8F0"))
    for name, cx, cw in cols:
        label(ax, cx + 10, 280, name, fs=12, color="#334155", weight="bold")
    rows = [
        ("春季供应链对接会", "闭门会", "03-18 13:30", "46 / 50", "已发布"),
        ("会员开放日 · 智能制造", "会员专享", "03-22 09:30", "78 / 80", "报名截止"),
        ("园区政策解读公开课", "公开", "03-25 14:00", "112 / 120", "进行中"),
        ("跨境结算闭门研讨", "闭门会", "03-28 14:00", "18 / 20", "草稿"),
        ("产业链供需对接午宴", "会员专享", "03-12 11:30", "60 / 60", "已结束"),
        ("季度会员沙龙复盘会", "会员专享", "03-05 15:00", "42 / 50", "已复盘"),
    ]
    for i, (name, typ, when, seat, st) in enumerate(rows):
        y = 300 + i * 62
        ax.add_patch(Rectangle((220, y), 1012, 62, color=BG if i % 2 == 0 else SOFT, ec="#E5E7EB", lw=0.6))
        label(ax, 230, y + 31, name, fs=12)
        label(ax, 530, y + 31, typ, fs=12, color=MUTED)
        label(ax, 650, y + 31, when, fs=12, color=MUTED)
        label(ax, 840, y + 31, seat, fs=12)
        chip(ax, 990, y + 16, st)
        label(ax, 1110, y + 31, "详情 / 更多", fs=11, color=PRIMARY)
    label(ax, 220, 700, "提示：报名数达到名额后自动关闭报名并进入候补队列；状态列点击可查看状态流转记录。", fs=11, color=MUTED)
    save(fig, "activity_list")


def draw_plan():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 基本信息", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"], active_tab=0)
    label(ax, 220, 180, "春季供应链对接会", fs=20, weight="bold")
    chip(ax, 470, 166, "草稿")
    label(ax, 220, 214, "闭门会 · 03-18 13:30-17:00 · 50 个名额 · 负责人：活动运营组", fs=12, color=MUTED)
    label(ax, 220, 258, "方案模板 8 项要素", fs=15, weight="bold", color=PRIMARY)
    items = [
        ("1 活动目标", "为会员企业提供供应链上下游的定向对接，形成可跟进的需求线索"),
        ("2 目标人群", "会员企业中采购、供应链负责人；本场控制在 50 人以内"),
        ("3 内容与议程", "主题分享 40 分钟 + 圆桌 40 分钟 + 自由对接 60 分钟"),
        ("4 嘉宾与资源", "2 位行业嘉宾、3 家采购方、场地与茶歇供应商"),
        ("5 时间与场地", "03-18 13:30-17:00，A 栋 3 层多功能厅"),
        ("6 预算与审批", "场地、茶歇、物料合计报审批单，金额以审批单为准"),
        ("7 宣传与物料", "邀请函、议程单页、签到二维码、现场指引牌"),
        ("8 风险与预案", "嘉宾临时缺席的替补名单、超员时的候补与分流方案"),
    ]
    for i, (k, v) in enumerate(items):
        y = 282 + i * 56
        rbox(ax, 220, y, 1012, 48, "", fc=BG, ec="#E5E7EB")
        label(ax, 236, y + 24, k, fs=12, color=PRIMARY, weight="bold")
        label(ax, 400, y + 24, v, fs=12, color=INK)
    label(ax, 220, 750, "全部 8 项填写完成后，「提交审批」按钮才可用；缺项会以红色标记在左侧目录。", fs=11, color=MUTED)
    save(fig, "plan")


def draw_publish():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 发布与名额", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"])
    ax.add_patch(Rectangle((760, 56), 520, H - 56, color="#E8EEF5"))
    label(ax, 220, 186, "发布前检查（4 项全绿才可发布）", fs=18, weight="bold")
    checks = [
        ("方案 8 项要素齐全", "已确认"),
        ("预算审批单已通过", "审批单编号见审批中心"),
        ("宣传物料已过品牌审核", "邀请函 v2 已通过"),
        ("场地与嘉宾已确认", "两位嘉宾均已回复"),
    ]
    for i, (k, v) in enumerate(checks):
        y = 226 + i * 66
        rbox(ax, 220, y, 500, 52, "", fc=BG, ec=LINE)
        ax.add_patch(Rectangle((238, y + 16), 20, 20, fc="#D1FAE5", ec=ACCENT))
        label(ax, 250, y + 26, "✓", fs=12, color=ACCENT)
        label(ax, 272, y + 26, k, fs=12)
        label(ax, 640, y + 26, v, fs=11, color=MUTED, ha="right")
    label(ax, 220, 520, "名额与候补规则", fs=15, weight="bold", color=PRIMARY)
    rules = ["名额 50 人，候补上限 15 人", "报名数达到名额即锁位，多出人员自动进入候补",
             "每有退位，系统按候补顺序自动递补并发送通知", "闭门会需人工审核，审核通过才占名额"]
    for i, t in enumerate(rules):
        label(ax, 220, 556 + i * 34, "· " + t, fs=12, color=INK)
    rbox(ax, 800, 120, 440, 560, "", fc=BG, ec=LINE)
    label(ax, 824, 152, "发布设置", fs=16, weight="bold", color=PRIMARY)
    fields = [("活动类型", "闭门会"), ("名额", "50"), ("候补上限", "15"),
              ("报名截止", "03-16 18:00"), ("邀约渠道", "站内信 / 企业微信 / 邮件"),
              ("报名审核", "需人工审核")]
    for i, (k, v) in enumerate(fields):
        y = 190 + i * 62
        label(ax, 824, y, k, fs=11, color=MUTED)
        rbox(ax, 824, y + 12, 392, 34, v, fc=SOFT, ec=LINE, fs=12)
    rbox(ax, 824, 590, 190, 44, "保存草稿", fc=BG, ec=LINE, fs=12, ha="center")
    rbox(ax, 1026, 590, 190, 44, "提交并发布", fc=PRIMARY, ec=PRIMARY, fs=12, color="white", ha="center")
    label(ax, 824, 660, "发布即进入「已发布」，开始接受报名与邀约", fs=10, color=MUTED)
    save(fig, "publish")


def draw_enrollment():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 报名管理", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"], active_tab=1)
    cards = [("已报名", "46", "/ 50"), ("候补队列", "3", "上限 15"), ("待审核", "5", "闭门会"), ("已退位", "2", "本场")]
    for i, (k, v, sub) in enumerate(cards):
        x = 220 + i * 258
        rbox(ax, x, 158, 240, 88, "", fc=BG, ec=LINE)
        label(ax, x + 16, 182, k, fs=11, color=MUTED)
        label(ax, x + 16, 214, v, fs=24, weight="bold", color=PRIMARY)
        label(ax, x + 66, 218, sub, fs=11, color=MUTED)
    label(ax, 220, 286, "报名与审核队列", fs=15, weight="bold", color=PRIMARY)
    header = [("姓名", 232), ("企业", 360), ("来源", 600), ("状态", 720), ("操作", 860), ("备注", 1000)]
    ax.add_patch(Rectangle((220, 306), 1012, 36, color="#E2E8F0"))
    for name, cx in header:
        label(ax, cx, 326, name, fs=11, color="#334155", weight="bold")
    rows = [
        ("报名人 A", "星弧精工", "企业微信邀约", "待审核", "通过 / 驳回", "采购负责人"),
        ("报名人 B", "澄川材料", "会员端报名", "待审核", "通过 / 驳回", "供应链经理"),
        ("报名人 C", "南屿物流", "邀请码", "已通过", "查看", "已占名额"),
        ("报名人 D", "远帆电子", "会员端报名", "候补 1", "递补 / 取消", "等待退位"),
        ("报名人 E", "青麓包装", "企业微信邀约", "已通过", "查看", "需接送"),
        ("报名人 F", "启衡设备", "会员端报名", "候补 2", "递补 / 取消", "等待退位"),
    ]
    for i, (a, b, c, d, e, f) in enumerate(rows):
        y = 342 + i * 54
        ax.add_patch(Rectangle((220, y), 1012, 54, fc=BG if i % 2 == 0 else SOFT, ec="#E5E7EB", lw=0.6))
        label(ax, 232, y + 27, a, fs=12)
        label(ax, 360, y + 27, b, fs=12)
        label(ax, 600, y + 27, c, fs=11, color=MUTED)
        label(ax, 720, y + 27, d, fs=12, color=WARN if "待审核" in d else INK)
        label(ax, 860, y + 27, e, fs=11, color=PRIMARY)
        label(ax, 1000, y + 27, f, fs=11, color=MUTED)
    label(ax, 220, 700, "闭门会审核标准：企业属会员且与主题相关；同一企业每场不超过 2 人；审核意见对报名人可见。", fs=11, color=MUTED)
    save(fig, "enrollment")


def draw_checkin():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 签到", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"], active_tab=2)
    label(ax, 220, 186, "现场签到台", fs=18, weight="bold")
    rbox(ax, 220, 206, 620, 120, "", fc=BG, ec=LINE)
    label(ax, 244, 238, "扫码签到", fs=14, weight="bold", color=PRIMARY)
    label(ax, 244, 268, "会员端出示签到码，运营专员扫码后自动写入签到时间", fs=11, color=MUTED)
    rbox(ax, 244, 286, 180, 30, "打开扫码", fc=PRIMARY, ec=PRIMARY, fs=11, color="white", ha="center")
    label(ax, 464, 238, "手动签到", fs=14, weight="bold", color=PRIMARY)
    label(ax, 464, 268, "搜索姓名或企业，核对证件后手动写入，需填写原因", fs=11, color=MUTED)
    rbox(ax, 464, 286, 180, 30, "搜索名单", fc=BG, ec=LINE, fs=11, ha="center")
    label(ax, 220, 360, "实时进度", fs=15, weight="bold", color=PRIMARY)
    rbox(ax, 220, 380, 300, 110, "", fc=BG, ec=LINE)
    label(ax, 240, 412, "已签到 41 / 应到 46", fs=17, weight="bold", color=INK)
    label(ax, 240, 448, "到场率 89.1%（现场口径）", fs=12, color=ACCENT)
    rbox(ax, 556, 380, 284, 110, "", fc=BG, ec=LINE)
    label(ax, 576, 412, "迟到 4 人", fs=17, weight="bold", color=WARN)
    label(ax, 576, 448, "代签 0 人，待核对 1 人", fs=12, color=MUTED)
    label(ax, 220, 530, "异常与核对", fs=15, weight="bold", color=PRIMARY)
    rows = [("报名人 G", "未到场", "活动结束后进入待核对清单"),
            ("报名人 H", "迟到 25 分钟", "签到时间已记录，计入到场"),
            ("报名人 I", "临时替换", "需在备注写明替换人与原因")]
    for i, (a, b, c) in enumerate(rows):
        y = 552 + i * 52
        rbox(ax, 220, y, 1012, 44, "", fc=BG, ec="#E5E7EB")
        label(ax, 240, y + 22, a, fs=12)
        label(ax, 400, y + 22, b, fs=12, color=WARN)
        label(ax, 620, y + 22, c, fs=11, color=MUTED)
    label(ax, 220, 736, "签到数据是复盘与商机抽取的唯一人员依据；未签到者不得计入到场，也不进入商机抽取名单。", fs=11, color=MUTED)
    save(fig, "checkin")


def draw_review():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 复盘", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"], active_tab=3)
    label(ax, 220, 186, "复盘指标（活动结束后 3 个工作日内填写）", fs=18, weight="bold")
    kpis = [("到场率", "89.1%", "41 / 46", ACCENT), ("满意度", "4.6 / 5", "32 份问卷", PRIMARY), ("新增商机", "7 条", "待本人复核", WARN)]
    for i, (k, v, s, c) in enumerate(kpis):
        x = 220 + i * 344
        rbox(ax, x, 208, 320, 120, "", fc=BG, ec=LINE)
        label(ax, x + 18, 234, k, fs=12, color=MUTED)
        label(ax, x + 18, 270, v, fs=26, weight="bold", color=c)
        label(ax, x + 18, 304, s, fs=11, color=MUTED)
    label(ax, 220, 366, "分项评分（问卷 5 分制）", fs=14, weight="bold", color=PRIMARY)
    bars = [("内容匹配度", 4.7), ("嘉宾质量", 4.5), ("现场组织", 4.6), ("对接有效性", 4.4)]
    for i, (k, v) in enumerate(bars):
        y = 392 + i * 46
        label(ax, 220, y + 12, k, fs=11, color=MUTED)
        ax.add_patch(Rectangle((360, y), 500, 22, fc="#E2E8F0"))
        ax.add_patch(Rectangle((360, y), 500 * v / 5.0, 22, fc=ACCENT))
        label(ax, 876, y + 12, "%.1f" % v, fs=11, color=INK)
    rbox(ax, 940, 366, 292, 220, "", fc=SOFT, ec=LINE)
    label(ax, 962, 392, "复盘结论要求", fs=12, weight="bold", color=PRIMARY)
    label(ax, 962, 424, "· 三项指标必须填写\n· 写清偏差原因\n· 列出可复用做法\n· 是否建议再办同类活动", fs=11, color=INK)
    label(ax, 220, 600, "口径说明：到场率 = 实际签到人数 / 应到人数；满意度 = 问卷均分；新增商机数 = 提交商机池且通过本人复核的条数。", fs=11, color=MUTED)
    save(fig, "review")


def draw_opportunity():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 会后商机", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"], active_tab=4)
    label(ax, 220, 186, "会后商机抽取：从签到名单与现场记录中提出需求线索", fs=17, weight="bold")
    rbox(ax, 220, 206, 700, 60, "抽取来源：签到名单 41 人 · 现场记录 12 条 · 问卷开放题 8 条", fc=SOFT, ec=LINE, fs=12)
    rbox(ax, 936, 206, 296, 60, "提交商机池", fc=PRIMARY, ec=PRIMARY, fs=13, color="white", ha="center")
    label(ax, 220, 300, "待复核线索（本人复核后才可提交）", fs=14, weight="bold", color=PRIMARY)
    ax.add_patch(Rectangle((220, 320), 1012, 36, color="#E2E8F0"))
    head = [("企业", 232), ("需求摘要", 380), ("意向", 700), ("来源", 780), ("复核状态", 900), ("操作", 1010)]
    for name, cx in head:
        label(ax, cx, 338, name, fs=11, color="#334155", weight="bold")
    rows = [
        ("星弧精工", "寻找精密结构件二级供应商", "高", "现场记录", "待本人复核"),
        ("澄川材料", "希望对接检测认证机构", "中", "签到名单", "待本人复核"),
        ("南屿物流", "仓储系统升级，关注实施周期", "中", "问卷开放题", "已复核"),
        ("远帆电子", "询问会员企业联合采购方式", "低", "现场记录", "已复核"),
        ("青麓包装", "需要包装设计资源", "中", "签到名单", "已驳回"),
    ]
    for i, (a, b, c, d, e) in enumerate(rows):
        y = 356 + i * 56
        ax.add_patch(Rectangle((220, y), 1012, 56, fc=BG if i % 2 == 0 else SOFT, ec="#E5E7EB", lw=0.6))
        label(ax, 232, y + 28, a, fs=12)
        label(ax, 380, y + 28, b, fs=12)
        label(ax, 700, y + 28, c, fs=12, color=WARN if c == "高" else INK)
        label(ax, 780, y + 28, d, fs=11, color=MUTED)
        label(ax, 900, y + 28, e, fs=11, color=ACCENT if e == "已复核" else MUTED)
        label(ax, 1010, y + 28, "复核 / 编辑", fs=11, color=PRIMARY)
    label(ax, 220, 700, "红线：未通过本人复核的线索不得提交商机池；提交人即复核人，系统记录复核时间。", fs=11, color=WARN)
    save(fig, "opportunity")


def draw_agent_queue():
    fig, ax = new_fig()
    shell(ax, "活动 / 春季供应链对接会 / 基本信息 / AI 辅助", tabs=["基本信息", "报名管理", "签到", "复盘", "会后商机"])
    label(ax, 220, 186, "两个 Agent 的分工与复核队列", fs=18, weight="bold")
    rbox(ax, 220, 208, 480, 160, "", fc=BG, ec=LINE)
    label(ax, 240, 236, "活动运营 Agent", fs=15, weight="bold", color=PRIMARY)
    label(ax, 240, 268, "起草邀约话术、议程草案、报名名单建议、\n复盘初稿；不发起对外发送。", fs=11, color=INK)
    label(ax, 240, 336, "输出：草稿 · 进入复核队列", fs=11, color=WARN)
    rbox(ax, 720, 208, 512, 160, "", fc=BG, ec=LINE)
    label(ax, 740, 236, "内容制作 Agent", fs=15, weight="bold", color=PRIMARY)
    label(ax, 740, 268, "生成邀请函文案、物料清单、现场指引；\n不计算金额，不替代品牌审核。", fs=11, color=INK)
    label(ax, 740, 336, "输出：草稿 · 进入复核队列", fs=11, color=WARN)
    label(ax, 220, 400, "复核队列", fs=15, weight="bold", color=PRIMARY)
    q = [("邀约话术 v1", "活动运营 Agent", "待复核", "运营专员"),
         ("议程草案 v2", "活动运营 Agent", "已通过", "运营专员"),
         ("邀请函文案 v3", "内容制作 Agent", "待复核", "运营专员 + 品牌"),
         ("签到指引图", "内容制作 Agent", "已驳回", "需补充无障碍说明")]
    ax.add_patch(Rectangle((220, 420), 1012, 36, color="#E2E8F0"))
    head = [("产出", 232), ("来源 Agent", 460), ("状态", 700), ("复核人 / 意见", 810), ("操作", 1100)]
    for name, cx in head:
        label(ax, cx, 438, name, fs=11, color="#334155", weight="bold")
    for i, (a, b, c, d) in enumerate(q):
        y = 456 + i * 52
        ax.add_patch(Rectangle((220, y), 1012, 52, fc=BG if i % 2 == 0 else SOFT, ec="#E5E7EB", lw=0.6))
        label(ax, 232, y + 26, a, fs=12)
        label(ax, 460, y + 26, b, fs=11, color=MUTED)
        label(ax, 700, y + 26, c, fs=11, color=WARN if c == "待复核" else (ACCENT if c == "已通过" else MUTED))
        label(ax, 810, y + 26, d, fs=11, color=MUTED)
        label(ax, 1100, y + 26, "查看", fs=11, color=PRIMARY)
    label(ax, 220, 690, "复核通过后仍需人工点击发送；AI 不计算金额，预算与费用一律以审批单为准。", fs=11, color=WARN)
    save(fig, "agent_queue")


def main():
    draw_state_machine()
    draw_activity_list()
    draw_plan()
    draw_publish()
    draw_enrollment()
    draw_checkin()
    draw_review()
    draw_opportunity()
    draw_agent_queue()
    print("wireframes done ->", OUT.relative_to(BASE).as_posix(), "files:", len(list(OUT.glob("*.png"))))


if __name__ == "__main__":
    main()