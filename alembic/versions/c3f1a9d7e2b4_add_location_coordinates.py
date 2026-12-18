"""add_location_coordinates

Revision ID: c3f1a9d7e2b4
Revises: b9ef7b4f85dd
Create Date: 2026-12-18 00:00:00.000000

"""
from typing import Sequence, Union

from geoalchemy2 import Geography
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3f1a9d7e2b4'
down_revision: Union[str, Sequence[str], None] = 'b9ef7b4f85dd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Enable PostGIS and add location coordinates."""
    op.execute('CREATE EXTENSION IF NOT EXISTS postgis')

    op.add_column(
        'blog_location',
        sa.Column('latitude', sa.Float(), nullable=True),
        schema='application'
    )
    op.add_column(
        'blog_location',
        sa.Column('longitude', sa.Float(), nullable=True),
        schema='application'
    )
    op.add_column(
        'blog_location',
        sa.Column(
            'coordinates',
            Geography(geometry_type='POINT', srid=4326, spatial_index=False),
            nullable=True
        ),
        schema='application'
    )
    op.create_check_constraint(
        'ck_blog_location_latitude',
        'blog_location',
        'latitude IS NULL OR latitude BETWEEN -90 AND 90',
        schema='application'
    )
    op.create_check_constraint(
        'ck_blog_location_longitude',
        'blog_location',
        'longitude IS NULL OR longitude BETWEEN -180 AND 180',
        schema='application'
    )
    op.create_index(
        'ix_blog_location_coordinates',
        'blog_location',
        ['coordinates'],
        unique=False,
        schema='application',
        postgresql_using='gist'
    )


def downgrade() -> None:
    """Drop location coordinates."""
    op.drop_index(
        'ix_blog_location_coordinates',
        table_name='blog_location',
        schema='application'
    )
    op.drop_constraint(
        'ck_blog_location_longitude',
        'blog_location',
        schema='application',
        type_='check'
    )
    op.drop_constraint(
        'ck_blog_location_latitude',
        'blog_location',
        schema='application',
        type_='check'
    )
    op.drop_column('blog_location', 'coordinates', schema='application')
    op.drop_column('blog_location', 'longitude', schema='application')
    op.drop_column('blog_location', 'latitude', schema='application')