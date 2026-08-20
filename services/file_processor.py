import os
import pypdf
import docx
import openpyxl


def extract_text(file_path: str, extension: str) -> str:
    ext = extension.lower()
    if ext == ".pdf":
        return extract_pdf(file_path)
    elif ext in (".docx", ".doc"):
        return extract_docx(file_path)
    elif ext in (".xlsx", ".xls"):
        return extract_xlsx(file_path)
    elif ext in (".txt", ".csv"):
        return extract_text_file(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")


def extract_pdf(file_path: str) -> str:
    text_content = []
    with open(file_path, "rb") as f:
        reader = pypdf.PdfReader(f)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_content.append(text)
    return "\n\n".join(text_content)


def extract_docx(file_path: str) -> str:
    doc = docx.Document(file_path)
    text_content = []
    for para in doc.paragraphs:
        if para.text:
            text_content.append(para.text)
    for table in doc.tables:
        for row in table.rows:
            row_data = [cell.text for cell in row.cells]
            text_content.append(" | ".join(row_data))
    return "\n".join(text_content)


def extract_xlsx(file_path: str) -> str:
    wb = openpyxl.load_workbook(file_path, read_only=True)
    text_content = []
    for sheet in wb.sheetnames:
        text_content.append(f"--- Sheet: {sheet} ---")
        ws = wb[sheet]
        for row in ws.iter_rows(values_only=True):
            row_str = " | ".join(str(val) if val is not None else "" for val in row)
            text_content.append(row_str)
    return "\n".join(text_content)


def extract_text_file(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()
