"""Build a library-styled interview Q&A PDF from INTERVIEW.md."""
from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "INTERVIEW.md"
BUILD = ROOT / "_build"
HTML_PATH = BUILD / "interview.html"
PDF_PATH = ROOT / "Camel-Interview-QA.pdf"

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return text


def slug(title: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", title).strip("-").lower()
    return s or "section"


def parse_table(lines: list[str], i: int) -> tuple[str, int]:
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        rows.append(row)
        i += 1
    if len(rows) >= 2 and all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in rows[1]):
        header, body = rows[0], rows[2:]
    else:
        header, body = None, rows
    out = ['<div class="table-wrap"><table>']
    if header:
        out.append("<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead>")
    out.append("<tbody>")
    for row in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out), i


def parse_fence(lines: list[str], i: int) -> tuple[str, str, int]:
    lang = lines[i].strip()[3:].strip() or "text"
    i += 1
    buf = []
    while i < len(lines) and not lines[i].strip().startswith("```"):
        buf.append(lines[i])
        i += 1
    if i < len(lines):
        i += 1
    code = html.escape("\n".join(buf).rstrip() + "\n")
    return lang, code, i


def is_dsl_label(line: str) -> str | None:
    t = line.strip()
    if not t.endswith(":"):
        return None
    low = t[:-1].lower()
    if "yaml" in low:
        return "yaml"
    if low.startswith("java") or " java" in low:
        return "java"
    return None


def render_code(lang: str, code: str, label: str | None = None) -> str:
    kind = "yaml" if lang.lower() in {"yaml", "yml"} else "java" if lang.lower() == "java" else lang.lower()
    badge = label or {"yaml": "YAML DSL", "java": "Java DSL", "text": "Commands", "properties": "Properties"}.get(kind, lang.upper())
    return (
        f'<figure class="code {kind}">'
        f'<figcaption>{html.escape(badge)}</figcaption>'
        f"<pre><code>{code}</code></pre>"
        f"</figure>"
    )


def render_blocks(lines: list[str]) -> str:
    html_parts: list[str] = []
    i = 0
    para: list[str] = []

    def flush_para() -> None:
        nonlocal para
        if para:
            html_parts.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped == "---":
            flush_para()
            i += 1
            continue
        if stripped.startswith("|"):
            flush_para()
            table, i = parse_table(lines, i)
            html_parts.append(table)
            continue
        if stripped.startswith("```"):
            flush_para()
            lang, code, i = parse_fence(lines, i)
            html_parts.append(render_code(lang, code))
            continue
        label = is_dsl_label(stripped)
        fence_at = i + 1
        while fence_at < len(lines) and not lines[fence_at].strip():
            fence_at += 1
        if label and fence_at < len(lines) and lines[fence_at].strip().startswith("```"):
            flush_para()
            lang, code, i = parse_fence(lines, fence_at)
            nxt = i
            while nxt < len(lines) and not lines[nxt].strip():
                nxt += 1
            paired = False
            if label == "yaml" and nxt < len(lines) and is_dsl_label(lines[nxt].strip()) == "java":
                n2 = nxt + 1
                while n2 < len(lines) and not lines[n2].strip():
                    n2 += 1
                if n2 < len(lines) and lines[n2].strip().startswith("```"):
                    lang2, code2, i = parse_fence(lines, n2)
                    html_parts.append(
                        '<div class="dsl-pair">'
                        + render_code("yaml", code, "YAML DSL")
                        + render_code("java", code2, "Java DSL")
                        + "</div>"
                    )
                    paired = True
            if not paired:
                pretty = "YAML DSL" if label == "yaml" else "Java DSL"
                html_parts.append(render_code(lang, code, pretty))
            continue
        if stripped.startswith("- "):
            flush_para()
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append("<li>" + inline(lines[i].strip()[2:]) + "</li>")
                i += 1
            html_parts.append("<ul>" + "".join(items) + "</ul>")
            continue
        para.append(stripped)
        i += 1
    flush_para()
    return "\n".join(html_parts)


