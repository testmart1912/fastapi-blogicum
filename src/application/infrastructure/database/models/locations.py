from datetime import datetime
from typing import Any

from geoalchemy2 import Geography
from sqlalchemy import CheckConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from application.infrastructure.database.database import Base


class Location(Base):
    __tablename__ = 'blog_location'
    __table_args__ = (
        CheckConstraint(
            'latitude IS NULL OR latitude BETWEEN -90 AND 90',
            name='ck_blog_location_latitude'
        ),
        CheckConstraint(
            'longitude IS NULL OR longitude BETWEEN -180 AND 180',
            name='ck_blog_location_longitude'
        ),
        Index(
            'ix_blog_location_coordinates',
            'coordinates',
            postgresql_using='gist'
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    is_published: Mapped[bool] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    latitude: Mapped[float | None] = mapped_column(nullable=True)
    longitude: Mapped[float | None] = mapped_column(nullable=True)
    coordinates: Mapped[Any | None] = mapped_column(
        Geography(geometry_type='POINT', srid=4326, spatial_index=False),
        nullable=True
    )

    posts: Mapped[list["Post"]] = relationship(back_populates="location")
