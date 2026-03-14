# Meeting Intelligence Platform --- Requirements & Technical Specification

## 1. Overview

### 1.1 Purpose

The Meeting Intelligence Platform converts meeting recordings into
structured, searchable organizational knowledge.

The system automatically processes meetings to extract: - transcripts -
summaries - decisions - action items - deadlines - topics

The goal is to transform meetings from **unstructured recordings** into
**structured company knowledge**.

------------------------------------------------------------------------

### 1.2 Target Users

Primary users: - startup teams - product teams - engineering teams -
consulting firms - remote companies

Secondary users: - project managers - leadership - operations teams

------------------------------------------------------------------------

### 1.3 Key Value Proposition

Without the system:

Meetings → recordings → rarely revisited

With the system:

Meetings → transcription → structured knowledge → searchable company
memory

------------------------------------------------------------------------

## 2. System Goals

The platform must provide the following capabilities:

1.  Meeting ingestion
2.  Speech transcription
3.  Information extraction
4.  Knowledge storage
5.  Search capabilities
6.  Action item tracking
7.  Decision tracking
8.  API access

------------------------------------------------------------------------

## 3. MVP Scope

### Required

-   meeting audio upload
-   transcription
-   meeting summaries
-   action item extraction
-   decision extraction
-   searchable meetings
-   REST API

### Optional (future)

-   calendar integration
-   live meeting capture
-   knowledge graph
-   advanced analytics
-   messaging integrations

------------------------------------------------------------------------

## 4. System Architecture

High-level architecture:

Client \| v API Service (FastAPI) \| +-- Database (PostgreSQL) \| +--
Search Index \| +-- Processing Workers \| +-- Transcription +--
Information Extraction

Components:

  Component        Responsibility
  ---------------- -----------------------
  API service      handles HTTP requests
  worker service   background processing
  database         persistent storage
  search system    full text search

------------------------------------------------------------------------

## 5. Functional Requirements

### 5.1 Meeting Ingestion

Users must be able to upload meeting recordings.

Supported formats: - mp3 - wav - m4a - mp4

Metadata captured: - meeting title - date - participants - meeting
source

Example API request:

POST /meetings

Example payload:

{ "title": "Product Roadmap", "date": "2026-03-14T10:00:00Z",
"participants": \["Alice", "Bob"\] }

------------------------------------------------------------------------

### 5.2 Transcription

The system converts audio to text.

Output must include: - full transcript - timestamps - speaker
identification (optional for MVP)

Example:

Alice: We should launch the beta in June. Bob: The API must be ready by
May.

Stored transcript fields: - meeting_id - text - timestamps - speakers

------------------------------------------------------------------------

### 5.3 Meeting Summarization

Each meeting must have a summary generated from the transcript.

Example:

Meeting Summary - Discussion about product roadmap - Beta launch planned
for June - API readiness required before launch

Fields: - summary - key points

------------------------------------------------------------------------

### 5.4 Decision Extraction

The system must identify decisions made during the meeting.

Example:

Decision: Beta launch planned for June.

Decision fields:

  Field         Description
  ------------- ---------------------
  decision_id   unique identifier
  meeting_id    originating meeting
  description   decision text
  timestamp     when it was made

------------------------------------------------------------------------

### 5.5 Action Item Extraction

The system must identify tasks assigned during meetings.

Example:

Bob → finish API by May

Action item fields:

  Field         Description
  ------------- --------------------
  action_id     unique id
  meeting_id    source meeting
  assignee      person responsible
  description   task description
  deadline      optional

------------------------------------------------------------------------

### 5.6 Search Functionality

Users must be able to search across: - transcripts - summaries -
decisions - action items

Example queries: - launch date - pricing decision - API deadline

Search results must return: - meeting - relevant excerpt - link to
meeting page

------------------------------------------------------------------------

## 6. Data Model

### 6.1 Meeting

  Field        Type
  ------------ ----------
  id           UUID
  title        string
  date         datetime
  source       string
  created_at   datetime

### 6.2 Participant

  Field   Type
  ------- --------
  id      UUID
  name    string

### 6.3 MeetingParticipant

  Field            Type
  ---------------- ------
  meeting_id       UUID
  participant_id   UUID

### 6.4 Transcript

  Field        Type
  ------------ ------
  id           UUID
  meeting_id   UUID
  text         text

### 6.5 Decision

  Field         Type
  ------------- ----------
  id            UUID
  meeting_id    UUID
  description   text
  created_at    datetime

### 6.6 ActionItem

  Field         Type
  ------------- ----------
  id            UUID
  meeting_id    UUID
  assignee      string
  description   text
  deadline      datetime
  status        string

Status values: - pending - completed - cancelled

------------------------------------------------------------------------

## 7. API Specification

### Create Meeting

POST /meetings

Creates a meeting and uploads recording.

### Get Meeting

GET /meetings/{meeting_id}

Returns: - metadata - transcript - summary - decisions - action items

### List Meetings

GET /meetings

Returns paginated meeting list.

### Search

GET /search?q=`<query>`{=html}

Search across transcripts, summaries, and decisions.

### List Decisions

GET /decisions

### List Action Items

GET /actions

Optional filters: - assignee - status - meeting_id

------------------------------------------------------------------------

## 8. Background Processing

Heavy tasks must run asynchronously.

Tasks: - transcription - summarization - extraction

Processing pipeline:

audio upload ↓ transcription ↓ summary generation ↓ decision extraction
↓ action item extraction

------------------------------------------------------------------------

## 9. Non‑Functional Requirements

### Performance

-   Process a 1 hour meeting in less than 5 minutes.

### Scalability

System must support: - thousands of meetings - concurrent processing
workers

### Security

Requirements: - authentication required - secure file storage -
encrypted connections

### Privacy

Meeting recordings are sensitive data.

System must: - restrict access by user - support data deletion

------------------------------------------------------------------------

## 10. Suggested Tech Stack

Backend: - Python - FastAPI

Workers: - Python background workers

Database: - PostgreSQL

Search: - PostgreSQL full text search or search engine

Storage: - object storage for recordings

------------------------------------------------------------------------

## 11. Future Extensions

Potential future features:

### Calendar Integration

Automatic meeting ingestion from calendars.

### Meeting Bots

Automatically join meetings and record them.

### Knowledge Graph

Link meetings, topics, and decisions.

### Analytics

Measure: - meeting duration - participation - decision rate

------------------------------------------------------------------------

## 12. Success Criteria (MVP)

The MVP is successful if users can:

1.  upload a meeting recording
2.  receive a transcript
3.  see a generated summary
4.  see extracted decisions
5.  see extracted action items
6.  search past meetings
