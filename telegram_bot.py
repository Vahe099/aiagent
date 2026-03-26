import logging

from sqlalchemy import create_engine
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from interface_adapters.config_loader import EnvLLMConfig, JsonConfigLoader
from interface_adapters.postgres_image_repo import Base, PostgresImageRepository
from interface_adapters.telegram_handler import TelegramHandlers
from main import build_gateway
from use_cases.analyze_and_save import AnalyzeAndSaveUseCase
from use_cases.get_image_answer import GetImageAnswerUseCase
from use_cases.get_user_images import GetUserImagesUseCase

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main() -> None:
    env_config = EnvLLMConfig()

    agent_config = JsonConfigLoader("agent.json").load_agent_config()

    llm_gateway = build_gateway(env_config)

    database_url = env_config.get_database_url()
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)

    image_repo = PostgresImageRepository(engine)

    analyze_and_save = AnalyzeAndSaveUseCase(llm_gateway, image_repo, agent_config)
    get_user_images = GetUserImagesUseCase(image_repo)
    get_image_answer = GetImageAnswerUseCase(image_repo)

    handlers = TelegramHandlers(analyze_and_save, get_user_images, get_image_answer)

    telegram_token = env_config.get_telegram_token()
    app = ApplicationBuilder().token(telegram_token).build()

    app.add_handler(CommandHandler("start", handlers.start_handler))
    app.add_handler(CommandHandler("myimages", handlers.myimages_handler))
    app.add_handler(CommandHandler("answer", handlers.answer_handler))
    app.add_handler(MessageHandler(filters.PHOTO, handlers.photo_handler))

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
