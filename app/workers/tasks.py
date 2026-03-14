import logging
import tempfile
from dataclasses import asdict
from datetime import datetime

from sqlalchemy import select

from app.database import SyncSessionLocal
from app.models.action_item import ActionItem
from app.models.decision import Decision
from app.models.meeting import Meeting
from app.models.summary import Summary
from app.models.transcript import Transcript
from app.providers.llm import get_llm_provider
from app.providers.storage import get_storage_provider
from app.providers.transcription import get_transcription_provider
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


def _update_status(session, meeting: Meeting, status: str, error: str | None = None):
    meeting.status = status
    meeting.error_message = error
    session.commit()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_meeting(self, meeting_id: str):
    """Full processing pipeline: transcribe → summarize → extract.

    Handles retries gracefully by skipping already-completed steps.
    """
    session = SyncSessionLocal()
    try:
        meeting = session.get(Meeting, meeting_id)
        if meeting is None:
            logger.error(f"Meeting {meeting_id} not found")
            return

        storage = get_storage_provider()
        transcription_provider = get_transcription_provider()
        llm = get_llm_provider()

        # Step 1: Transcription (skip if transcript already exists)
        existing_transcript = session.execute(
            select(Transcript).where(Transcript.meeting_id == meeting.id)
        ).scalar_one_or_none()

        if existing_transcript:
            logger.info(f"Transcript already exists for meeting {meeting_id}, skipping transcription")
            transcript_text = existing_transcript.text
        else:
            _update_status(session, meeting, "transcribing")
            logger.info(f"Transcribing meeting {meeting_id}")

            audio_data = storage.load(meeting.audio_file_path)
            suffix = "." + meeting.audio_file_path.rsplit(".", 1)[-1] if "." in meeting.audio_file_path else ".wav"
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
                tmp.write(audio_data)
                tmp.flush()
                result = transcription_provider.transcribe(tmp.name)

            transcript = Transcript(
                meeting_id=meeting.id,
                text=result.text,
                segments=[asdict(s) for s in result.segments] if result.segments else None,
            )
            session.add(transcript)
            session.commit()
            transcript_text = result.text

        # Step 2: Summarization (skip if summary already exists)
        existing_summary = session.execute(
            select(Summary).where(Summary.meeting_id == meeting.id)
        ).scalar_one_or_none()

        if existing_summary:
            logger.info(f"Summary already exists for meeting {meeting_id}, skipping summarization")
        else:
            _update_status(session, meeting, "summarizing")
            logger.info(f"Summarizing meeting {meeting_id}")

            summary_result = llm.summarize(transcript_text)
            summary = Summary(
                meeting_id=meeting.id,
                text=summary_result.summary,
                key_points=summary_result.key_points,
            )
            session.add(summary)
            session.commit()

        # Step 3: Decision extraction (skip if decisions already exist)
        existing_decisions = session.execute(
            select(Decision).where(Decision.meeting_id == meeting.id)
        ).scalars().all()

        if existing_decisions:
            logger.info(f"Decisions already exist for meeting {meeting_id}, skipping extraction")
        else:
            _update_status(session, meeting, "extracting")
            logger.info(f"Extracting decisions for meeting {meeting_id}")

            decisions = llm.extract_decisions(transcript_text)
            for d in decisions:
                session.add(Decision(meeting_id=meeting.id, description=d.description))
            session.commit()

        # Step 4: Action item extraction (skip if action items already exist)
        existing_actions = session.execute(
            select(ActionItem).where(ActionItem.meeting_id == meeting.id)
        ).scalars().all()

        if existing_actions:
            logger.info(f"Action items already exist for meeting {meeting_id}, skipping extraction")
        else:
            logger.info(f"Extracting action items for meeting {meeting_id}")

            action_items = llm.extract_action_items(transcript_text)
            for item in action_items:
                deadline = None
                if item.deadline:
                    try:
                        deadline = datetime.fromisoformat(item.deadline)
                    except ValueError:
                        pass
                session.add(
                    ActionItem(
                        meeting_id=meeting.id,
                        assignee=item.assignee,
                        description=item.description,
                        deadline=deadline,
                    )
                )
            session.commit()

        _update_status(session, meeting, "completed")
        logger.info(f"Meeting {meeting_id} processing completed")

    except Exception as exc:
        logger.exception(f"Error processing meeting {meeting_id}")
        try:
            meeting = session.get(Meeting, meeting_id)
            if meeting:
                _update_status(session, meeting, "failed", str(exc))
        except Exception:
            pass
        raise self.retry(exc=exc)
    finally:
        session.close()
