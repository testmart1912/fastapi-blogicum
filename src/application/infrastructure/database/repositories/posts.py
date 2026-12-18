from geoalchemy2 import Geography
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from application.infrastructure.database.repositories.base import BaseRepository
from application.infrastructure.database.models.posts import Post
from application.infrastructure.database.models.locations import Location
from application.core.exceptions.database_exceptions import PostNotFoundException


class PostRepository(BaseRepository[Post]):
    def __init__(self):
        super().__init__(Post, PostNotFoundException)

    async def get_all(
        self,
        session: AsyncSession,
        limit: int = 100,
        offset: int = 0,
        options: list | None = None) -> list[Post]:
        default_options = [
            joinedload(self._model.author),
            joinedload(self._model.category),
            joinedload(self._model.location)
        ]
        return await super().get_all(session, limit, offset, options or default_options)

    async def get_by_id_with_relations(self, session: AsyncSession, post_id: int) -> Post:
        query = (
            select(self._model)
            .options(
                joinedload(self._model.author),
                joinedload(self._model.category),
                joinedload(self._model.location)
            )
            .where(self._model.id == post_id)
        )
        post = await session.scalar(query)
        if not post:
            raise PostNotFoundException()
        return post

    async def get_nearby(
        self,
        session: AsyncSession,
        lat: float,
        lon: float,
        radius_km: float,
        limit: int = 100,
        offset: int = 0,
    ) -> list[tuple[Post, float]]:
        point = func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326).cast(
            Geography(geometry_type='POINT', srid=4326)
        )
        distance = func.ST_Distance(Location.coordinates, point)
        query = (
            select(self._model, distance.label('distance_m'))
            .join(Location, self._model.location_id == Location.id)
            .options(
                joinedload(self._model.author),
                joinedload(self._model.category),
                joinedload(self._model.location),
            )
            .where(Location.coordinates.is_not(None))
            .where(func.ST_DWithin(Location.coordinates, point, radius_km * 1000))
            .order_by(distance)
            .limit(limit)
            .offset(offset)
        )
        result = await session.execute(query)
        return [(post, distance_m) for post, distance_m in result.unique().all()]
