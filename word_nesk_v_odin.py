import os
import re
import quopri
from pathlib import Path
from bs4 import BeautifulSoup
from docx import Document
from docx.shared import Pt
import email
import email.policy

folder_path = Path("C:/Users/Admin-callcetner/Desktop/input")
output_file = Path("C:/Users/Admin-callcetner/Desktop/rez/Объединенный_файл.docx")

output_file.parent.mkdir(parents=True, exist_ok=True)

merged_doc = Document()

all_files = sorted(
    [f for f in folder_path.iterdir() if f.suffix.lower() == '.eml'],
    key=lambda x: x.name.lower()
)

print(f"Найдено .eml файлов: {len(all_files)}")

def decode_email_header(header):
    """Декодирует строки в заголовках писем"""
    decoded = []
    for part, encoding in email.header.decode_header(header):
        if isinstance(part, bytes):
            decoded.append(part.decode(encoding or 'utf-8', errors='replace'))
        else:
            decoded.append(part)
    return ''.join(decoded)

def extract_email_text(msg):
    """Извлекает текстовое содержимое из письма"""
    text_content = ""
    html_content = ""

    for part in msg.walk():
        content_type = part.get_content_type()
        content_disposition = str(part.get("Content-Disposition"))

        if "attachment" in content_disposition:
            continue

        if content_type == "text/plain":
            payload = part.get_payload(decode=True)
            charset = part.get_content_charset('utf-8')
            text_content += payload.decode(charset, errors="replace") + "\n\n"

        elif content_type == "text/html":
            payload = part.get_payload(decode=True)
            charset = part.get_content_charset('utf-8')
            html_content += payload.decode(charset, errors="replace")

    if text_content.strip():
        return text_content

    if html_content:
        soup = BeautifulSoup(html_content, 'html.parser')

        for script in soup(["script", "style"]):
            script.extract()

        text = soup.get_text()

        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        return '\n'.join(chunk for chunk in chunks if chunk)

    return "[Нет текстового содержимого]"

for filepath in all_files:
    try:

        with open(filepath, 'rb') as f:
            msg = email.message_from_binary_file(f, policy=email.policy.default)

        subject = decode_email_header(msg.get('Subject', 'Без темы'))
        sender = decode_email_header(msg.get('From', 'Неизвестный отправитель'))
        date = msg.get('Date', 'Неизвестная дата')

        meta = merged_doc.add_paragraph()
        meta.add_run("Тема: ").bold = True
        meta.add_run(f"{subject}\n")

        content = extract_email_text(msg)
        merged_doc.add_paragraph(content)

        merged_doc.add_paragraph("-" * 80)

        print(f"Успешно: {filepath.name}")

    except Exception as e:
        print(f"Ошибка в {filepath.name}: {str(e)}")
        merged_doc.add_heading(f"Ошибка при обработке: {filepath.name}", level=1)
        merged_doc.add_paragraph(str(e))
        merged_doc.add_paragraph("-" * 80)

merged_doc.save(str(output_file))
print(f"Готово! Обработано писем: {len(all_files)}")
print(f"Результат сохранен в: {output_file}")
