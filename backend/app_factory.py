from pathlib import Path

from flask import Flask

from backend.routes import main_bp, register_services
from backend.services import database_service
from backend.services.chatbot_service import ChatbotService
from backend.services.embedding_service import EmbeddingService


def create_app() -> Flask:
    project_root = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
    )
    app.config["SECRET_KEY"] = "local-dev-secret-key"

    database_service.init_db()

    embedding_service = EmbeddingService()
    embedding_service.load(database_service.fetch_knowledge_base())

    chatbot_service = ChatbotService(embedding_service)
    register_services(chatbot_service, embedding_service)
    app.register_blueprint(main_bp)

    return app