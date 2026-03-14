import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.search import SearchResult


async def search_meetings(
    session: AsyncSession,
    query: str,
    user_id: uuid.UUID,
    limit: int = 20,
) -> list[SearchResult]:
    sql = text("""
        WITH search_query AS (
            SELECT plainto_tsquery('english', :query) AS q
        )
        SELECT * FROM (
            SELECT
                'transcript' AS type,
                m.id AS meeting_id,
                m.title AS meeting_title,
                ts_headline('english', t.text, q, 'MaxWords=40, MinWords=20') AS excerpt,
                ts_rank(to_tsvector('english', t.text), q) AS relevance
            FROM transcripts t
            JOIN meetings m ON m.id = t.meeting_id
            CROSS JOIN search_query
            WHERE m.created_by = :user_id
              AND to_tsvector('english', t.text) @@ q

            UNION ALL

            SELECT
                'summary' AS type,
                m.id AS meeting_id,
                m.title AS meeting_title,
                ts_headline('english', s.text, q, 'MaxWords=40, MinWords=20') AS excerpt,
                ts_rank(to_tsvector('english', s.text), q) AS relevance
            FROM summaries s
            JOIN meetings m ON m.id = s.meeting_id
            CROSS JOIN search_query
            WHERE m.created_by = :user_id
              AND to_tsvector('english', s.text) @@ q

            UNION ALL

            SELECT
                'decision' AS type,
                m.id AS meeting_id,
                m.title AS meeting_title,
                ts_headline('english', d.description, q, 'MaxWords=40, MinWords=20') AS excerpt,
                ts_rank(to_tsvector('english', d.description), q) AS relevance
            FROM decisions d
            JOIN meetings m ON m.id = d.meeting_id
            CROSS JOIN search_query
            WHERE m.created_by = :user_id
              AND to_tsvector('english', d.description) @@ q

            UNION ALL

            SELECT
                'action_item' AS type,
                m.id AS meeting_id,
                m.title AS meeting_title,
                ts_headline('english', a.description, q, 'MaxWords=40, MinWords=20') AS excerpt,
                ts_rank(to_tsvector('english', a.description), q) AS relevance
            FROM action_items a
            JOIN meetings m ON m.id = a.meeting_id
            CROSS JOIN search_query
            WHERE m.created_by = :user_id
              AND to_tsvector('english', a.description) @@ q
        ) results
        ORDER BY relevance DESC
        LIMIT :limit
    """)

    result = await session.execute(sql, {"query": query, "user_id": str(user_id), "limit": limit})
    rows = result.fetchall()

    return [
        SearchResult(
            type=row.type,
            meeting_id=row.meeting_id,
            meeting_title=row.meeting_title,
            excerpt=row.excerpt,
            relevance=float(row.relevance),
        )
        for row in rows
    ]
