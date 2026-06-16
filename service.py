from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_speakers(
    request: Request,
    db: Session,
):

    query = db.query(models.Speakers)

    speakers_all = query.all()
    speakers_all = (
        [new_data.to_dict() for new_data in speakers_all]
        if speakers_all
        else speakers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"speakers_all": speakers_all},
    }
    return res


async def get_speakers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Speakers)
    query = query.filter(and_(models.Speakers.id == id))

    speakers_one = query.first()

    speakers_one = (
        (
            speakers_one.to_dict()
            if hasattr(speakers_one, "to_dict")
            else vars(speakers_one)
        )
        if speakers_one
        else speakers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"speakers_one": speakers_one},
    }
    return res


async def post_speakers(
    request: Request,
    db: Session,
    raw_data: schemas.PostSpeakers,
):
    note_id: Union[int, float] = raw_data.note_id
    inferred_label: str = raw_data.inferred_label
    user_defined_name: str = raw_data.user_defined_name

    record_to_be_added = {
        "note_id": note_id,
        "inferred_label": inferred_label,
        "user_defined_name": user_defined_name,
    }
    new_speakers = models.Speakers(**record_to_be_added)
    db.add(new_speakers)
    db.commit()
    db.refresh(new_speakers)
    speakers_inserted_record = new_speakers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"speakers_inserted_record": speakers_inserted_record},
    }
    return res


async def get_recordings(
    request: Request,
    db: Session,
):

    query = db.query(models.Recordings)

    recordings_all = query.all()
    recordings_all = (
        [new_data.to_dict() for new_data in recordings_all]
        if recordings_all
        else recordings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recordings_all": recordings_all},
    }
    return res


async def get_recordings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Recordings)
    query = query.filter(and_(models.Recordings.id == id))

    recordings_one = query.first()

    recordings_one = (
        (
            recordings_one.to_dict()
            if hasattr(recordings_one, "to_dict")
            else vars(recordings_one)
        )
        if recordings_one
        else recordings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recordings_one": recordings_one},
    }
    return res


async def post_recordings(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecordings,
):
    note_id: Union[int, float] = raw_data.note_id
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    audio_blob: str = raw_data.audio_blob
    mime_type: str = raw_data.mime_type
    size_bytes: Union[int, float] = raw_data.size_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note_id": note_id,
        "mime_type": mime_type,
        "audio_blob": audio_blob,
        "size_bytes": size_bytes,
        "created_at_dt": created_at_dt,
        "duration_seconds": duration_seconds,
    }
    new_recordings = models.Recordings(**record_to_be_added)
    db.add(new_recordings)
    db.commit()
    db.refresh(new_recordings)
    recordings_inserted_record = new_recordings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recordings_inserted_record": recordings_inserted_record},
    }
    return res


async def put_recordings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecordingsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    audio_blob: str = raw_data.audio_blob
    mime_type: str = raw_data.mime_type
    size_bytes: Union[int, float] = raw_data.size_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Recordings)
    query = query.filter(and_(models.Recordings.id == id))
    recordings_edited_record = query.first()

    if recordings_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "mime_type": mime_type,
            "audio_blob": audio_blob,
            "size_bytes": size_bytes,
            "created_at_dt": created_at_dt,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(recordings_edited_record, key, value)

        db.commit()

        db.refresh(recordings_edited_record)

        recordings_edited_record = (
            recordings_edited_record.to_dict()
            if hasattr(recordings_edited_record, "to_dict")
            else vars(recordings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recordings_edited_record": recordings_edited_record},
    }
    return res


async def delete_recordings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Recordings)
    query = query.filter(and_(models.Recordings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recordings_deleted = record_to_delete.to_dict()
    else:
        recordings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recordings_deleted": recordings_deleted},
    }
    return res


async def get_note_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteQuestions)

    note_questions_all = query.all()
    note_questions_all = (
        [new_data.to_dict() for new_data in note_questions_all]
        if note_questions_all
        else note_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_questions_all": note_questions_all},
    }
    return res


async def get_note_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteQuestions)
    query = query.filter(and_(models.NoteQuestions.id == id))

    note_questions_one = query.first()

    note_questions_one = (
        (
            note_questions_one.to_dict()
            if hasattr(note_questions_one, "to_dict")
            else vars(note_questions_one)
        )
        if note_questions_one
        else note_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_questions_one": note_questions_one},
    }
    return res


async def post_note_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteQuestions,
):
    note_id: Union[int, float] = raw_data.note_id
    question_text: str = raw_data.question_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note_id": note_id,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
    }
    new_note_questions = models.NoteQuestions(**record_to_be_added)
    db.add(new_note_questions)
    db.commit()
    db.refresh(new_note_questions)
    note_questions_inserted_record = new_note_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_questions_inserted_record": note_questions_inserted_record},
    }
    return res


