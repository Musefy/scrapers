from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.db import Base

if TYPE_CHECKING:
    from database.models.episode import Episode
    from database.models.tv import TVSeries


class Season(Base):
    __tablename__ = "seasons"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    season_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String)

    tv_series_id: Mapped[int] = mapped_column(
        ForeignKey("tv_series.id"), nullable=False
    )

    # Relationship with TVSeries
    tv_series: Mapped["TVSeries"] = relationship(back_populates="seasons")

    # One-to-many relationship with Episode
    episodes: Mapped[List["Episode"]] = relationship(
        back_populates="season", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Season(id={self.id!r}, season_number={self.season_number!r}, tv_series_id={self.tv_series_id!r})"
