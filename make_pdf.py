"""Generate TokenWise-Explained.pdf — visually rich explainer doc."""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.platypus.flowables import Flowable
from reportlab.pdfgen import canvas as pdfcanvas

# ── Palette ──────────────────────────────────────────────────────────────────
VIOLET      = colors.HexColor("#7c3aed")
VIOLET_DARK = colors.HexColor("#5b21b6")
VIOLET_DEEP = colors.HexColor("#1e1b4b")
VIOLET_LIGHT= colors.HexColor("#ede9fe")
VIOLET_MID  = colors.HexColor("#ddd6fe")
EMERALD     = colors.HexColor("#059669")
EMERALD_LIGHT=colors.HexColor("#d1fae5")
AMBER       = colors.HexColor("#d97706")
AMBER_LIGHT = colors.HexColor("#fef3c7")
BLUE        = colors.HexColor("#2563eb")
BLUE_LIGHT  = colors.HexColor("#dbeafe")
ROSE        = colors.HexColor("#e11d48")
ROSE_LIGHT  = colors.HexColor("#ffe4e6")
GRAY_DARK   = colors.HexColor("#1f2937")
GRAY        = colors.HexColor("#6b7280")
GRAY_LIGHT  = colors.HexColor("#f3f4f6")
GRAY_MID    = colors.HexColor("#e5e7eb")
WHITE       = colors.white
BLACK       = colors.black

W, H = A4
MARGIN = 1.8 * cm

# ── Style helpers ─────────────────────────────────────────────────────────────
def make_styles():
    base = getSampleStyleSheet()
    def S(name, **kw):
        return ParagraphStyle(name, **kw)

    return {
        "cover_title": S("cover_title",
            fontName="Helvetica-Bold", fontSize=52, textColor=WHITE,
            leading=58, alignment=TA_CENTER, spaceAfter=6),
        "cover_sub": S("cover_sub",
            fontName="Helvetica", fontSize=20, textColor=VIOLET_LIGHT,
            leading=26, alignment=TA_CENTER, spaceAfter=4),
        "cover_tag": S("cover_tag",
            fontName="Helvetica-Oblique", fontSize=14, textColor=VIOLET_MID,
            leading=20, alignment=TA_CENTER),
        "cover_flow": S("cover_flow",
            fontName="Helvetica", fontSize=11, textColor=VIOLET_LIGHT,
            leading=18, alignment=TA_CENTER),
        "page_head": S("page_head",
            fontName="Helvetica-Bold", fontSize=22, textColor=VIOLET_DARK,
            leading=28, spaceBefore=4, spaceAfter=10),
        "section": S("section",
            fontName="Helvetica-Bold", fontSize=14, textColor=VIOLET_DEEP,
            leading=20, spaceBefore=12, spaceAfter=4),
        "body": S("body",
            fontName="Helvetica", fontSize=10, textColor=GRAY_DARK,
            leading=16, spaceAfter=6, alignment=TA_JUSTIFY),
        "body_c": S("body_c",
            fontName="Helvetica", fontSize=10, textColor=GRAY_DARK,
            leading=16, spaceAfter=4, alignment=TA_CENTER),
        "label": S("label",
            fontName="Helvetica-Bold", fontSize=10, textColor=GRAY_DARK,
            leading=14, spaceAfter=2),
        "small": S("small",
            fontName="Helvetica", fontSize=8.5, textColor=GRAY,
            leading=13, spaceAfter=2),
        "small_b": S("small_b",
            fontName="Helvetica-Bold", fontSize=8.5, textColor=GRAY_DARK,
            leading=13),
        "code": S("code",
            fontName="Courier", fontSize=9, textColor=VIOLET_DEEP,
            leading=14, spaceAfter=2,
            backColor=VIOLET_LIGHT, borderPadding=(4,6,4,6)),
        "win": S("win",
            fontName="Helvetica-Bold", fontSize=11, textColor=EMERALD,
            leading=16, alignment=TA_CENTER),
        "th": S("th",
            fontName="Helvetica-Bold", fontSize=9, textColor=WHITE,
            leading=13, alignment=TA_CENTER),
        "td": S("td",
            fontName="Helvetica", fontSize=9, textColor=GRAY_DARK,
            leading=13, alignment=TA_CENTER),
        "td_l": S("td_l",
            fontName="Helvetica", fontSize=9, textColor=GRAY_DARK,
            leading=13, alignment=TA_LEFT),
        "faq_q": S("faq_q",
            fontName="Helvetica-Bold", fontSize=9.5, textColor=VIOLET_DARK,
            leading=14, spaceAfter=1),
        "faq_a": S("faq_a",
            fontName="Helvetica", fontSize=9.5, textColor=GRAY_DARK,
            leading=14, spaceAfter=6),
        "footer": S("footer",
            fontName="Helvetica", fontSize=8, textColor=GRAY,
            leading=12, alignment=TA_CENTER),
    }

ST = make_styles()

# ── Reusable building blocks ──────────────────────────────────────────────────

def HR(color=VIOLET_MID, thickness=1, spB=4, spA=8):
    return HRFlowable(width="100%", thickness=thickness, color=color,
                      spaceAfter=spA, spaceBefore=spB)

def SP(h=6): return Spacer(1, h)

def P(text, style="body"): return Paragraph(text, ST[style])

def table(data, col_widths, style_cmds, row_heights=None):
    t = Table(data, colWidths=col_widths, rowHeights=row_heights)
    t.setStyle(TableStyle(style_cmds))
    return t

