"""V3: add is_safe_to_go_outside boolean column to air_quality

Revision ID: 0003_add_safe_outside
Revises: 0002_extract_air_quality
Create Date: 2024-01-01 12:00:00

Завдання 3 — у 3 етапи:
  Етап A: ALTER TABLE — додаємо колонку з DEFAULT NULL
  Етап B: UPDATE     — заповнюємо за формулою
  Етап C: (опціонально) можна виставити NOT NULL DEFAULT FALSE
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import text

revision = '0003_add_safe_outside'
down_revision = '0002_extract_air_quality'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Етап A: додаємо колонку, дефолт = NULL (невідомо)
    with op.batch_alter_table('air_quality') as batch_op:
        batch_op.add_column(
            sa.Column('is_safe_to_go_outside', sa.Boolean(), nullable=True, default=None)
        )

    # Етап B: заповнюємо логікою:
    #   SAFE = True  якщо pm2_5 <= 35 І us_epa_index <= 2 (Good/Moderate)
    #   SAFE = False якщо pm2_5 > 35  АБО us_epa_index >= 3
    #   NULL залишається якщо даних немає взагалі
    conn = op.get_bind()
    conn.execute(text("""
        UPDATE air_quality
        SET is_safe_to_go_outside = CASE
            WHEN air_quality_pm2_5 IS NULL AND air_quality_us_epa_index IS NULL
                THEN NULL
            WHEN (air_quality_pm2_5 IS NOT NULL AND air_quality_pm2_5 > 35)
              OR (air_quality_us_epa_index IS NOT NULL AND air_quality_us_epa_index >= 3)
                THEN FALSE
            ELSE TRUE
        END
    """))


def downgrade() -> None:
    with op.batch_alter_table('air_quality') as batch_op:
        batch_op.drop_column('is_safe_to_go_outside')
