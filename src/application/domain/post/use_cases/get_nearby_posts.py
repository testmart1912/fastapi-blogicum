from typing import List

from application.infrastructure.database.database import database
from application.infrastructure.database.repositories.posts import PostRepository
from application.schemas.posts import PostResponseSchema, PostNearbyResponseSchema


class GetNearbyPostsUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(
        self,
        lat: float,
        lon: float,
        radius_km: float,
        limit: int = 100,
        offset: int = 0,
    ) -> List[PostNearbyResponseSchema]:
        async with self._database.session() as session:
            rows = await self._repo.get_nearby(
                session=session,
                lat=lat,
                lon=lon,
                radius_km=radius_km,
                limit=limit,
                offset=offset,
            )

        return [
            PostNearbyResponseSchema(
                **PostResponseSchema.model_validate(obj=post).model_dump(),
                distance_km=round(distance_m / 1000, 3),
            )
            for post, distance_m in rows
        ]