from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from pathlib import Path
from typing import List

from .config import settings
from .ingest import ingest_file, ingest_all_in_uploads
from .rag import rag_answer

app = FastAPI(title="AI Personal Knowledge Base")

app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.cors_origins_list,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


@app.get("/health")
async def health():
	return {"status": "ok"}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
	upload_dir = Path(settings.upload_dir)
	upload_dir.mkdir(parents=True, exist_ok=True)
	dest = upload_dir / file.filename
	content = await file.read()
	dest.write_bytes(content)
	count = ingest_file(dest)
	return {"filename": file.filename, "chunks_indexed": count}


@app.get("/files")
async def list_files():
	upload_dir = Path(settings.upload_dir)
	upload_dir.mkdir(parents=True, exist_ok=True)
	files = []
	for p in upload_dir.rglob("*"):
		if p.is_file():
			files.append({"path": str(p), "name": p.name, "size": p.stat().st_size})
	return {"files": files}


class DeleteReq(BaseModel):
	path: str


@app.delete("/files")
async def delete_file(req: DeleteReq):
	p = Path(req.path)
	if p.exists() and p.is_file():
		p.unlink()
		return {"deleted": req.path}
	raise HTTPException(status_code=404, detail="File not found")


@app.post("/ingest")
async def ingest_all():
	count = ingest_all_in_uploads()
	return {"chunks_indexed": count}


class ChatReq(BaseModel):
	query: str
	k: int = 5


@app.post("/chat")
async def chat(req: ChatReq):
	result = rag_answer(req.query, k=req.k)
	return JSONResponse(result) 