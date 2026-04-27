"""V2: refactor — extract air_quality to separate table (без втрати даних)

Revision ID: 0002_extract_air_quality
Revises: 0001_initial
Create Date: 2024-01-01 11:00:00

Етапи:
1. Створюємо нову таблицю air_quality
2. Копіюємо дані з weather_records → air_quality
3. Видаляємо колонки якості повітря з weather_records
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import text

revision = '0002_extract_air_quality'
down_revision = '0001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Створюємо окрему таблицю air_quality
    op.create_table(
        'air_quality',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('weather_record_id', sa.Integer(), nullable=False),
        sa.Column('air_quality_co', sa.Float(), nullable=True),
        sa.Column('air_quality_ozone', sa.Float(), nullable=True),
        sa.Column('air_quality_no2', sa.Float(), nullable=True),
        sa.Column('air_quality_so2', sa.Float(), nullable=True),
        sa.Column('air_quality_pm2_5', sa.Float(), nullable=True),
        sa.Column('air_quality_pm10', sa.Float(), nullable=True),
        sa.Column('air_quality_us_epa_index', sa.Integer(), nullable=True),
        sa.Column('air_quality_gb_defra_index', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ['weather_record_id'], ['weather_records.id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('weather_record_id'),
    )
    op.create_index('ix_air_quality_weather_record_id', 'air_quality', ['weather_record_id'])

    # 2. Копіюємо дані з weather_records → air_quality
    conn = op.get_bind()
    conn.execute(text("""
        INSERT INTO air_quality (
            weather_record_id,
            air_quality_co, air_quality_ozone, air_quality_no2,
            air_quality_so2, air_quality_pm2_5, air_quality_pm10,
            air_quality_us_epa_index, air_quality_gb_defra_index
        )
        SELECT
            id,
            air_quality_co, air_quality_ozone, air_quality_no2,
            air_quality_so2, air_quality_pm2_5, air_quality_pm10,
            air_quality_us_epa_index, air_quality_gb_defra_index
        FROM weather_records
        WHERE air_quality_co IS NOT NULL
           OR air_quality_pm2_5 IS NOT NULL
    """))

    # 3. Видаляємо air_quality-колонки з weather_records
    with op.batch_alter_table('weather_records') as batch_op:
        for col in [
            'air_quality_co', 'air_quality_ozone', 'air_quality_no2',
            'air_quality_so2', 'air_quality_pm2_5', 'air_quality_pm10',
            'air_quality_us_epa_index', 'air_quality_gb_defra_index',
        ]:
            batch_op.drop_column(col)


def downgrade() -> None:
    # 1. Повертаємо колонки у weather_records
    with op.batch_alter_table('weather_records') as batch_op:
        for col in [
            'air_quality_co', 'air_quality_ozone', 'air_quality_no2',
            'air_quality_so2', 'air_quality_pm2_5', 'air_quality_pm10',
        ]:
            batch_op.add_column(sa.Column(col, sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('air_quality_us_epa_index', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('air_quality_gb_defra_index', sa.Integer(), nullable=True))

    # 2. Копіюємо дані назад
    conn = op.get_bind()
    conn.execute(text("""
        UPDATE weather_records wr
        SET
            air_quality_co            = aq.air_quality_co,
            air_quality_ozone         = aq.air_quality_ozone,
            air_quality_no2           = aq.air_quality_no2,
            air_quality_so2           = aq.air_quality_so2,
            air_quality_pm2_5         = aq.air_quality_pm2_5,
            air_quality_pm10          = aq.air_quality_pm10,
            air_quality_us_epa_index  = aq.air_quality_us_epa_index,
            air_quality_gb_defra_index= aq.air_quality_gb_defra_index
        FROM air_quality aq
        WHERE wr.id = aq.weather_record_id
    """))

    # 3. Видаляємо нову таблицю
    op.drop_index('ix_air_quality_weather_record_id', 'air_quality')
    op.drop_table('air_quality')
