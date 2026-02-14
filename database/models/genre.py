from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    def __repr__(self) -> str:
        return f"Genre(id={self.id!r}, name={self.name!r})"