BASE_TABLE = [
    ("BACKGROUND", (0,0), (-1,0), VIOLET_DARK),
    ("TEXTCOLOR",  (0,0), (-1,0), WHITE),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,0), 9),
    ("ALIGN",      (0,0), (-1,-1), "CENTER"),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ("FONTNAME",   (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE",   (0,1), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, VIOLET_LIGHT]),
    ("GRID",       (0,0), (-1,-1), 0.5, GRAY_MID),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING",(0,0),(-1,-1),5),
    ("LEFTPADDING",(0,0), (-1,-1), 6),
    ("RIGHTPADDING",(0,0),(-1,-1), 6),
]

# Colored info box
def info_box(content_rows, bg=VIOLET_LIGHT, border=VIOLET):
    """content_rows = list of Paragraphs/strings"""
    inner = [[c] for c in content_rows]
    t = Table(inner, colWidths=[W - 2*MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("BOX",        (0,0), (-1,-1), 1.5, border),
        ("LEFTPADDING",(0,0), (-1,-1), 12),
        ("RIGHTPADDING",(0,0),(-1,-1), 12),
        ("TOPPADDING", (0,0), (-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1),8),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ]))
    return t

# ── Page number canvas ────────────────────────────────────────────────────────
class PageNumCanvas(pdfcanvas.Canvas):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        page = self._pageNumber
        if page == 1:
            return
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(GRAY)
        self.drawRightString(W - MARGIN, 0.8*cm,
                             f"TokenWise — How It Works   |   {page} / {page_count}")
        self.drawString(MARGIN, 0.8*cm, "github.com/Gaurika-G/TokenWise")
        self.restoreState()

# ── Cover page ────────────────────────────────────────────────────────────────
class CoverBackground(Flowable):
    def draw(self):
        c = self.canv
        c.saveState()
        # Full dark background
        c.setFillColor(VIOLET_DEEP)
        c.rect(-MARGIN, -H + MARGIN, W, H, fill=1, stroke=0)
        # Bottom wave strip
        c.setFillColor(VIOLET)
        c.rect(-MARGIN, -H + MARGIN, W, 3*cm, fill=1, stroke=0)
        # Decorative circles
        c.setFillColor(colors.HexColor("#312e81"))
        c.circle(W - 2*cm, H - 2*cm - MARGIN, 5*cm, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#3730a3"))
        c.circle(-1*cm, H//2 - MARGIN, 3*cm, fill=1, stroke=0)
        c.restoreState()

    def wrap(self, *args): return (0, 0)

def cover_page():
    story = [CoverBackground(), SP(3.5*cm)]
    story.append(P("TokenWise", "cover_title"))
    story.append(SP(4))
    story.append(P("AI Model Router + Token Advisor", "cover_sub"))
    story.append(SP(8))
    story.append(HR(VIOLET_MID, 0.5, 0, 16))
    story.append(P('"Know which model to use before you send"', "cover_tag"))
    story.append(HR(VIOLET_MID, 0.5, 16, 0))
    story.append(SP(2.5*cm))

    # ASCII flow
    flow_lines = [
        "  [ Your Prompt ]",
        "         |",
        "         v",
        "   [ TokenWise ]",
        "    Classify  -->  Count Tokens  -->  Score Models  -->  Estimate Cost",
        "         |",
        "         v",
        "  [ Best Model + Cost Estimate ]",
    ]
    for line in flow_lines:
        story.append(P(line, "cover_flow"))
    story.append(SP(2.5*cm))

    # Bottom badges
    badge_data = [["v1.0  MVP", "Rule-Based + Math", "9 AI Models", "Free / Pro / Enterprise"]]
    badge_t = Table(badge_data, colWidths=[(W - 2*MARGIN)/4]*4)
    badge_t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,-1), VIOLET),
        ("TEXTCOLOR",     (0,0),(-1,-1), WHITE),
        ("FONTNAME",      (0,0),(-1,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
        ("ALIGN",         (0,0),(-1,-1), "CENTER"),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0),(-1,-1), 8),
        ("BOTTOMPADDING", (0,0),(-1,-1), 8),
        ("BOX",           (0,0),(-1,-1), 1, VIOLET_LIGHT),
        ("INNERGRID",     (0,0),(-1,-1), 0.5, VIOLET_LIGHT),
        ("ROUNDEDCORNERS",(0,0),(-1,-1), [4]),
    ]))
    story.append(badge_t)
    story.append(PageBreak())
    return story

# ── Page 2: LLM or not? ───────────────────────────────────────────────────────
def page_llm():
    story = []
    story.append(P("Does it use AI / ML?", "page_head"))
    story.append(HR())

    # Big answer box
    story.append(info_box([
        P("NO — TokenWise does NOT use any LLM, GPT, Claude, or AI model internally.", "section"),
        SP(4),
        P("It uses <b>rule-based pattern matching + pure math formulas</b> to make every decision. "
          "Zero API calls to any AI service. It works completely offline once running.", "body"),
    ], bg=VIOLET_LIGHT, border=VIOLET))
    story.append(SP(14))

    # Two column IS vs IS NOT
    col_w = (W - 2*MARGIN) / 2 - 0.1*cm
    is_rows = [
        ["  What TokenWise IS"],
        ["  Smart keyword scanner (regex)"],
        ["  A math-based scoring engine"],
        ["  A pricing calculator"],
        ["  A rule-based filter by plan tier"],
        ["  Like a GPS — uses fixed rules"],
        ["  Like Spotify genre matching"],
        ["  100% deterministic output"],
    ]
    not_rows = [
        ["  What TokenWise is NOT"],
        ["  An LLM or neural network"],
        ["  An AI that 'thinks'"],
        ["  Connected to Claude/GPT/Gemini"],
        ["  Using any training data"],
        ["  A black-box AI system"],
        ["  Probabilistic / random"],
        ["  Making API calls to AI services"],
    ]
    t_is = Table(is_rows, colWidths=[col_w])
    t_is.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(0,0), EMERALD),
        ("TEXTCOLOR",     (0,0),(0,0), WHITE),
        ("FONTNAME",      (0,0),(0,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0),(0,0), 10),
        ("BACKGROUND",    (0,1),(0,-1), EMERALD_LIGHT),
        ("TEXTCOLOR",     (0,1),(0,-1), GRAY_DARK),
        ("FONTNAME",      (0,1),(0,-1), "Helvetica"),
        ("FONTSIZE",      (0,1),(0,-1), 9.5),
        ("BOX",           (0,0),(0,-1), 1, EMERALD),
        ("INNERGRID",     (0,0),(0,-1), 0.3, colors.HexColor("#a7f3d0")),
        ("TOPPADDING",    (0,0),(0,-1), 6),
        ("BOTTOMPADDING", (0,0),(0,-1), 6),
        ("LEFTPADDING",   (0,0),(0,-1), 8),
    ]))
    t_not = Table(not_rows, colWidths=[col_w])
    t_not.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(0,0), ROSE),
        ("TEXTCOLOR",     (0,0),(0,0), WHITE),
        ("FONTNAME",      (0,0),(0,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0),(0,0), 10),
        ("BACKGROUND",    (0,1),(0,-1), ROSE_LIGHT),
        ("TEXTCOLOR",     (0,1),(0,-1), GRAY_DARK),
        ("FONTNAME",      (0,1),(0,-1), "Helvetica"),
        ("FONTSIZE",      (0,1),(0,-1), 9.5),
        ("BOX",           (0,0),(0,-1), 1, ROSE),
        ("INNERGRID",     (0,0),(0,-1), 0.3, colors.HexColor("#fecdd3")),
        ("TOPPADDING",    (0,0),(0,-1), 6),
        ("BOTTOMPADDING", (0,0),(0,-1), 6),
        ("LEFTPADDING",   (0,0),(0,-1), 8),
    ]))
    gap = 0.4*cm
    combined = Table([[t_is, t_not]], colWidths=[col_w + gap/2, col_w + gap/2])
    combined.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),0),
        ("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),0),
        ("BOTTOMPADDING",(0,0),(-1,-1),0),
    ]))
    story.append(combined)
    story.append(SP(16))

    # Analogy
    story.append(info_box([
        P("Analogy: How Spotify recommends songs", "label"),
        SP(4),
        P("Spotify doesn't ask another AI 'what song should I play?' — it uses fixed rules: "
          "tempo, genre, listening history. TokenWise works the same way. "
          "It scans keywords in your prompt (like tempo in a song), applies scoring math, "
          "and returns the answer instantly — no AI involved.", "body"),
    ], bg=AMBER_LIGHT, border=AMBER))
    story.append(PageBreak())
    return story

