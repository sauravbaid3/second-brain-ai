from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl
from typing import List

class Settings(BaseSettings):
	app_env: str = "dev"
	app_host: str = "0.0.0.0"
	app_port: int = 8000

	openai_api_base: AnyHttpUrl | None = None
	openai_api_key: str | None = None
	openai_model: str = "gpt-4o-mini"
	openai_embed_model: str = "text-embedding-3-small"

	data_dir: str = "storage/data"
	vector_db_dir: str = "storage/vector_db"
	upload_dir: str = "storage/uploads"

	cors_allow_origins: str = "*"

	class Config:
		env_file = ".env"
		env_file_encoding = "utf-8"

	@property
	def cors_origins_list(self) -> List[str]:
		if not self.cors_allow_origins:
			return ["*"]
		vals = [v.strip() for v in self.cors_allow_origins.split(",")]
		return [v for v in vals if v]

settings = Settings() 