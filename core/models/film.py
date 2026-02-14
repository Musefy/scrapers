from typing import Optional

from pydantic import BaseModel, Field

from database.models.film import Film


class ScrapingFilm(BaseModel):
    scraped_id: int = Field(alias="id")
    slug: str
    name: str = Field(alias="name")
    type: str
    score: Optional[float] = Field(None, alias="votes")

    def to_db_row(self) -> Film:
        return Film(
            scraped_id=self.scraped_id,
            title=self.name,
            slug=self.slug,
            rating=int(self.score) if self.score else None,
        )