def parse_markdown(text: str) -> list[dict]:
    lines = text.splitlines()
    sections: list[dict] = []
    current = None
    buf: list[str] = []

    def close() -> None:
        nonlocal buf, current
        if current is None:
            return
        # Split questions
        questions = []
        intro: list[str] = []
        q = None
        qbuf: list[str] = []
        for line in buf:
            m = re.match(r"\*\*(Q\d+\.|S\d+\.)\s*(.+?)\*\*\s*$", line.strip())
            if m:
                if q:
                    q["body"] = qbuf
                    questions.append(q)
                q = {"id": m.group(1).rstrip("."), "title": m.group(2).strip(), "body": []}
                qbuf = []
            elif q is None:
                intro.append(line)
            else:
                qbuf.append(line)
        if q:
            q["body"] = qbuf
            questions.append(q)
        current["intro"] = intro
        current["questions"] = questions
        current["raw"] = buf
        sections.append(current)
        buf = []

    for line in lines:
        if line.startswith("## "):
            close()
            title = line[3:].strip()
            current = {"title": title, "id": slug(title)}
            buf = []
        elif current is not None:
            buf.append(line)
    close()
    return sections


CSS = r"""
@page {
  size: A4;
  margin: 16mm 14mm 18mm 14mm;
  @bottom-left {
    content: "For internal training use  ·  Camel 4.22.3 LTS";
    font-family: "Segoe UI", Calibri, sans-serif;
    font-size: 8.5pt;
    color: #6b7c90;
  }
  @bottom-right {
    content: counter(page);
    font-family: "Segoe UI", Calibri, sans-serif;
    font-size: 8.5pt;
    color: #6b7c90;
  }
}
@page :first {
  margin: 0;
  @bottom-left { content: none; }
  @bottom-right { content: none; }
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  color: #1c2b3a;
  font-family: "Segoe UI", Calibri, sans-serif;
  font-size: 10.4pt;
  line-height: 1.45;
  background: #fff;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.cover {
  page-break-after: always;
  height: 297mm;
  padding: 22mm 18mm 16mm;
  color: #fff;
  background:
    radial-gradient(circle at 86% 78%, rgba(56, 132, 255, 0.18), transparent 28%),
    linear-gradient(160deg, #071526 0%, #0d2744 58%, #12345a 100%);
  position: relative;
  overflow: hidden;
}
.kicker {
  color: #7eb6ff;
  letter-spacing: 0.18em;
  font-size: 9pt;
  font-weight: 700;
  text-transform: uppercase;
}
.cover h1 {
  margin: 14mm 0 4mm;
  font-size: 34pt;
  line-height: 1.05;
  font-weight: 750;
}
.cover h1 span { display: block; font-weight: 500; color: #d7e6f7; }
.cover .lede {
  max-width: 140mm;
  color: #c5d5e8;
  font-size: 12pt;
  line-height: 1.45;
}
.rule {
  width: 28mm;
  height: 3.5px;
  margin: 8mm 0;
  border-radius: 99px;
  background: linear-gradient(90deg, #2dd4bf, #3b82f6);
}
.pills { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 8mm; }
.pill {
  border: 1px solid rgba(255,255,255,0.22);
  border-radius: 999px;
  padding: 4px 11px;
  font-size: 8.6pt;
  color: #e8f1fb;
}
.cover-foot {
  position: absolute;
  left: 18mm;
  right: 18mm;
  bottom: 16mm;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  color: #d5e4f5;
  font-size: 10pt;
}
.cover-foot strong { display: block; font-size: 13pt; color: #fff; }
.muted { color: #9fb3c9; font-size: 9pt; }
.toc, .howto, .section { page-break-before: always; }
h2.page-title {
  margin: 0 0 4mm;
  font-size: 22pt;
  color: #0d2744;
}
.toc-list { list-style: none; padding: 0; margin: 6mm 0 0; }
.toc-list li {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  padding: 7px 0;
  border-bottom: 1px solid #e6edf4;
}
.toc-list a { color: #0d2744; text-decoration: none; font-weight: 600; }
.toc-list .pg { color: #3b82f6; font-weight: 700; min-width: 18px; text-align: right; }
.callout {
  background: #f3f8ff;
  border-left: 4px solid #3b82f6;
  border-radius: 8px;
  padding: 10px 12px;
  margin: 4mm 0 5mm;
}
.banner {
  background: linear-gradient(120deg, #0d2744, #1a4b86);
  color: #fff;
  border-radius: 12px;
  padding: 12px 16px 13px;
  margin: 0 0 5mm;
}
.banner .chap {
  color: #8ec5ff;
  font-size: 8.4pt;
  letter-spacing: 0.16em;
  font-weight: 700;
}
.banner h2 { margin: 3px 0 0; font-size: 18pt; line-height: 1.15; }
.qa {
  border: 1px solid #e4edf5;
  border-radius: 12px;
  padding: 10px 12px 11px;
  margin: 0 0 8px;
  background: #fff;
  break-inside: avoid;
  page-break-inside: avoid;
}
.dsl-pair, .code, table, .banner { break-inside: avoid; page-break-inside: avoid; }
.qhead { display: flex; gap: 8px; align-items: flex-start; margin-bottom: 5px; }
.qid {
  flex: 0 0 auto;
  background: #0d2744;
  color: #fff;
  border-radius: 999px;
  font-size: 8pt;
  font-weight: 700;
  padding: 2px 8px;
  margin-top: 2px;
}
.qtitle { font-weight: 700; color: #0d2744; font-size: 11pt; }
.qa p { margin: 0 0 6px; }
.qa ul { margin: 0 0 6px 18px; padding: 0; }
.answer-label {
  display: inline-block;
  color: #0f766e;
  font-size: 8pt;
  font-weight: 800;
  letter-spacing: 0.12em;
  margin-bottom: 3px;
}
.dsl-pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin: 6px 0 4px;
}
.code {
  margin: 6px 0;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid #d5e0ea;
  background: #f7fafc;
}
.code figcaption {
  font-size: 8pt;
  font-weight: 800;
  letter-spacing: 0.08em;
  padding: 5px 10px;
  color: #fff;
  background: #1a4b86;
}
.code.yaml figcaption { background: #0f766e; }
.code.java figcaption { background: #9a3412; }
.code pre {
  margin: 0;
  padding: 8px 10px 9px;
  color: #1e293b;
  font-family: Consolas, "Cascadia Mono", monospace;
  font-size: 7.8pt;
  line-height: 1.38;
  white-space: pre-wrap;
  word-break: break-word;
}
.table-wrap { margin: 6px 0 8px; }
table { width: 100%; border-collapse: collapse; font-size: 9.3pt; }
th {
  text-align: left;
  background: #0d2744;
  color: #fff;
  padding: 6px 8px;
  font-weight: 700;
}
td { padding: 6px 8px; border-bottom: 1px solid #e4edf5; vertical-align: top; }
tr:nth-child(even) td { background: #f6f9fc; }
code {
  font-family: Consolas, "Cascadia Mono", monospace;
  font-size: 0.92em;
  background: #eef3f8;
  padding: 0 4px;
  border-radius: 4px;
}
.plain { margin-top: 2mm; }
"""