async def put_note_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteQuestionsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    question_text: str = raw_data.question_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NoteQuestions)
    query = query.filter(and_(models.NoteQuestions.id == id))
    note_questions_edited_record = query.first()

    if note_questions_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
        }.items():
            setattr(note_questions_edited_record, key, value)

        db.commit()

        db.refresh(note_questions_edited_record)

        note_questions_edited_record = (
            note_questions_edited_record.to_dict()
            if hasattr(note_questions_edited_record, "to_dict")
            else vars(note_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_questions_edited_record": note_questions_edited_record},
    }
    return res


async def get_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.Notes)

    notes_all = query.all()
    notes_all = (
        [new_data.to_dict() for new_data in notes_all] if notes_all else notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_all": notes_all},
    }
    return res


async def get_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    notes_one = query.first()

    notes_one = (
        (notes_one.to_dict() if hasattr(notes_one, "to_dict") else vars(notes_one))
        if notes_one
        else notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_one": notes_one},
    }
    return res


async def post_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotes,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    status: str = raw_data.status
    raw_transcript: str = raw_data.raw_transcript
    cleaned_notes: str = raw_data.cleaned_notes
    summary: str = raw_data.summary
    meeting_date_dt: str = convert_to_datetime(raw_data.meeting_date_dt)
    template_id: str = raw_data.template_id
    audio_deleted: Union[int, float] = raw_data.audio_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "summary": summary,
        "user_id": user_id,
        "template_id": template_id,
        "audio_deleted": audio_deleted,
        "cleaned_notes": cleaned_notes,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "raw_transcript": raw_transcript,
        "meeting_date_dt": meeting_date_dt,
    }
    new_notes = models.Notes(**record_to_be_added)
    db.add(new_notes)
    db.commit()
    db.refresh(new_notes)
    notes_inserted_record = new_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_inserted_record": notes_inserted_record},
    }
    return res


async def put_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    status: str = raw_data.status
    raw_transcript: str = raw_data.raw_transcript
    cleaned_notes: str = raw_data.cleaned_notes
    summary: str = raw_data.summary
    meeting_date_dt: str = convert_to_datetime(raw_data.meeting_date_dt)
    template_id: str = raw_data.template_id
    audio_deleted: Union[int, float] = raw_data.audio_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))
    notes_edited_record = query.first()

    if notes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "summary": summary,
            "user_id": user_id,
            "template_id": template_id,
            "audio_deleted": audio_deleted,
            "cleaned_notes": cleaned_notes,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "raw_transcript": raw_transcript,
            "meeting_date_dt": meeting_date_dt,
        }.items():
            setattr(notes_edited_record, key, value)

        db.commit()

        db.refresh(notes_edited_record)

        notes_edited_record = (
            notes_edited_record.to_dict()
            if hasattr(notes_edited_record, "to_dict")
            else vars(notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_edited_record": notes_edited_record},
    }
    return res


async def delete_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notes_deleted = record_to_delete.to_dict()
    else:
        notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_deleted": notes_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_note_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteTags)

    note_tags_all = query.all()
    note_tags_all = (
        [new_data.to_dict() for new_data in note_tags_all]
        if note_tags_all
        else note_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_all": note_tags_all},
    }
    return res


async def get_note_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteTags)
    query = query.filter(and_(models.NoteTags.id == id))

    note_tags_one = query.first()

    note_tags_one = (
        (
            note_tags_one.to_dict()
            if hasattr(note_tags_one, "to_dict")
            else vars(note_tags_one)
        )
        if note_tags_one
        else note_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_one": note_tags_one},
    }
    return res


async def post_note_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteTags,
):
    note_id: Union[int, float] = raw_data.note_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note_id": note_id,
        "tag_name": tag_name,
        "created_at_dt": created_at_dt,
    }
    new_note_tags = models.NoteTags(**record_to_be_added)
    db.add(new_note_tags)
    db.commit()
    db.refresh(new_note_tags)
    note_tags_inserted_record = new_note_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_inserted_record": note_tags_inserted_record},
    }
    return res


