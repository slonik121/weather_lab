"""V1: create weather_records table (initial schema)

Revision ID: 0001_initial
Revises: 
Create Date: 2024-01-01 10:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'weather_records',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('country', sa.String(100), nullable=False),
        sa.Column('location_name', sa.String(200), nullable=False),
        sa.Column('wind_degree', sa.Integer(), nullable=True),
        sa.Column('wind_kph', sa.Float(), nullable=True),
        sa.Column('wind_mph', sa.Float(), nullable=True),
        sa.Column('gust_kph', sa.Float(), nullable=True),
        sa.Column('wind_direction',
                  sa.Enum('N','NNE','NE','ENE','E','ESE','SE','SSE',
                          'S','SSW','SW','WSW','W','WNW','NW','NNW',
                          name='winddirectionenum'),
                  nullable=True),
        sa.Column('last_updated', sa.Date(), nullable=True),
        sa.Column('sunrise', sa.Time(), nullable=True),
        sa.Column('sunset', sa.Time(), nullable=True),
        sa.Column('temperature_c', sa.Float(), nullable=True),
        sa.Column('feels_like_c', sa.Float(), nullable=True),
        sa.Column('humidity', sa.Integer(), nullable=True),
        # Air quality columns — ПОКИ В ОДНІЙ ТАБЛИЦІ (до рефакторингу)
        sa.Column('air_quality_co', sa.Float(), nullable=True),
        sa.Column('air_quality_ozone', sa.Float(), nullable=True),
        sa.Column('air_quality_no2', sa.Float(), nullable=True),
        sa.Column('air_quality_so2', sa.Float(), nullable=True),
        sa.Column('air_quality_pm2_5', sa.Float(), nullable=True),
        sa.Column('air_quality_pm10', sa.Float(), nullable=True),
        sa.Column('air_quality_us_epa_index', sa.Integer(), nullable=True),
        sa.Column('air_quality_gb_defra_index', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_weather_records_country', 'weather_records', ['country'])
    op.create_index('ix_weather_records_last_updated', 'weather_records', ['last_updated'])


def downgrade() -> None:
    op.drop_index('ix_weather_records_last_updated', 'weather_records')
    op.drop_index('ix_weather_records_country', 'weather_records')
    op.drop_table('weather_records')
    # Видаляємо enum тип (лише PostgreSQL)
    bind = op.get_bind()
    if bind.dialect.name == 'postgresql':
        op.execute("DROP TYPE IF EXISTS winddirectionenum")
