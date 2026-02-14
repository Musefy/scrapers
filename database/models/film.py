from datetime import date
from typing import List, Optional

from sqlalchemy import Column, Date, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.db import Base
from database.models.genre import Genre

# Association table for Film and Genre
film_genres = Table(
    "film_genres",
    Base.metadata,
    Column("film_id", ForeignKey("films.id"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id"), primary_key=True),
)


class Film(Base):
    __tablename__ = "films"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    scraped_id: Mapped[int] = mapped_column(Integer, unique=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String)
    author: Mapped[Optional[str]] = mapped_column(String)
    rating: Mapped[Optional[int]] = mapped_column(Integer)
    date_publication: Mapped[Optional[date]] = mapped_column(Date)
    image_link: Mapped[Optional[str]] = mapped_column(String)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Many-to-many relationship with Genre
    genres: Mapped[List[Genre]] = relationship(secondary=film_genres)

    def __repr__(self) -> str:
        return f"Film(id={self.id!r}, title={self.title!r})"
