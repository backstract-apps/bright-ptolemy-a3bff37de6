from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ActionItems(BaseModel):
    note_id: Optional[Union[int, float]]=None
    item_text: str
    owner: Optional[str]=None
    due_date_dt: Optional[Any]=None
    completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadActionItems(BaseModel):
    note_id: Optional[Union[int, float]]=None
    item_text: str
    owner: Optional[str]=None
    due_date_dt: Optional[Any]=None
    completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteDecisions(BaseModel):
    note_id: Optional[Union[int, float]]=None
    decision_text: str
    created_at_dt: Optional[Any]=None


class ReadNoteDecisions(BaseModel):
    note_id: Optional[Union[int, float]]=None
    decision_text: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteQuestions(BaseModel):
    note_id: Optional[Union[int, float]]=None
    question_text: str
    created_at_dt: Optional[Any]=None


class ReadNoteQuestions(BaseModel):
    note_id: Optional[Union[int, float]]=None
    question_text: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteTags(BaseModel):
    note_id: Optional[Union[int, float]]=None
    tag_name: str
    created_at_dt: Optional[Any]=None


class ReadNoteTags(BaseModel):
    note_id: Optional[Union[int, float]]=None
    tag_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notes(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    status: str
    raw_transcript: Optional[str]=None
    cleaned_notes: Optional[str]=None
    summary: Optional[str]=None
    meeting_date_dt: Optional[Any]=None
    template_id: Optional[str]=None
    audio_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotes(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    status: str
    raw_transcript: Optional[str]=None
    cleaned_notes: Optional[str]=None
    summary: Optional[str]=None
    meeting_date_dt: Optional[Any]=None
    template_id: Optional[str]=None
    audio_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Recordings(BaseModel):
    note_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    audio_blob: Optional[str]=None
    mime_type: Optional[str]=None
    size_bytes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadRecordings(BaseModel):
    note_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    audio_blob: Optional[str]=None
    mime_type: Optional[str]=None
    size_bytes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Speakers(BaseModel):
    note_id: Optional[Union[int, float]]=None
    inferred_label: str
    user_defined_name: Optional[str]=None


class ReadSpeakers(BaseModel):
    note_id: Optional[Union[int, float]]=None
    inferred_label: str
    user_defined_name: Optional[str]=None
    class Config:
        from_attributes = True


class TranscriptSegments(BaseModel):
    note_id: Optional[Union[int, float]]=None
    speaker_label: Optional[str]=None
    segment_text: Optional[str]=None
    start_time: Optional[Union[int, float]]=None
    end_time: Optional[Union[int, float]]=None
    segment_order: Optional[Union[int, float]]=None


class ReadTranscriptSegments(BaseModel):
    note_id: Optional[Union[int, float]]=None
    speaker_label: Optional[str]=None
    segment_text: Optional[str]=None
    start_time: Optional[Union[int, float]]=None
    end_time: Optional[Union[int, float]]=None
    segment_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSpeakers(BaseModel):
    note_id: Optional[Union[int, float]]=None
    inferred_label: str = Field(..., max_length=50)
    user_defined_name: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecordings(BaseModel):
    note_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    audio_blob: Optional[str]=None
    mime_type: Optional[str]=None
    size_bytes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecordingsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    audio_blob: Optional[str]=None
    mime_type: Optional[str]=None
    size_bytes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNoteQuestions(BaseModel):
    note_id: Optional[Union[int, float]]=None
    question_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    question_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotes(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    status: str = Field(..., max_length=50)
    raw_transcript: Optional[str]=None
    cleaned_notes: Optional[str]=None
    summary: Optional[str]=None
    meeting_date_dt: Optional[str]=None
    template_id: Optional[str]=None
    audio_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    status: str = Field(..., max_length=50)
    raw_transcript: Optional[str]=None
    cleaned_notes: Optional[str]=None
    summary: Optional[str]=None
    meeting_date_dt: Optional[str]=None
    template_id: Optional[str]=None
    audio_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNoteTags(BaseModel):
    note_id: Optional[Union[int, float]]=None
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTranscriptSegments(BaseModel):
    note_id: Optional[Union[int, float]]=None
    speaker_label: Optional[str]=None
    segment_text: Optional[str]=None
    start_time: Optional[Union[int, float]]=None
    end_time: Optional[Union[int, float]]=None
    segment_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutTranscriptSegmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    speaker_label: Optional[str]=None
    segment_text: Optional[str]=None
    start_time: Optional[Union[int, float]]=None
    end_time: Optional[Union[int, float]]=None
    segment_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostNoteDecisions(BaseModel):
    note_id: Optional[Union[int, float]]=None
    decision_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteDecisionsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    decision_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostActionItems(BaseModel):
    note_id: Optional[Union[int, float]]=None
    item_text: str = Field(..., max_length=100)
    owner: Optional[str]=None
    due_date_dt: Optional[str]=None
    completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutActionItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    item_text: str = Field(..., max_length=100)
    owner: Optional[str]=None
    due_date_dt: Optional[str]=None
    completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSpeakersId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Optional[Union[int, float]]=None
    inferred_label: str = Field(..., max_length=50)
    user_defined_name: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSpeakersIdQueryParams(BaseModel):
    """Query parameter validation for get_speakers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecordingsIdQueryParams(BaseModel):
    """Query parameter validation for get_recordings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecordingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_recordings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_note_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_note_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteDecisionsIdQueryParams(BaseModel):
    """Query parameter validation for get_note_decisions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTranscriptSegmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_transcript_segments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetActionItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_action_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTranscriptSegmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_transcript_segments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSpeakersIdQueryParams(BaseModel):
    """Query parameter validation for delete_speakers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteDecisionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_decisions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteActionItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_action_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
