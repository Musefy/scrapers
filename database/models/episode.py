from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.db import Base

if TYPE_CHECKING:
    from database.models.season import Season


class Episode(Base):
    __tablename__ = "episodes"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    episode_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    duration: Mapped[Optional[str]] = mapped_column(String)  # or Integer for minutes

    season_id: Mapped[int] = mapped_column(ForeignKey("seasons.id"), nullable=False)

    # Relationship with Season
    season: Mapped["Season"] = relationship(back_populates="episodes")

    def __repr__(self) -> str:
        return f"Episode(id={self.id!r}, episode_number={self.episode_number!r}, title={self.title!r})"