async def put_note_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteTagsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NoteTags)
    query = query.filter(and_(models.NoteTags.id == id))
    note_tags_edited_record = query.first()

    if note_tags_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "tag_name": tag_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(note_tags_edited_record, key, value)

        db.commit()

        db.refresh(note_tags_edited_record)

        note_tags_edited_record = (
            note_tags_edited_record.to_dict()
            if hasattr(note_tags_edited_record, "to_dict")
            else vars(note_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_edited_record": note_tags_edited_record},
    }
    return res


async def delete_note_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteTags)
    query = query.filter(and_(models.NoteTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_tags_deleted = record_to_delete.to_dict()
    else:
        note_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_deleted": note_tags_deleted},
    }
    return res


async def get_note_decisions(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteDecisions)

    note_decisions_all = query.all()
    note_decisions_all = (
        [new_data.to_dict() for new_data in note_decisions_all]
        if note_decisions_all
        else note_decisions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_decisions_all": note_decisions_all},
    }
    return res


async def get_note_decisions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteDecisions)
    query = query.filter(and_(models.NoteDecisions.id == id))

    note_decisions_one = query.first()

    note_decisions_one = (
        (
            note_decisions_one.to_dict()
            if hasattr(note_decisions_one, "to_dict")
            else vars(note_decisions_one)
        )
        if note_decisions_one
        else note_decisions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_decisions_one": note_decisions_one},
    }
    return res


async def get_action_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ActionItems)

    action_items_all = query.all()
    action_items_all = (
        [new_data.to_dict() for new_data in action_items_all]
        if action_items_all
        else action_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"action_items_all": action_items_all},
    }
    return res


async def get_transcript_segments(
    request: Request,
    db: Session,
):

    query = db.query(models.TranscriptSegments)

    transcript_segments_all = query.all()
    transcript_segments_all = (
        [new_data.to_dict() for new_data in transcript_segments_all]
        if transcript_segments_all
        else transcript_segments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transcript_segments_all": transcript_segments_all},
    }
    return res


async def get_transcript_segments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TranscriptSegments)
    query = query.filter(and_(models.TranscriptSegments.id == id))

    transcript_segments_one = query.first()

    transcript_segments_one = (
        (
            transcript_segments_one.to_dict()
            if hasattr(transcript_segments_one, "to_dict")
            else vars(transcript_segments_one)
        )
        if transcript_segments_one
        else transcript_segments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transcript_segments_one": transcript_segments_one},
    }
    return res


async def post_transcript_segments(
    request: Request,
    db: Session,
    raw_data: schemas.PostTranscriptSegments,
):
    note_id: Union[int, float] = raw_data.note_id
    speaker_label: str = raw_data.speaker_label
    segment_text: str = raw_data.segment_text
    start_time: Union[int, float] = raw_data.start_time
    end_time: Union[int, float] = raw_data.end_time
    segment_order: Union[int, float] = raw_data.segment_order

    record_to_be_added = {
        "note_id": note_id,
        "end_time": end_time,
        "start_time": start_time,
        "segment_text": segment_text,
        "segment_order": segment_order,
        "speaker_label": speaker_label,
    }
    new_transcript_segments = models.TranscriptSegments(**record_to_be_added)
    db.add(new_transcript_segments)
    db.commit()
    db.refresh(new_transcript_segments)
    transcript_segments_inserted_record = new_transcript_segments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "transcript_segments_inserted_record": transcript_segments_inserted_record
        },
    }
    return res


async def put_transcript_segments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTranscriptSegmentsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    speaker_label: str = raw_data.speaker_label
    segment_text: str = raw_data.segment_text
    start_time: Union[int, float] = raw_data.start_time
    end_time: Union[int, float] = raw_data.end_time
    segment_order: Union[int, float] = raw_data.segment_order

    query = db.query(models.TranscriptSegments)
    query = query.filter(and_(models.TranscriptSegments.id == id))
    transcript_segments_edited_record = query.first()

    if transcript_segments_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "end_time": end_time,
            "start_time": start_time,
            "segment_text": segment_text,
            "segment_order": segment_order,
            "speaker_label": speaker_label,
        }.items():
            setattr(transcript_segments_edited_record, key, value)

        db.commit()

        db.refresh(transcript_segments_edited_record)

        transcript_segments_edited_record = (
            transcript_segments_edited_record.to_dict()
            if hasattr(transcript_segments_edited_record, "to_dict")
            else vars(transcript_segments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "transcript_segments_edited_record": transcript_segments_edited_record
        },
    }
    return res


async def get_action_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ActionItems)
    query = query.filter(and_(models.ActionItems.id == id))

    action_items_one = query.first()

    action_items_one = (
        (
            action_items_one.to_dict()
            if hasattr(action_items_one, "to_dict")
            else vars(action_items_one)
        )
        if action_items_one
        else action_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"action_items_one": action_items_one},
    }
    return res


async def post_note_decisions(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteDecisions,
):
    note_id: Union[int, float] = raw_data.note_id
    decision_text: str = raw_data.decision_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note_id": note_id,
        "created_at_dt": created_at_dt,
        "decision_text": decision_text,
    }
    new_note_decisions = models.NoteDecisions(**record_to_be_added)
    db.add(new_note_decisions)
    db.commit()
    db.refresh(new_note_decisions)
    note_decisions_inserted_record = new_note_decisions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_decisions_inserted_record": note_decisions_inserted_record},
    }
    return res


