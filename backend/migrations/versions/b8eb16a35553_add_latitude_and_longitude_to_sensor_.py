"""add latitude and longitude to sensor_readings

Revision ID: b8eb16a35553
Revises: 758ddc3057e7
Create Date: 2026-08-06 23:51:33.274214

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'b8eb16a35553'
down_revision = '758ddc3057e7'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('sensor_readings', schema=None) as batch_op:
        batch_op.add_column(sa.Column('latitude', sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('longitude', sa.Float(), nullable=True))


def downgrade():
    with op.batch_alter_table('sensor_readings', schema=None) as batch_op:
        batch_op.drop_column('longitude')
        batch_op.drop_column('latitude')