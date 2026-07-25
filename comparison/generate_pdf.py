"""
Generate a PDF report from the Model_Comparison_Report.md using fpdf2 and markdown.
"""

import markdown
import re
from fpdf import FPDF
from html.parser import HTMLParser


def clean_text(text):
    """Remove/replace Unicode characters that fpdf core fonts can't handle."""
    replacements = {
        '\u2014': '--',   # em dash
        '\u2013': '-',    # en dash
        '\u2018': "'",    # left single quote
        '\u2019': "'",    # right single quote
        '\u201c': '"',    # left double quote
        '\u201d': '"',    # right double quote
        '\u2026': '...',  # ellipsis
        '\u2022': '-',    # bullet
        '\u2192': '->',   # right arrow
        '\u2190': '<-',   # left arrow
        '\u2264': '<=',   # less than or equal
        '\u2265': '>=',   # greater than or equal
        '\u00b9': '1',    # superscript 1
        '\u00b2': '2',    # superscript 2
        '\u00d7': 'x',    # multiplication sign
        '\u2248': '~',    # approximately
        '\u00e9': 'e',    # e acute
        '&gt;': '>',
        '&lt;': '<',
        '&amp;': '&',
        '\u2003': ' ',    # em space
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Remove any remaining non-latin1 characters
    text = text.encode('latin-1', errors='replace').decode('latin-1')
    return text


class MarkdownHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.current_tag = None
        self.current_data = ""
        self.in_table = False
        self.current_table = []
        self.current_row = []
        self.in_header_row = False
        self.in_blockquote = False
        self.blockquote_text = ""
        self.in_list = False

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2", "h3", "h4"):
            self.current_tag = tag
            self.current_data = ""
        elif tag == "p":
            self.current_tag = "p"
            self.current_data = ""
        elif tag == "table":
            self.in_table = True
            self.current_table = []
        elif tag == "thead":
            self.in_header_row = True
        elif tag == "tr":
            self.current_row = []
        elif tag in ("th", "td"):
            self.current_tag = tag
            self.current_data = ""
        elif tag == "blockquote":
            self.in_blockquote = True
            self.blockquote_text = ""
        elif tag == "hr":
            self.elements.append({"type": "hr"})
        elif tag in ("ul", "ol"):
            self.in_list = True
        elif tag == "li":
            self.current_tag = "li"
            self.current_data = ""

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3", "h4"):
            self.elements.append({"type": tag, "text": clean_text(self.current_data.strip())})
            self.current_tag = None
        elif tag == "p":
            if self.in_blockquote:
                self.blockquote_text += self.current_data.strip() + " "
            else:
                text = clean_text(self.current_data.strip())
                if text:
                    self.elements.append({"type": "p", "text": text})
            self.current_tag = None
        elif tag == "table":
            self.in_table = False
            self.elements.append({"type": "table", "rows": self.current_table})
            self.current_table = []
        elif tag == "thead":
            self.in_header_row = False
        elif tag == "tr":
            if self.current_row:
                self.current_table.append({"cells": self.current_row, "is_header": self.in_header_row})
            self.current_row = []
        elif tag in ("th", "td"):
            self.current_row.append(clean_text(self.current_data.strip()))
            self.current_tag = None
        elif tag == "blockquote":
            self.in_blockquote = False
            self.elements.append({"type": "blockquote", "text": clean_text(self.blockquote_text.strip())})
        elif tag in ("ul", "ol"):
            self.in_list = False
        elif tag == "li":
            text = clean_text(self.current_data.strip())
            if text:
                self.elements.append({"type": "li", "text": text})
            self.current_tag = None

    def handle_data(self, data):
        if self.current_tag:
            self.current_data += data


class ReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 6, "AgroWare V2 - Model Comparison Report", align="L")
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")


def generate_pdf(md_path, pdf_path):
    with open(md_path, "r", encoding="utf-8") as f:
        md_content = f.read()

    html_content = markdown.markdown(md_content, extensions=["tables", "fenced_code"])

    parser = MarkdownHTMLParser()
    parser.feed(html_content)

    pdf = ReportPDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    for elem in parser.elements:
        etype = elem["type"]

        if etype == "h1":
            pdf.set_font("Helvetica", "B", 18)
            pdf.set_text_color(26, 26, 46)
            pdf.ln(4)
            pdf.multi_cell(0, 8, elem["text"])
            pdf.set_draw_color(22, 33, 62)
            pdf.set_line_width(0.8)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(4)

        elif etype == "h2":
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(22, 33, 62)
            pdf.multi_cell(0, 7, elem["text"])
            pdf.set_draw_color(15, 52, 96)
            pdf.set_line_width(0.4)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(2)

        elif etype == "h3":
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(15, 52, 96)
            pdf.multi_cell(0, 6, elem["text"])
            pdf.ln(1)

        elif etype == "h4":
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(51, 51, 51)
            pdf.multi_cell(0, 6, elem["text"])
            pdf.ln(1)

        elif etype == "p":
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(51, 51, 51)
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', elem["text"])
            pdf.multi_cell(0, 5, text)
            pdf.ln(1)

        elif etype == "blockquote":
            pdf.set_font("Helvetica", "I", 8)
            pdf.set_text_color(80, 80, 80)
            pdf.set_fill_color(248, 249, 250)
            y_start = pdf.get_y()
            pdf.set_x(14)
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', elem["text"])
            pdf.multi_cell(182, 4.5, text, fill=True)
            pdf.set_draw_color(15, 52, 96)
            pdf.set_line_width(0.8)
            pdf.line(12, y_start, 12, pdf.get_y())
            pdf.ln(2)

        elif etype == "li":
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(51, 51, 51)
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', elem["text"])
            pdf.set_x(15)
            pdf.cell(5, 5, "-")
            pdf.multi_cell(170, 5, text)

        elif etype == "table":
            rows = elem["rows"]
            if not rows:
                continue

            num_cols = max(len(r["cells"]) for r in rows) if rows else 0
            if num_cols == 0:
                continue

            page_width = 190
            col_width = min(page_width / num_cols, 60)

            for row in rows:
                cells = row["cells"]
                is_header = row["is_header"]

                if is_header:
                    pdf.set_font("Helvetica", "B", 7)
                    pdf.set_fill_color(22, 33, 62)
                    pdf.set_text_color(255, 255, 255)
                else:
                    pdf.set_font("Helvetica", "", 7)
                    pdf.set_fill_color(255, 255, 255)
                    pdf.set_text_color(51, 51, 51)

                row_height = 5

                if pdf.get_y() + row_height > 275:
                    pdf.add_page()

                for i, text in enumerate(cells):
                    if i < num_cols:
                        truncated = text[:45] + ".." if len(text) > 47 else text
                        pdf.cell(col_width, row_height, truncated, border=1, fill=is_header)

                pdf.ln(row_height)

            pdf.ln(2)

        elif etype == "hr":
            pdf.ln(3)
            pdf.set_draw_color(200, 200, 200)
            pdf.set_line_width(0.3)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(3)

    pdf.output(pdf_path)
    print(f"PDF generated successfully: {pdf_path}")


if __name__ == "__main__":
    generate_pdf("comparison/Model_Comparison_Report.md", "comparison/Model_Comparison_Report.pdf")