def section_number(title: str) -> str:
    m = re.match(r"(\d+)", title)
    return m.group(1) if m else ""


def build_html(sections: list[dict], pages: dict[str, int] | None = None) -> str:
    pages = pages or {}
    toc_items = []
    for sec in sections:
        pg = pages.get(sec["id"], "")
        toc_items.append(
            f'<li><a href="#{sec["id"]}">{html.escape(sec["title"])}</a>'
            f'<span class="pg">{pg}</span></li>'
        )

    body = []
    body.append(
        """
<section class="cover">
  <div class="kicker">Interview pack · YAML DSL and Java DSL</div>
  <h1>Apache Camel<span>Interview Questions and Answers</span></h1>
  <div class="rule"></div>
  <p class="lede">Section-wise questions from the learning library. Each route answer is shown in YAML DSL and Java DSL so you can speak either notation in the interview.</p>
  <div class="pills">
    <span class="pill">Camel 4.22.3 LTS</span>
    <span class="pill">Core · DSL · EIPs</span>
    <span class="pill">Errors · Kafka · REST</span>
    <span class="pill">Testing · Production</span>
  </div>
  <div class="cover-foot">
    <div>
      <div class="muted">PREPARED FOR</div>
      <strong>Apache Camel Learning Library</strong>
      <div class="muted">Sunil Kumar Thadapaneni</div>
    </div>
    <div class="muted">Edition: December 2026 · Camel 4.22.3 LTS</div>
  </div>
</section>
"""
    )
    body.append(
        f"""
<section class="toc">
  <div class="kicker" style="color:#3b82f6">Contents</div>
  <h2 class="page-title">Study map</h2>
  <p>Work through the sections in order. Say each answer in 30–60 seconds, then read the YAML and Java blocks.</p>
  <ol class="toc-list">{''.join(toc_items)}</ol>
</section>
<section class="howto">
  <div class="kicker" style="color:#3b82f6">How to use</div>
  <h2 class="page-title">Answer pattern</h2>
  <div class="callout"><strong>Definition → why it exists → one example → one production note.</strong> If the interviewer asks for code, write YAML first, then the same route in Java DSL.</div>
  <div class="table-wrap"><table>
    <thead><tr><th>Section</th><th>What interviewers probe</th></tr></thead>
    <tbody>
      <tr><td>01–03</td><td>Camel vs a server, Exchange, headers vs variables</td></tr>
      <tr><td>04</td><td>Same route in YAML and Java, REST DSL</td></tr>
      <tr><td>05–07</td><td>EIPs, transform, Direct vs SEDA vs Kafka</td></tr>
      <tr><td>08</td><td>Retry defaults, handled, DLQ, poison messages</td></tr>
      <tr><td>09–12</td><td>Templates, tests, Boot/Quarkus, health and metrics</td></tr>
      <tr><td>13</td><td>REST, Kafka, database, and capstone design</td></tr>
    </tbody>
  </table></div>
</section>
"""
    )

    for sec in sections:
        num = section_number(sec["title"])
        chap = f"SECTION {num}" if num else "REFERENCE"
        parts = [
            f'<section class="section" id="{sec["id"]}">',
            f'<div class="banner"><div class="chap">{chap}</div><h2>{html.escape(sec["title"])}</h2></div>',
        ]
        if sec["questions"]:
            intro_html = render_blocks(sec["intro"])
            if intro_html.strip():
                parts.append(f'<div class="plain">{intro_html}</div>')
            for q in sec["questions"]:
                body_html = render_blocks(q["body"])
                parts.append(
                    f'<article class="qa">'
                    f'<div class="qhead"><span class="qid">{html.escape(q["id"])}</span>'
                    f'<div class="qtitle">{inline(q["title"])}</div></div>'
                    f'<div class="answer-label">ANSWER</div>'
                    f"{body_html}</article>"
                )
        else:
            parts.append(f'<div class="plain">{render_blocks(sec["raw"])}</div>')
        parts.append("</section>")
        body.append("\n".join(parts))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>Apache Camel Interview Questions and Answers</title>
  <style>{CSS}</style>
