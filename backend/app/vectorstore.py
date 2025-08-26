from pathlib import Path
from typing import List
from langchain_openai import OpenAIEmbeddings
from langchain.docstore.document import Document
from langchain_community.vectorstores import FAISS
from .config import settings

class VectorIndex:
	def __init__(self):
		self.index_dir = Path(settings.vector_db_dir)
		self.index_dir.mkdir(parents=True, exist_ok=True)
		self.embeddings = OpenAIEmbeddings(
			model=settings.openai_embed_model,
			openai_api_key=settings.openai_api_key,
			openai_api_base=settings.openai_api_base,
		)
		self.vs: FAISS | None = None
		self._load()

	def _load(self):
		index_path = self.index_dir / "faiss_index"
		if index_path.exists():
			self.vs = FAISS.load_local(
				folder_path=str(index_path),
				embeddings=self.embeddings,
				allow_dangerous_deserialization=True,
			)
		else:
			self.vs = None

	def _save(self):
		if self.vs is None:
			return
		index_path = self.index_dir / "faiss_index"
		index_path.mkdir(parents=True, exist_ok=True)
		self.vs.save_local(str(index_path))

	def add_documents(self, documents: List[Document]) -> int:
		if not documents:
			return 0
		if self.vs is None:
			self.vs = FAISS.from_documents(documents, self.embeddings)
		else:
			self.vs.add_documents(documents)
		self._save()
		return len(documents)

	def similarity_search(self, query: str, k: int = 5) -> List[Document]:
		if self.vs is None:
			return []
		return self.vs.similarity_search(query, k=k)

vector_index = VectorIndex() 