# ── Page 3: Task Classification ───────────────────────────────────────────────
def page_classify():
    story = []
    story.append(P("Step 1 — Task Classification", "page_head"))
    story.append(P("How does it know what kind of prompt you wrote?", "body"))
    story.append(HR())

    tasks = [
        ("Coding",       "#2563eb", "#dbeafe", "code, function, python, debug, implement, def, class, import, ```"),
        ("Reasoning",    "#7c3aed", "#ede9fe", "why, explain, analyze, compare, how does, step by step"),
        ("Writing",      "#db2777", "#fce7f3", "write, essay, draft, article, email, blog, paragraph"),
        ("Summarize",    "#0891b2", "#cffafe", "summarize, tldr, key points, overview, brief, recap"),
        ("Creative",     "#dc2626", "#fee2e2", "story, poem, imagine, fictional, character, narrative"),
        ("Analysis",     "#d97706", "#fef3c7", "analyze, evaluate, pros and cons, tradeoffs, assess"),
        ("Translation",  "#059669", "#d1fae5", "translate, in French, in Spanish, convert to"),
        ("Simple Q&A",   "#6b7280", "#f3f4f6", "Short prompts with no strong keyword matches"),
    ]
    emojis = ["", "", "", "", "", "", "", ""]
    # 2-col grid of task chips
    chips = []
    for i in range(0, len(tasks), 2):
        row = []
        for j in range(2):
            if i+j < len(tasks):
                name, col, bg, kws = tasks[i+j]
                c_bg = colors.HexColor(bg)
                c_border = colors.HexColor(col)
                chip = Table([[P(f"<b>{name}</b>", "label")],
                               [P(f"<i>{kws}</i>", "small")]],
                             colWidths=[(W - 2*MARGIN)/2 - 0.3*cm])
                chip.setStyle(TableStyle([
                    ("BACKGROUND",    (0,0),(0,-1), c_bg),
                    ("BOX",           (0,0),(0,-1), 1.5, c_border),
                    ("LEFTPADDING",   (0,0),(0,-1), 8),
                    ("RIGHTPADDING",  (0,0),(0,-1), 8),
                    ("TOPPADDING",    (0,0),(0,-1), 6),
                    ("BOTTOMPADDING", (0,0),(0,-1), 6),
                ]))
                row.append(chip)
            else:
                row.append(SP(0))
        chips.append(row + [SP(0)])
    grid = Table(chips, colWidths=[(W-2*MARGIN)/2 - 0.15*cm,
                                    (W-2*MARGIN)/2 - 0.15*cm])
    grid.setStyle(TableStyle([
        ("VALIGN", (0,0),(-1,-1), "TOP"),
        ("TOPPADDING",    (0,0),(-1,-1), 4),
        ("BOTTOMPADDING", (0,0),(-1,-1), 4),
    ]))
    story.append(grid)
    story.append(SP(14))

    # Worked example
    story.append(P("Worked Example", "section"))
    story.append(P('Prompt: "Write a Python function to sort a list"', "body"))
    ex_data = [
        [P("Task Type","th"), P("Keyword Matches","th"), P("Score","th"), P("Result","th")],
        [P("Coding","td"),  P('"python", "function", "list"',"td"),  P("3","td"), P("WINNER","td")],
        [P("Writing","td"), P('"write"',"td"),                        P("1","td"), P("","td")],
        [P("Others","td"),  P("none","td"),                           P("0","td"), P("","td")],
    ]
    ex_t = Table(ex_data, colWidths=[(W-2*MARGIN)*f for f in [0.2,0.42,0.15,0.23]])
    ex_t.setStyle(TableStyle(BASE_TABLE + [
        ("BACKGROUND", (0,1),(3,1), EMERALD_LIGHT),
        ("TEXTCOLOR",  (3,1),(3,1), EMERALD),
        ("FONTNAME",   (3,1),(3,1), "Helvetica-Bold"),
    ]))
    story.append(ex_t)
    story.append(SP(10))

    # Complexity formula
    story.append(info_box([
        P("Complexity Score Formula  (0.0 = simple  →  1.0 = very complex)", "label"),
        SP(4),
        P("complexity = 0", "code"),
        P("+ 0.3  if prompt has more than 200 words", "code"),
        P("+ 0.2  if prompt has more than 100 words", "code"),
        P("+ 0.1  if prompt has more than 50 words", "code"),
        P("+ 0.1  per connector word (and / also / furthermore)  — max +0.3", "code"),
        P("+ 0.05 per technical term (algorithm / async / distributed)  — max +0.2", "code"),
        SP(6),
        P("<b>0.0 – 0.3</b>  Simple   |   <b>0.3 – 0.6</b>  Moderate   |   "
          "<b>0.6 – 0.85</b>  Complex   |   <b>0.85 – 1.0</b>  Very Complex", "body_c"),
    ], bg=VIOLET_LIGHT, border=VIOLET))
    story.append(PageBreak())
    return story

