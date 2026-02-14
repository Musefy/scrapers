import enum
from datetime import date
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Column, Date, Enum, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.db import Base
from database.models.genre import Genre

if TYPE_CHECKING:
    from database.models.season import Season


class MediaType(enum.Enum):
    TV = "TV"
    ANIME = "ANIME"


# Association table for TVSeries and Genre
tv_series_genres = Table(
    "tv_series_genres",
    Base.metadata,
    Column("tv_series_id", ForeignKey("tv_series.id"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id"), primary_key=True),
)


class TVSeries(Base):
    __tablename__ = "tv_series"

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

    number_of_seasons: Mapped[Optional[int]] = mapped_column(Integer)
    type: Mapped[MediaType] = mapped_column(Enum(MediaType), default=MediaType.TV)

    # Many-to-many relationship with Genre
    genres: Mapped[List[Genre]] = relationship(secondary=tv_series_genres)

    # One-to-many relationship with Season
    seasons: Mapped[List["Season"]] = relationship(
        back_populates="tv_series", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"TVSeries(id={self.id!r}, title={self.title!r}, type={self.type!r})"
