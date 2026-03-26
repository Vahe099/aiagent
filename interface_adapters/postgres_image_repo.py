from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, Column, DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from entities.image_record import ImageRecord
from use_cases.ports import ImageRepository


class Base(DeclarativeBase):
    pass


class ImageRecordORM(Base):
    __tablename__ = "image_records"

    id = Column(Integer, primary_key=True)
    telegram_user_id = Column(BigInteger, nullable=False, index=True)
    telegram_file_id = Column(String, nullable=False)
    image_path = Column(String, nullable=False)
    response = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


def _to_entity(orm: ImageRecordORM) -> ImageRecord:
    return ImageRecord(
        id=orm.id,
        telegram_user_id=orm.telegram_user_id,
        telegram_file_id=orm.telegram_file_id,
        image_path=orm.image_path,
        response=orm.response,
        created_at=orm.created_at,
    )


class PostgresImageRepository(ImageRepository):
    def __init__(self, engine) -> None:
        self._engine = engine

    def save(self, record: ImageRecord) -> ImageRecord:
        with Session(self._engine) as session:
            orm = ImageRecordORM(
                telegram_user_id=record.telegram_user_id,
                telegram_file_id=record.telegram_file_id,
                image_path=record.image_path,
                response=record.response,
                created_at=record.created_at,
            )
            session.add(orm)
            session.commit()
            session.refresh(orm)
            record.id = orm.id
            return record

    def get_by_user(self, telegram_user_id: int) -> List[ImageRecord]:
        with Session(self._engine) as session:
            rows = (
                session.query(ImageRecordORM)
                .filter(ImageRecordORM.telegram_user_id == telegram_user_id)
                .order_by(ImageRecordORM.created_at.desc())
                .all()
            )
            return [_to_entity(r) for r in rows]

    def get_by_id(self, record_id: int) -> Optional[ImageRecord]:
        with Session(self._engine) as session:
            row = session.query(ImageRecordORM).filter(ImageRecordORM.id == record_id).first()
            return _to_entity(row) if row else None