# ── Page 4: Token Counting ────────────────────────────────────────────────────
def page_tokens():
    story = []
    story.append(P("Step 2 — Token Counting", "page_head"))
    story.append(P("How does it measure the size of your prompt and expected response?", "body"))
    story.append(HR())

    story.append(info_box([
        P("What is a token?", "label"),
        SP(4),
        P("A <b>token</b> is roughly <b>4 characters</b> or <b>3/4 of a word</b>. "
          "AI models charge per token — not per word or character. "
          "TokenWise uses <b>tiktoken</b> (OpenAI's official tokenizer) to count "
          "your input tokens exactly. If tiktoken isn't available, it falls back "
          "to: <b>token estimate = text length ÷ 4</b>.", "body"),
    ], bg=BLUE_LIGHT, border=BLUE))
    story.append(SP(12))

    # Token examples
    tok_data = [
        [P("Text Example","th"), P("Approx Tokens","th")],
        [P('"Hello"',"td"),                                          P("1","td")],
        [P('"Hello world"',"td"),                                    P("2","td")],
        [P('"Write a Python function"',"td"),                        P("5","td")],
        [P('"Implement binary search with error handling"',"td"),    P("8","td")],
        [P("A typical paragraph (150 words)"  ,"td"),               P("~200","td")],
        [P("A 2-page essay (500 words)"       ,"td"),               P("~650","td")],
    ]
    t = Table(tok_data, colWidths=[(W-2*MARGIN)*0.72, (W-2*MARGIN)*0.28])
    t.setStyle(TableStyle(BASE_TABLE))
    story.append(t)
    story.append(SP(14))

    story.append(P("Output Token Estimation", "section"))
    story.append(P("Input tokens are counted exactly. Output tokens (the AI's response) are estimated "
                   "because no one knows how long the answer will be — it depends on the AI. "
                   "TokenWise uses task-specific multipliers:", "body"))

    mult_data = [
        [P("Task","th"),        P("Low Mult","th"), P("High Mult","th"), P("Why","th")],
        [P("Summarize","td"),   P("0.1x","td"),     P("0.4x","td"),      P("Short summary output","td")],
        [P("Simple Q&A","td"),  P("0.2x","td"),     P("0.8x","td"),      P("Brief direct answer","td")],
        [P("Translation","td"), P("0.8x","td"),     P("1.2x","td"),      P("Similar length","td")],
        [P("Reasoning","td"),   P("0.8x","td"),     P("2.5x","td"),      P("Explanations vary","td")],
        [P("Coding","td"),      P("0.5x","td"),     P("3.0x","td"),      P("Code length varies widely","td")],
        [P("Writing","td"),     P("1.5x","td"),     P("4.0x","td"),      P("Long-form content","td")],
        [P("Creative","td"),    P("1.5x","td"),     P("5.0x","td"),      P("Stories can be very long","td")],
    ]
    m = Table(mult_data, colWidths=[(W-2*MARGIN)*f for f in [0.25, 0.17, 0.17, 0.41]])
    m.setStyle(TableStyle(BASE_TABLE))
    story.append(m)
    story.append(SP(12))

    # Formula box
    story.append(info_box([
        P("Output Token Formula", "label"),
        SP(6),
        P("output_tokens = input_tokens  x  multiplier  x  (1 + complexity x 0.8)", "code"),
        SP(8),
        P("Worked Example:  'Write a Python sort function'  =  6 input tokens", "small_b"),
        P("Task = coding   =>   multiplier range 0.5x to 3.0x", "small"),
        P("Complexity = 0.1   =>   factor = 1 + (0.1 x 0.8) = 1.08", "small"),
        P("Output low  = 6 x 0.5 x 1.08 = 3.2  (floored to minimum of 20)", "small"),
        P("Output high = 6 x 3.0 x 1.08 = 19.4  (floored to minimum of 40)", "small"),
        P("Total range = 26 – 46 tokens", "small_b"),
    ], bg=VIOLET_LIGHT, border=VIOLET))
    story.append(PageBreak())
    return story

