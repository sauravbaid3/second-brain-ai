from pathlib import Path
from typing import List
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from .vectorstore import vector_index
from .config import settings

md = MarkdownIt()


def load_pdf(path: Path) -> str:
	reader = PdfReader(str(path))
	texts = []
	for page in reader.pages:
		texts.append(page.extract_text() or "")
	return "\n".join(texts)


def load_txt(path: Path) -> str:
	return path.read_text(encoding="utf-8", errors="ignore")


def load_md(path: Path) -> str:
	return md.render(path.read_text(encoding="utf-8", errors="ignore"))


def load_html(path: Path) -> str:
	content = path.read_text(encoding="utf-8", errors="ignore")
	soup = BeautifulSoup(content, "html.parser")
	for script in soup(["script", "style"]):
		script.extract()
	text = soup.get_text(" ")
	return text


def chunk_text(text: str, source: str) -> List[Document]:
	if not text.strip():
		return []
	splitter = RecursiveCharacterTextSplitter(
		chunk_size=1000,
		chunk_overlap=200,
		separators=["\n\n", "\n", ". ", ".", " "]
	)
	chunks = splitter.split_text(text)
	docs = [Document(page_content=chunk, metadata={"source": source}) for chunk in chunks]
	return docs


def ingest_file(file_path: Path) -> int:
	text = ""
	suffix = file_path.suffix.lower()
	if suffix == ".pdf":
		text = load_pdf(file_path)
	elif suffix in [".txt", ".log"]:
		text = load_txt(file_path)
	elif suffix in [".md", ".markdown"]:
		text = load_md(file_path)
	elif suffix in [".html", ".htm"]:
		text = load_html(file_path)
	else:
		# Fallback: treat as text
		text = load_txt(file_path)

	documents = chunk_text(text, source=str(file_path))
	return vector_index.add_documents(documents)


def ingest_all_in_uploads() -> int:
	upload_dir = Path(settings.upload_dir)
	upload_dir.mkdir(parents=True, exist_ok=True)
	count = 0
	for path in upload_dir.rglob("*"):
		if path.is_file():
			count += ingest_file(path)
	return count 