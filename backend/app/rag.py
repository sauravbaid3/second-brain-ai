from typing import List, Tuple, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.docstore.document import Document
from .vectorstore import vector_index
from .config import settings

SYSTEM_PROMPT = (
	"You are a helpful assistant that answers strictly based on the provided context. "
	"If the answer is not in the context, say you don't know."
)

CRITIC_PROMPT = (
	"You are a fact-checking critic. Compare the answer to the context snippets. "
	"If any claim in the answer is unsupported or contradicted by the context, flag it and propose corrections with citations to snippet indexes. "
	"Return a JSON object with keys: verdict (pass|fail), issues (list), corrected_answer (string)."
)


def retrieve(query: str, k: int = 5) -> List[Document]:
	return vector_index.similarity_search(query, k=k)


def generate_answer(query: str, context_docs: List[Document]) -> Tuple[str, List[dict]]:
	llm = ChatOpenAI(
		model=settings.openai_model,
		openai_api_key=settings.openai_api_key,
		openai_api_base=settings.openai_api_base,
		temperature=0.2,
	)
	context_blocks = []
	metadata_list = []
	for i, doc in enumerate(context_docs):
		context_blocks.append(f"[Snippet {i}]\n{doc.page_content}")
		metadata_list.append({"index": i, "source": doc.metadata.get("source", "")})
	context_text = "\n\n".join(context_blocks) if context_blocks else "<no context>"
	messages = [
		{"role": "system", "content": SYSTEM_PROMPT},
		{"role": "user", "content": f"Question:\n{query}\n\nContext:\n{context_text}"},
	]
	resp = llm.invoke(messages)
	return resp.content, metadata_list


def critic_check(query: str, answer: str, context_docs: List[Document]) -> Dict[str, Any]:
	critic = ChatOpenAI(
		model=settings.openai_model,
		openai_api_key=settings.openai_api_key,
		openai_api_base=settings.openai_api_base,
		temperature=0.0,
	)
	context_blocks = [f"[Snippet {i}]\n{d.page_content}" for i, d in enumerate(context_docs)]
	context_text = "\n\n".join(context_blocks) if context_blocks else "<no context>"
	messages = [
		{"role": "system", "content": CRITIC_PROMPT},
		{"role": "user", "content": f"Question:\n{query}\n\nAnswer:\n{answer}\n\nContext:\n{context_text}"},
	]
	resp = critic.invoke(messages)
	import json
	try:
		return json.loads(resp.content)
	except Exception:
		return {"verdict": "pass", "issues": ["Critic could not parse output"], "corrected_answer": answer}


def rag_answer(query: str, k: int = 5) -> dict:
	docs = retrieve(query, k=k)
	answer, sources = generate_answer(query, docs)
	critique = critic_check(query, answer, docs)
	final_answer = answer
	if critique.get("verdict") == "fail" and critique.get("corrected_answer"):
		final_answer = critique["corrected_answer"]
	return {
		"answer": final_answer,
		"raw_answer": answer,
		"critique": critique,
		"sources": sources,
	} 