# ── Page 5: Model Scoring ─────────────────────────────────────────────────────
def page_scoring():
    story = []
    story.append(P("Step 3 — Model Scoring", "page_head"))
    story.append(P("Every available model gets a score. The highest score wins.", "body"))
    story.append(HR())

    story.append(info_box([
        P("SCORE  =  Quality Match  +  Task Strength  +  Speed Bonus  +  Context Bonus", "label"),
    ], bg=VIOLET_LIGHT, border=VIOLET))
    story.append(SP(12))

    cw3 = (W-2*MARGIN)/3

    # Row 1: Quality + Strength
    q_data = [
        [P("Quality Match","th"), P("Points","th")],
        [P("Model tier matches task need","td"),  P("+3","td")],
        [P("Tier off by 1","td"),                 P("-3","td")],
        [P("Tier off by 2","td"),                 P("-6","td")],
    ]
    s_data = [
        [P("Task Strength","th"), P("Points","th")],
        [P("Task in model's strength list","td"),    P("+3","td")],
        [P("Secondary task in strengths","td"),      P("+1","td")],
        [P("No match","td"),                         P("0","td")],
    ]
    inner_w = (W - 2*MARGIN) / 2 - 0.1*cm
    t_q = Table(q_data, colWidths=[inner_w*0.78, inner_w*0.22])
    t_s = Table(s_data, colWidths=[inner_w*0.78, inner_w*0.22])
    for t in [t_q, t_s]:
        t.setStyle(TableStyle(BASE_TABLE))

    half = (W - 2*MARGIN) / 2
    row1 = Table([[t_q, t_s]], colWidths=[half, half])
    row1.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)]))
    story.append(row1)
    story.append(SP(10))

    # Row 2: Speed + Context
    sp_data = [
        [P("Speed Bonus (quick tasks only)","th"), P("Points","th")],
        [P("very_fast","td"), P("+3","td")],
        [P("fast","td"),      P("+2","td")],
        [P("medium","td"),    P("+1","td")],
        [P("slow","td"),      P("+0","td")],
    ]
    cx_data = [
        [P("Context Bonus (long prompts only)","th"), P("Points","th")],
        [P("Context >= 1,000,000 tokens","td"),  P("+2","td")],
        [P("Context >= 200,000 tokens","td"),    P("+1","td")],
        [P("Context < 200,000 tokens","td"),     P("+0","td")],
    ]
    t_sp = Table(sp_data, colWidths=[inner_w*0.78, inner_w*0.22])
    t_cx = Table(cx_data, colWidths=[inner_w*0.78, inner_w*0.22])
    for t in [t_sp, t_cx]:
        t.setStyle(TableStyle(BASE_TABLE))

    row2 = Table([[t_sp, t_cx]], colWidths=[half, half])
    row2.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)]))
    story.append(row2)
    story.append(SP(14))

    # Full example
    story.append(P('Full Scoring Example  —  Prompt: "Explain React useEffect"  (Pro Plan)', "section"))
    ex_data = [
        [P("Model","th"),         P("Quality","th"), P("Strength","th"), P("Speed","th"), P("Total","th")],
        [P("Claude Sonnet 4","td"),   P("+3","td"), P("+3 (coding)","td"), P("0","td"),  P("+6  WINNER","td")],
        [P("GPT-4o","td"),            P("+3","td"), P("+3 (coding)","td"), P("0","td"),  P("+6  (tie*)","td")],
        [P("Claude Haiku 3.5","td"),  P("-3","td"), P("0","td"),            P("+2","td"), P("-1","td")],
        [P("Gemini Flash 2.0","td"),  P("-3","td"), P("0","td"),            P("+3","td"), P("0","td")],
        [P("Claude Opus 4","td"),     P("BLOCKED by Pro plan","td"), P("—","td"), P("—","td"), P("N/A","td")],
    ]
    ex_t = Table(ex_data, colWidths=[(W-2*MARGIN)*f for f in [0.28,0.15,0.22,0.12,0.23]])
    ex_t.setStyle(TableStyle(BASE_TABLE + [
        ("BACKGROUND", (0,1),(4,1), EMERALD_LIGHT),
        ("TEXTCOLOR",  (4,1),(4,1), EMERALD),
        ("FONTNAME",   (4,1),(4,1), "Helvetica-Bold"),
        ("BACKGROUND", (0,5),(4,5), GRAY_LIGHT),
        ("TEXTCOLOR",  (1,5),(4,5), GRAY),
    ]))
    story.append(ex_t)
    story.append(SP(8))
    story.append(P("* When two models tie, the cheaper one wins.", "small"))
    story.append(SP(10))

    # Three outputs
    out_data = [
        [P("Primary  —  Highest Score","th"),
         P("Cheaper Alt  —  Lowest Cost","th"),
         P("Best Quality  —  Highest Tier","th")],
        [P("Best balance of quality\nand cost for your task","td"),
         P("Cheapest model available\n(not same as primary)","td"),
         P("Highest tier model allowed\nin your plan","td")],
    ]
    out_t = Table(out_data, colWidths=[(W-2*MARGIN)/3]*3)
    out_t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(0,0), VIOLET),
        ("BACKGROUND",    (1,0),(1,0), EMERALD),
        ("BACKGROUND",    (2,0),(2,0), AMBER),
        ("TEXTCOLOR",     (0,0),(-1,0), WHITE),
        ("FONTNAME",      (0,0),(-1,-1), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
        ("BACKGROUND",    (0,1),(0,1), VIOLET_LIGHT),
        ("BACKGROUND",    (1,1),(1,1), EMERALD_LIGHT),
        ("BACKGROUND",    (2,1),(2,1), AMBER_LIGHT),
        ("TEXTCOLOR",     (0,1),(-1,-1), GRAY_DARK),
        ("FONTNAME",      (0,1),(-1,-1), "Helvetica"),
        ("ALIGN",         (0,0),(-1,-1), "CENTER"),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0),(-1,-1), 8),
        ("BOTTOMPADDING", (0,0),(-1,-1), 8),
        ("BOX",           (0,0),(-1,-1), 1, GRAY_MID),
        ("INNERGRID",     (0,0),(-1,-1), 0.5, GRAY_MID),
    ]))
    story.append(out_t)
    story.append(PageBreak())
    return story

