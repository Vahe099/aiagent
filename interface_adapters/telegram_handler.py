import asyncio
import os
import uuid
from typing import Dict, List, Tuple

from telegram import Bot, Update
from telegram.ext import ContextTypes

from use_cases.analyze_and_save import AnalyzeAndSaveUseCase
from use_cases.get_image_answer import GetImageAnswerUseCase
from use_cases.get_user_images import GetUserImagesUseCase

IMAGES_DIR = "images"

# media_group_id -> list of (user_id, file_id)
_media_groups: Dict[str, List[Tuple[int, str]]] = {}
# media_group_id -> (chat_id, asyncio.TimerHandle)
_media_group_meta: Dict[str, Tuple[int, asyncio.TimerHandle]] = {}


class TelegramHandlers:
    def __init__(
        self,
        analyze_and_save: AnalyzeAndSaveUseCase,
        get_user_images: GetUserImagesUseCase,
        get_image_answer: GetImageAnswerUseCase,
    ) -> None:
        self._analyze_and_save = analyze_and_save
        self._get_user_images = get_user_images
        self._get_image_answer = get_image_answer

    async def start_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        text = (
            "Welcome to the Image Validation Bot!\n\n"
            "Send me one or more images and I will analyze them.\n\n"
            "Commands:\n"
            "/myimages — view all your previously analyzed images\n"
            "/answer <id> — get the saved analysis for a specific record ID"
        )
        await update.message.reply_text(text)

    async def photo_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        message = update.message
        user_id = message.from_user.id
        photo = message.photo[-1]  # highest resolution
        file_id = photo.file_id
        media_group_id = message.media_group_id
        chat_id = message.chat_id

        if media_group_id:
            if media_group_id not in _media_groups:
                _media_groups[media_group_id] = []

            _media_groups[media_group_id].append((user_id, file_id))

            if media_group_id in _media_group_meta:
                _, handle = _media_group_meta[media_group_id]
                handle.cancel()

            loop = asyncio.get_event_loop()
            handle = loop.call_later(
                1.5,
                lambda mgid=media_group_id, cid=chat_id: asyncio.ensure_future(
                    self._process_media_group(context.bot, mgid, cid)
                ),
            )
            _media_group_meta[media_group_id] = (chat_id, handle)
        else:
            await self._process_single_photo(update, context, user_id, file_id)

    async def _download_file(self, bot: Bot, file_id: str) -> str:
        tg_file = await bot.get_file(file_id)
        ext = os.path.splitext(tg_file.file_path)[1] if tg_file.file_path else ".jpg"
        filename = f"{uuid.uuid4()}{ext}"
        os.makedirs(IMAGES_DIR, exist_ok=True)
        local_path = os.path.join(IMAGES_DIR, filename)
        await tg_file.download_to_drive(local_path)
        return local_path

    async def _process_single_photo(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        user_id: int,
        file_id: str,
    ) -> None:
        await update.message.reply_text("Analyzing your image, please wait...")
        try:
            local_path = await self._download_file(context.bot, file_id)
            record = await asyncio.to_thread(
                self._analyze_and_save.execute, user_id, file_id, local_path
            )
            await update.message.reply_text(f"Record #{record.id}\n\n{record.response}")
        except Exception as exc:
            await update.message.reply_text(f"Error processing image: {exc}")

    async def _process_media_group(self, bot: Bot, media_group_id: str, chat_id: int) -> None:
        photos = _media_groups.pop(media_group_id, [])
        _media_group_meta.pop(media_group_id, None)

        if not photos:
            return

        for user_id, file_id in photos:
            try:
                local_path = await self._download_file(bot, file_id)
                record = await asyncio.to_thread(
                    self._analyze_and_save.execute, user_id, file_id, local_path
                )
                await bot.send_message(
                    chat_id=chat_id,
                    text=f"Record #{record.id}\n\n{record.response}",
                )
            except Exception as exc:
                await bot.send_message(chat_id=chat_id, text=f"Error processing image: {exc}")

    async def myimages_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user_id = update.message.from_user.id
        records = await asyncio.to_thread(self._get_user_images.execute, user_id)

        if not records:
            await update.message.reply_text("You have no analyzed images yet.")
            return

        for record in records:
            date_str = record.created_at.strftime("%Y-%m-%d %H:%M") if record.created_at else "unknown"
            caption = f"Record #{record.id} | {date_str}"
            try:
                await update.message.reply_photo(photo=record.telegram_file_id, caption=caption)
            except Exception:
                await update.message.reply_text(
                    f"{caption}\n(Image no longer available on Telegram)"
                )

    async def answer_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        args = context.args
        if not args or not args[0].isdigit():
            await update.message.reply_text("Usage: /answer <id>")
            return

        record_id = int(args[0])
        record = await asyncio.to_thread(self._get_image_answer.execute, record_id)

        if record is None:
            await update.message.reply_text(f"Record not found: #{record_id}")
            return

        date_str = record.created_at.strftime("%Y-%m-%d %H:%M") if record.created_at else "unknown"
        await update.message.reply_text(f"Record #{record.id} | {date_str}\n\n{record.response}")