</head>
<body>
{''.join(body)}
</body>
</html>
"""


def find_browser() -> Path:
    for path in CHROME_CANDIDATES:
        if path.exists():
            return path
    raise SystemExit("Chrome or Edge is required to print the PDF.")


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    browser = find_browser()
    url = html_path.resolve().as_uri()
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        url,
    ]
    subprocess.run(cmd, check=True)


def find_section_pages(pdf_path: Path, sections: list[dict]) -> dict[str, int]:
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    found: dict[str, int] = {}
    for i, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        if "Study map" in text or "Answer pattern" in text:
            continue
        for sec in sections:
            if sec["id"] in found:
                continue
            if sec["title"] in text and ("SECTION" in text or "REFERENCE" in text):
                found[sec["id"]] = i
    return found


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    sections = parse_markdown(SRC.read_text(encoding="utf-8"))
    HTML_PATH.write_text(build_html(sections), encoding="utf-8")
    if PDF_PATH.exists():
        PDF_PATH.unlink()
    print_pdf(HTML_PATH, PDF_PATH)
    pages = find_section_pages(PDF_PATH, sections)
    HTML_PATH.write_text(build_html(sections, pages), encoding="utf-8")
    if PDF_PATH.exists():
        PDF_PATH.unlink()
    print_pdf(HTML_PATH, PDF_PATH)
    print(f"sections={len(sections)} toc={pages} pdf={PDF_PATH} bytes={PDF_PATH.stat().st_size}")


if __name__ == "__main__":
    main()