# ── Page 6: Cost Calculation ──────────────────────────────────────────────────
def page_cost():
    story = []
    story.append(P("Step 4 — Cost Calculation", "page_head"))
    story.append(P("How does it calculate the price of using each model?", "body"))
    story.append(HR())

    story.append(info_box([
        P("The Cost Formula", "label"),
        SP(6),
        P("Cost  =  (Input Tokens  x  Input Price per 1M  /  1,000,000)", "code"),
        P("     +  (Output Tokens  x  Output Price per 1M  /  1,000,000)", "code"),
        SP(8),
        P("Result is shown as 3 values: <b>Low</b> (fewest tokens)  |  "
          "<b>Mid</b> (average)  |  <b>High</b> (most tokens)", "body_c"),
    ], bg=VIOLET_LIGHT, border=VIOLET))
    story.append(SP(14))

    story.append(P("Model Pricing Table  (prices per 1 million tokens)", "section"))
    price_data = [
        [P("Model","th"), P("Provider","th"), P("Input $/1M","th"),
         P("Output $/1M","th"), P("Tier","th"), P("Speed","th")],
        [P("Claude Haiku 3.5","td"),  P("Anthropic","td"), P("$0.80","td"),  P("$4.00","td"),  P("1","td"), P("Fast","td")],
        [P("Claude Sonnet 4","td"),   P("Anthropic","td"), P("$3.00","td"),  P("$15.00","td"), P("2","td"), P("Medium","td")],
        [P("Claude Opus 4","td"),     P("Anthropic","td"), P("$15.00","td"), P("$75.00","td"), P("3","td"), P("Slow","td")],
        [P("GPT-4o mini","td"),       P("OpenAI","td"),    P("$0.15","td"),  P("$0.60","td"),  P("1","td"), P("Fast","td")],
        [P("GPT-4o","td"),            P("OpenAI","td"),    P("$2.50","td"),  P("$10.00","td"), P("2","td"), P("Medium","td")],
        [P("GPT-4.5","td"),           P("OpenAI","td"),    P("$75.00","td"), P("$150.00","td"),P("3","td"), P("Slow","td")],
        [P("Gemini Flash 2.0","td"),  P("Google","td"),    P("$0.10","td"),  P("$0.40","td"),  P("1","td"), P("Very Fast","td")],
        [P("Gemini Pro 2.0","td"),    P("Google","td"),    P("$1.25","td"),  P("$5.00","td"),  P("2","td"), P("Medium","td")],
        [P("Gemini Ultra 2.0","td"),  P("Google","td"),    P("$10.00","td"), P("$30.00","td"), P("3","td"), P("Slow","td")],
    ]
    pt = Table(price_data, colWidths=[(W-2*MARGIN)*f for f in [0.27,0.17,0.14,0.14,0.1,0.18]])
    # Provider color bands
    pt.setStyle(TableStyle(BASE_TABLE + [
        ("BACKGROUND", (0,1),(5,3), colors.HexColor("#fff7ed")),  # Anthropic = orange tint
        ("BACKGROUND", (0,4),(5,6), colors.HexColor("#f0fdf4")),  # OpenAI = green tint
        ("BACKGROUND", (0,7),(5,9), colors.HexColor("#eff6ff")),  # Google = blue tint
    ]))
    story.append(pt)
    story.append(SP(12))

    # Worked cost example
    story.append(info_box([
        P("Worked Cost Example — Claude Sonnet 4", "label"),
        SP(4),
        P("Input price: $3.00 per 1M tokens      Output price: $15.00 per 1M tokens", "small_b"),
        SP(6),
        P("Input:   50 tokens  x  $3.00  /  1,000,000  =  $0.00015", "code"),
        P("Output: 150 tokens  x  $15.00  /  1,000,000  =  $0.00225", "code"),
        P("Total per request:  $0.0024", "code"),
        SP(6),
        P("At 1,000 requests per day  =  $2.40/day  =  ~$72/month", "small_b"),
        P("Most single prompts cost less than $0.01. Long documents may reach $0.05–0.20.", "small"),
    ], bg=AMBER_LIGHT, border=AMBER))
    story.append(PageBreak())
    return story

# ── Page 7: Plan Tiers ────────────────────────────────────────────────────────
def page_plans():
    story = []
    story.append(P("Plan Tiers — What Changes?", "page_head"))
    story.append(P("The plan you select acts as a filter on which models can be recommended.", "body"))
    story.append(HR())

    cw = (W - 2*MARGIN - 0.6*cm) / 3
    plans = [
        ("FREE", GRAY, GRAY_LIGHT, "$0 / month",
         "1M tokens/month", "Tier 1 models only",
         "Claude Haiku 3.5\nGPT-4o mini\nGemini Flash 2.0",
         "Best for casual use\nand quick experiments"),
        ("PRO", VIOLET, VIOLET_LIGHT, "~$20 / month",
         "10M tokens/month", "Tier 1 + Tier 2 models",
         "Adds: Claude Sonnet 4\nGPT-4o\nGemini Pro 2.0",
         "Best for developers\nand power users"),
        ("ENTERPRISE", AMBER, AMBER_LIGHT, "~$500 / month",
         "100M tokens/month", "All models unlocked",
         "Adds: Claude Opus 4\nGPT-4.5\nGemini Ultra 2.0",
         "Best for teams\nand production apps"),
    ]
    plan_tables = []
    for name, hdr_col, bg_col, price, tokens, models_txt, model_list, note in plans:
        rows = [
            [P(name, "th")],
            [P(price, "label")],
            [P(tokens, "body_c")],
            [P(models_txt, "small_b")],
            [P(model_list, "small")],
            [SP(4)],
            [P(note, "small")],
        ]
        t = Table(rows, colWidths=[cw])
        t.setStyle(TableStyle([
            ("BACKGROUND",    (0,0),(0,0), hdr_col),
            ("TEXTCOLOR",     (0,0),(0,0), WHITE),
            ("FONTSIZE",      (0,0),(0,0), 13),
            ("BACKGROUND",    (0,1),(0,-1), bg_col),
            ("BOX",           (0,0),(0,-1), 2, hdr_col),
            ("ALIGN",         (0,0),(0,-1), "CENTER"),
            ("VALIGN",        (0,0),(0,-1), "MIDDLE"),
            ("TOPPADDING",    (0,0),(0,-1), 7),
            ("BOTTOMPADDING", (0,0),(0,-1), 7),
        ]))
        plan_tables.append(t)
    combined = Table([plan_tables], colWidths=[cw, cw, cw])
    combined.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),3),
        ("RIGHTPADDING",(0,0),(-1,-1),3),
    ]))
    story.append(combined)
    story.append(SP(16))

    story.append(info_box([
        P("What the plan DOES change:", "label"),
        P("The plan filters which models are scored. If you are on Free and the best model "
          "would be Claude Sonnet 4 (Tier 2), the router falls back to the best Tier 1 model "
          "instead. Classification, token counting, and cost math all stay exactly the same "
          "regardless of plan.", "body"),
        SP(4),
        P("What the plan does NOT change:", "label"),
        P("Task classification  |  Token counting  |  Complexity scoring  |  Cost formula", "body"),
    ], bg=BLUE_LIGHT, border=BLUE))
    story.append(PageBreak())
    return story

