from pydantic import BaseModel, ConfigDict, Field


class FavoriteRequest(BaseModel):
    news_id: int = Field(..., alias="newsId", ge=1)

    model_config = ConfigDict(populate_by_name=True)
