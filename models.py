from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ActionItems(Base):
    __tablename__ = "action_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    item_text = Column(String)
    owner = Column(String, nullable=True)
    due_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NoteDecisions(Base):
    __tablename__ = "note_decisions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    decision_text = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NoteQuestions(Base):
    __tablename__ = "note_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    question_text = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NoteTags(Base):
    __tablename__ = "note_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    tag_name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notes(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    title = Column(String)
    status = Column(String)
    raw_transcript = Column(String, nullable=True)
    cleaned_notes = Column(String, nullable=True)
    summary = Column(String, nullable=True)
    meeting_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    template_id = Column(String, nullable=True)
    audio_deleted = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Recordings(Base):
    __tablename__ = "recordings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    audio_blob = Column(String, nullable=True)
    mime_type = Column(String, nullable=True)
    size_bytes = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Speakers(Base):
    __tablename__ = "speakers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    inferred_label = Column(String)
    user_defined_name = Column(String, nullable=True)


class TranscriptSegments(Base):
    __tablename__ = "transcript_segments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, nullable=True)
    speaker_label = Column(String, nullable=True)
    segment_text = Column(String, nullable=True)
    start_time = Column(Integer, nullable=True)
    end_time = Column(Integer, nullable=True)
    segment_order = Column(Integer, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