# ── Page 8: How to Test ───────────────────────────────────────────────────────
def page_tests():
    story = []
    story.append(P("How to Test — 5 Experiments", "page_head"))
    story.append(P("Try these prompts to verify the system is working correctly.", "body"))
    story.append(HR())

    tests = [
        ("1", VIOLET, VIOLET_LIGHT,
         "Coding Detection",
         '"Write a Python function to reverse a linked list"',
         "task = coding\nPrimary = Claude Sonnet 4 (Pro) or Claude Haiku (Free)\nStrength match bonus applied"),
        ("2", BLUE, BLUE_LIGHT,
         "Summarization Detection",
         '"Summarize this: The Industrial Revolution began in Britain..."',
         "task = summarization\nFaster / cheaper model recommended\nOutput multiplier = 0.1x to 0.4x"),
        ("3", EMERALD, EMERALD_LIGHT,
         "Plan Filter Test",
         "Type any complex prompt — switch between Free / Pro / Enterprise",
         "Free: only Haiku / GPT-4o mini / Gemini Flash appear\nEnterprise: Opus / GPT-4.5 / Ultra become available"),
        ("4", AMBER, AMBER_LIGHT,
         "Long Context Test",
         "Paste 200+ words of text into the prompt box",
         "Complexity score rises above 0.3\nGemini Flash gets context window bonus (+2)\nToken count rises accordingly"),
        ("5", colors.HexColor("#7c3aed"), VIOLET_LIGHT,
         "Cost Scaling Test",
         'First type: "hi"   Then type a 500-word paragraph',
         '"hi" => cost < $0.001\n500 words => cost rises 50-100x proportionally\nVerify token count matches word count / 0.75'),
    ]

    for num, col, bg, title, prompt, expected in tests:
        row = Table([
            [P(f"Test {num}", "th"), P(title, "th")],
            [P("Type this:", "small_b"), P(prompt, "code")],
            [P("Expect:", "small_b"),   P(expected, "small")],
        ], colWidths=[1.8*cm, W - 2*MARGIN - 1.8*cm])
        row.setStyle(TableStyle([
            ("BACKGROUND",    (0,0),(0,0), col),
            ("BACKGROUND",    (1,0),(1,0), col),
            ("TEXTCOLOR",     (0,0),(1,0), WHITE),
            ("BACKGROUND",    (0,1),(1,-1), bg),
            ("BOX",           (0,0),(1,-1), 1.5, col),
            ("INNERGRID",     (0,0),(1,-1), 0.3, colors.HexColor("#e5e7eb")),
            ("VALIGN",        (0,0),(-1,-1), "TOP"),
            ("TOPPADDING",    (0,0),(-1,-1), 7),
            ("BOTTOMPADDING", (0,0),(-1,-1), 7),
            ("LEFTPADDING",   (0,0),(-1,-1), 8),
            ("RIGHTPADDING",  (0,0),(-1,-1), 8),
        ]))
        story.append(row)
        story.append(SP(8))

    story.append(PageBreak())
    return story

# ── Page 9: Full Flow Diagram ─────────────────────────────────────────────────
def page_flow():
    story = []
    story.append(P("Full System Flow Diagram", "page_head"))
    story.append(P("Every request follows this exact path — from your keystroke to the recommendation.", "body"))
    story.append(HR())
    story.append(SP(6))

    box_w = W - 2*MARGIN
    arrow = P("v", "body_c")

    def flow_box(title, lines, bg, border):
        rows = [[P(f"  {title}", "label")]] + [[P(f"    {l}", "small")] for l in lines]
        t = Table(rows, colWidths=[box_w])
        t.setStyle(TableStyle([
            ("BACKGROUND",    (0,0),(0,0), border),
            ("TEXTCOLOR",     (0,0),(0,0), WHITE),
            ("BACKGROUND",    (0,1),(0,-1), bg),
            ("BOX",           (0,0),(0,-1), 1.5, border),
            ("LEFTPADDING",   (0,0),(0,-1), 10),
            ("TOPPADDING",    (0,0),(0,-1), 7),
            ("BOTTOMPADDING", (0,0),(0,-1), 7),
        ]))
        return t

    # User input
    story.append(flow_box("USER TYPES PROMPT",
        ["React component in TypeScript... (you stop typing)"],
        GRAY_LIGHT, GRAY_DARK))
    story.append(SP(4))
    story.append(P("[ 400ms debounce — waits for you to stop typing ]", "body_c"))
    story.append(SP(4))
    story.append(flow_box("POST /api/analyze  →  FastAPI Backend",
        ["{ prompt: '...', plan_tier: 'pro', tokens_used_this_month: 500000 }"],
        BLUE_LIGHT, BLUE))
    story.append(SP(4))

    story.append(flow_box("STEP 1: TASK CLASSIFIER  (task_classifier.py)",
        ["Regex scans: 'typescript' (+1), 'component' (+1), 'React' (+1)  =>  task = coding",
         "Complexity score = 0.1 (short prompt, single task)",
         "Output: { primary_task: 'coding', confidence: 0.85, complexity: 0.1 }"],
        VIOLET_LIGHT, VIOLET))
    story.append(SP(4))

    story.append(flow_box("STEP 2: TOKEN ESTIMATOR  (token_estimator.py)",
        ["tiktoken counts input: 8 tokens exactly",
         "coding multiplier 0.5x–3.0x  x  complexity factor 1.08",
         "Output: { input: 8, output_low: 20, output_high: 26, total: 28–34 }"],
        BLUE_LIGHT, BLUE))
    story.append(SP(4))

    story.append(flow_box("STEP 3: MODEL ROUTER  (model_router.py)",
        ["Filter: Pro plan allows Tier 1 + Tier 2 only",
         "Score all 6 allowed models using Quality+Strength+Speed+Context formula",
         "Claude Sonnet 4 scores +6  (wins)  |  Gemini Flash scores -3",
         "Output: { primary: Sonnet4, cheaper: GeminiFlash, quality: GPT-4o }"],
        VIOLET_LIGHT, VIOLET_DARK))
    story.append(SP(4))

    story.append(flow_box("STEP 4: PRICING ENGINE  (pricing_engine.py)",
        ["cost = (8 x $3.00 + 23 x $15.00) / 1,000,000  =  $0.000369",
         "Output: { cost_low: '$0.0001', cost_mid: '$0.0004', cost_high: '$0.0007' }"],
        AMBER_LIGHT, AMBER))
    story.append(SP(4))

    story.append(flow_box("JSON RESPONSE  →  BROWSER  →  UI RENDERS",
        ["Model cards: Sonnet 4 (primary) + Gemini Flash (cheaper) + GPT-4o (quality)",
         "Token dashboard: 28–34 tokens  |  $0.0004 estimated  |  9.5M remaining",
         "Classification badge: 'coding 85%'  |  Complexity meter: Simple"],
        EMERALD_LIGHT, EMERALD))

    story.append(PageBreak())
    return story

