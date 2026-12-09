from pypdf import PdfReader
from docx import Document
from pptx import Presentation


def read_pdf(file):
    reader = PdfReader(file)
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def read_docx(file):
    doc = Document(file)
    parts = [p.text for p in doc.paragraphs]
    # Word tables are not normal paragraphs, so we read them too
    for table in doc.tables:
        for row in table.rows:
            parts.append(" ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def read_pptx(file):
    prs = Presentation(file)
    parts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
        # speaker notes often have useful explanations
        if slide.has_notes_slide:
            notes_frame = slide.notes_slide.notes_text_frame
            if notes_frame:
                parts.append(notes_frame.text)
    return "\n".join(parts)


def read_file(file):
    """Looks at the file name and uses the right reader."""
    name = file.name.lower()
    if name.endswith(".pdf"):
        return read_pdf(file)
    if name.endswith(".docx"):
        return read_docx(file)
    if name.endswith(".pptx"):
        return read_pptx(file)
    return ""


def split_into_chunks(text, size=300):
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]


def find_relevant(chunks, question, top=2):
    question_words = set(question.lower().split())
    scored = []
    for chunk in chunks:
        score = len(question_words & set(chunk.lower().split()))
        scored.append((score, chunk))
    scored.sort(reverse=True)
    return [chunk for score, chunk in scored[:top] if score > 0]