async def put_note_decisions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteDecisionsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    decision_text: str = raw_data.decision_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NoteDecisions)
    query = query.filter(and_(models.NoteDecisions.id == id))
    note_decisions_edited_record = query.first()

    if note_decisions_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "created_at_dt": created_at_dt,
            "decision_text": decision_text,
        }.items():
            setattr(note_decisions_edited_record, key, value)

        db.commit()

        db.refresh(note_decisions_edited_record)

        note_decisions_edited_record = (
            note_decisions_edited_record.to_dict()
            if hasattr(note_decisions_edited_record, "to_dict")
            else vars(note_decisions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_decisions_edited_record": note_decisions_edited_record},
    }
    return res


async def post_action_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostActionItems,
):
    note_id: Union[int, float] = raw_data.note_id
    item_text: str = raw_data.item_text
    owner: str = raw_data.owner
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed: Union[int, float] = raw_data.completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "owner": owner,
        "note_id": note_id,
        "completed": completed,
        "item_text": item_text,
        "due_date_dt": due_date_dt,
        "created_at_dt": created_at_dt,
    }
    new_action_items = models.ActionItems(**record_to_be_added)
    db.add(new_action_items)
    db.commit()
    db.refresh(new_action_items)
    action_items_inserted_record = new_action_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"action_items_inserted_record": action_items_inserted_record},
    }
    return res


async def put_action_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutActionItemsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    item_text: str = raw_data.item_text
    owner: str = raw_data.owner
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed: Union[int, float] = raw_data.completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ActionItems)
    query = query.filter(and_(models.ActionItems.id == id))
    action_items_edited_record = query.first()

    if action_items_edited_record:
        for key, value in {
            "id": id,
            "owner": owner,
            "note_id": note_id,
            "completed": completed,
            "item_text": item_text,
            "due_date_dt": due_date_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(action_items_edited_record, key, value)

        db.commit()

        db.refresh(action_items_edited_record)

        action_items_edited_record = (
            action_items_edited_record.to_dict()
            if hasattr(action_items_edited_record, "to_dict")
            else vars(action_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"action_items_edited_record": action_items_edited_record},
    }
    return res


async def delete_transcript_segments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TranscriptSegments)
    query = query.filter(and_(models.TranscriptSegments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        transcript_segments_deleted = record_to_delete.to_dict()
    else:
        transcript_segments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transcript_segments_deleted": transcript_segments_deleted},
    }
    return res


async def put_speakers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSpeakersId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    inferred_label: str = raw_data.inferred_label
    user_defined_name: str = raw_data.user_defined_name

    query = db.query(models.Speakers)
    query = query.filter(and_(models.Speakers.id == id))
    speakers_edited_record = query.first()

    if speakers_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "inferred_label": inferred_label,
            "user_defined_name": user_defined_name,
        }.items():
            setattr(speakers_edited_record, key, value)

        db.commit()

        db.refresh(speakers_edited_record)

        speakers_edited_record = (
            speakers_edited_record.to_dict()
            if hasattr(speakers_edited_record, "to_dict")
            else vars(speakers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"speakers_edited_record": speakers_edited_record},
    }
    return res


async def delete_speakers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Speakers)
    query = query.filter(and_(models.Speakers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        speakers_deleted = record_to_delete.to_dict()
    else:
        speakers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"speakers_deleted": speakers_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaC5zb3RpQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICJhMWE5YmEwMzcwZTA0ZmM5OTg0YzRlYzYxMzljYWIxMCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJheXVzaC5zb3RpIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMjQ5NDMwLCAiZXhwaXJ5X3RpbWUiOiAxNzgyMjQ5NDMwffJKSi4H2o1KU0V7KyttkdNR_CdVQ_Bd6Q6fHdrdoViRywQ92p-qGWCzNnfyb53RIS3ARc765S_MnFL3B2MbZw8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_f3876362638a481dbeab9937f65a5968",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_note_decisions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteDecisions)
    query = query.filter(and_(models.NoteDecisions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_decisions_deleted = record_to_delete.to_dict()
    else:
        note_decisions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_decisions_deleted": note_decisions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """33hBg8OI57LqyMzUIsaypjD-geoYJHjGhREv66Fv-JY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def delete_action_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ActionItems)
    query = query.filter(and_(models.ActionItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        action_items_deleted = record_to_delete.to_dict()
    else:
        action_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"action_items_deleted": action_items_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_note_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteQuestions)
    query = query.filter(and_(models.NoteQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_questions_deleted = record_to_delete.to_dict()
    else:
        note_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_questions_deleted": note_questions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """33hBg8OI57LqyMzUIsaypjD-geoYJHjGhREv66Fv-JY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """33hBg8OI57LqyMzUIsaypjD-geoYJHjGhREv66Fv-JY=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