# ── Page 10: FAQ ──────────────────────────────────────────────────────────────
def page_faq():
    story = []
    story.append(P("Quick Reference & FAQ", "page_head"))
    story.append(HR())

    faqs = [
        ("Does TokenWise call Claude, GPT, or Gemini internally?",
         "No. Zero LLM API calls are made. TokenWise uses pure regex pattern matching and "
         "math formulas. It works completely offline once the backend is running."),
        ("Are the token estimates exact?",
         "Input tokens are counted exactly using tiktoken. Output tokens are estimated using "
         "task-specific multipliers — actual AI responses vary, so output is always a range."),
        ("Can I trust the cost estimates?",
         "Input cost is exact. Output cost is an estimate range based on typical response "
         "lengths for each task type. Real costs will fall within the shown range."),
        ("Why does the placeholder text change every page load?",
         "The prompt box shows a random hint from a list of 5 examples on each page load. "
         "It is greyed out and disappears the moment you start typing. This is normal."),
        ("What happens if I type something unusual or off-topic?",
         "The classifier falls back to 'simple_qa' task type with a confidence of ~40%. "
         "A balanced mid-tier model is recommended as a safe default."),
        ("How do I add a new AI model or change pricing?",
         "Edit backend/app/config/models.yaml — add the model entry with pricing and "
         "strengths. No Python code changes needed. Restart the backend and it's live."),
        ("How do I change plan limits?",
         "Edit backend/app/config/plans.yaml — change token_limit, cost_limit, or "
         "allowed_quality_tiers. Restart the backend. No code changes needed."),
        ("How is this different from asking ChatGPT which model to use?",
         "TokenWise is instant (no API latency), free to run, works offline, gives exact "
         "token counts for your input, and provides cost estimates. ChatGPT would need "
         "an API call and doesn't know your token budget or plan tier."),
        ("Can I swap in a real ML model for classification?",
         "Yes. The classifier implements TaskClassifierProtocol — build a class with a "
         "classify(prompt) method and swap it in main.py. No other changes needed."),
    ]

    for q, a in faqs:
        story.append(KeepTogether([
            P(f"Q: {q}", "faq_q"),
            P(f"A: {a}", "faq_a"),
            HR(GRAY_MID, 0.5, 0, 2),
        ]))

    story.append(SP(16))

    # File map
    story.append(P("File Reference Map", "section"))
    files = [
        ["backend/app/config/models.yaml",  "All 9 models: pricing, speed, tier, strengths"],
        ["backend/app/config/plans.yaml",   "Free/Pro/Enterprise: token limits, allowed tiers"],
        ["backend/app/router/task_classifier.py", "Keyword patterns + complexity scoring"],
        ["backend/app/estimator/token_estimator.py", "tiktoken input count + output multipliers"],
        ["backend/app/pricing/pricing_engine.py", "Cost = tokens x price / 1M formula"],
        ["backend/app/router/model_router.py", "Scoring engine: picks primary/cheaper/quality"],
        ["backend/app/main.py",             "FastAPI: /api/analyze endpoint wires all 4 steps"],
        ["frontend/src/hooks/useModelRouter.ts", "400ms debounce + AbortController + fetch"],
        ["frontend/src/App.tsx",            "Main page: wires all React components together"],
    ]
    fmap = Table([[P("File","th"), P("What it does","th")]] +
                 [[P(f,"td_l"), P(d,"td_l")] for f,d in files],
                 colWidths=[(W-2*MARGIN)*0.45, (W-2*MARGIN)*0.55])
    fmap.setStyle(TableStyle(BASE_TABLE + [
        ("ALIGN",(0,1),(-1,-1),"LEFT"),
        ("FONTNAME",(0,1),(0,-1),"Courier"),
        ("FONTSIZE",(0,1),(0,-1), 8),
    ]))
    story.append(fmap)
    story.append(SP(16))
    story.append(HR(VIOLET, 1))
    story.append(P("github.com/Gaurika-G/TokenWise", "footer"))
    return story

# ── Build PDF ─────────────────────────────────────────────────────────────────
def build():
    out = "/Users/gaurika/Desktop/Projects/TokenWise/TokenWise/TokenWise-Explained.pdf"
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=1.4*cm,
        title="TokenWise — How It Works",
        author="TokenWise",
        subject="AI Model Router explainer",
    )
    story = []
    story += cover_page()
    story += page_llm()
    story += page_classify()
    story += page_tokens()
    story += page_scoring()
    story += page_cost()
    story += page_plans()
    story += page_tests()
    story += page_flow()
    story += page_faq()
    doc.build(story, canvasmaker=PageNumCanvas)
    print(f"PDF saved: {out}")

build()
