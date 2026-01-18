from sqlalchemy import select
from app.db.context import ContextEmbedding
from app.embeddings.gemini_embeddings import GeminiEmbeddingClient
import numpy as np
from numpy.linalg import norm


class ContextService:
    embedding_client = GeminiEmbeddingClient()

    @staticmethod
    async def store_context(db, user_id, session_id, text):
        from app.utils.chunker import chunk_text

        chunks = chunk_text(text)

        for chunk in chunks:
            embedding = await ContextService.embedding_client.embed(chunk)
            record = ContextEmbedding(
                user_id=user_id,
                session_id=session_id,
                content=chunk,
                embedding=embedding,
            )
            db.add(record)

        await db.commit()

    @staticmethod
    async def retrieve_context(db, user_id, query, limit=5, min_similarity=0.60):
        query_embedding = await ContextService.embedding_client.embed(query)
        query_embedding = np.array(query_embedding)  # make sure it's numpy

        distance_threshold = 1.0 - min_similarity

        stmt = (
            select(ContextEmbedding)
            .where(ContextEmbedding.user_id == user_id)
            .limit(limit * 3)  # fetch extra → we'll filter later
        )

        result = await db.execute(stmt)
        candidates = result.scalars().all()

        # Now rank in Python
        contexts = []
        for ctx in candidates:
            emb = np.asarray(ctx.embedding)
            if emb.shape != query_embedding.shape:
                continue  # safety
            dist = 1 - np.dot(emb, query_embedding) / (norm(emb) * norm(query_embedding) + 1e-12)
            if dist <= distance_threshold:
                contexts.append((dist, ctx))

        # Sort by distance (ascending) and take top limit
        contexts.sort(key=lambda x: x[0])
        contexts = [ctx for _, ctx in contexts[:limit]]

        # ─── Debug print ────────────────────────────────────────
        print(f"\nQuery: {query[:60]}{'...' if len(query) > 60 else ''}")
        print(f"Found {len(contexts)} relevant context(s) (min similarity: {min_similarity:.2%})")
        for i, ctx in enumerate(contexts, 1):
            emb = np.asarray(ctx.embedding)
            distance = 1 - np.dot(emb, query_embedding) / (norm(emb) * norm(query_embedding) + 1e-12)
            similarity = 1.0 - distance
            print(
                f" #{i:2d} | sim = {similarity:.3f} dist = {distance:.3f} | "
                f"id={ctx.id} | content={ctx.content[:60]}{'...' if len(ctx.content or '') > 60 else ''}"
            )
        # ────────────────────────────────────────────────────────

        return contexts
