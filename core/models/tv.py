from typing import Optional

from pydantic import BaseModel, Field

from database.models.tv import TVSeries


class ScrapingTV(BaseModel):
    scraped_id: int = Field(alias="id")
    slug: str
    name: str = Field(alias="name")
    type: str
    score: Optional[float] = Field(None, alias="votes")
    seasons_count: Optional[int] = Field(None, alias="seasons_count")

    def to_db_row(self) -> TVSeries:
        return TVSeries(
            scraped_id=self.scraped_id,
            title=self.name,
            slug=self.slug,
            rating=int(self.score) if self.score else None,
            number_of_seasons=self.seasons_count,
        )
