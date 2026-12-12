"""Posts, tags and editor feedback. SQLite by default; set DATABASE_URL for PostgreSQL."""
import os
import re
from datetime import datetime, timezone

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import (Column, DateTime, ForeignKey, Integer, String, Table, Text, create_engine, select)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


class Base(DeclarativeBase):
    pass


post_tags = Table("post_tags", Base.metadata,
                  Column("post_id", ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
                  Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True))


class Tag(Base):
    __tablename__ = "tags"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(220), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    suggested: Mapped[str] = mapped_column(Text, default="")  # what the model proposed (for feedback)
    created: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    tags: Mapped[list[Tag]] = relationship(secondary=post_tags, lazy="selectin")


class Store:
    def __init__(self, url: str | None = None):
        url = url or os.getenv("DATABASE_URL") or "sqlite:///blogs.db"
        url = re.sub(r"^postgres(ql)?://", "postgresql+psycopg://", url)
        self.engine = create_engine(url)
        Base.metadata.create_all(self.engine)

    def save(self, title, content, tags, suggested=()):
        names = list(dict.fromkeys(t.strip()[:100] for t in tags if t.strip()))
        with Session(self.engine) as s:
            base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:200] or "post"
            slug, i = base, 1
            while s.scalar(select(Post.id).where(Post.slug == slug)):
                i += 1
                slug = f"{base}-{i}"
            rows = [s.scalar(select(Tag).where(Tag.name == n)) or Tag(name=n) for n in names]
            post = Post(slug=slug, title=title[:200], content=content, tags=rows,
                        suggested="|".join(suggested))
            s.add(post)
            s.commit()
            return post.id

    def posts(self):
        with Session(self.engine) as s:
            return [{"id": p.id, "slug": p.slug, "title": p.title, "content": p.content,
                     "tags": [t.name for t in p.tags],
                     "suggested": [x for x in p.suggested.split("|") if x]}
                    for p in s.scalars(select(Post).order_by(Post.id))]

    def related(self, post_id: int, k: int = 3):
        posts = self.posts()
        ids = [p["id"] for p in posts]
        if post_id not in ids:
            return None
        if len(posts) < 2:
            return []
        # tags repeated so they weigh more than ordinary words
        docs = [" ".join([p["title"], p["content"]] + p["tags"] * 3) for p in posts]
        matrix = TfidfVectorizer(stop_words="english").fit_transform(docs)
        i = ids.index(post_id)
        scores = cosine_similarity(matrix[i], matrix)[0]
        ranked = sorted((j for j in range(len(posts)) if j != i and scores[j] > 0), key=lambda j: -scores[j])
        return [{"id": posts[j]["id"], "title": posts[j]["title"], "score": round(float(scores[j]), 3)}
                for j in ranked[:k]]
