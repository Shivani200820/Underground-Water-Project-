
"""add road inspection priority fields

Revision ID: 3cdb688366d0
Revises: ba555ed6a619
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '3cdb688366d0'
down_revision: Union[str, Sequence[str], None] = 'ba555ed6a619'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'road_inspection_alerts',
        sa.Column('assigned_to', sa.Integer(), nullable=True)
    )

    op.add_column(
        'road_inspection_alerts',
        sa.Column(
            'severity',
            sa.Enum('LOW', 'MEDIUM', 'HIGH', name='alert_severity'),
            nullable=False,
            server_default='MEDIUM'
        )
    )

    op.add_column(
        'road_inspection_alerts',
        sa.Column('latitude', sa.Float(), nullable=True)
    )

    op.add_column(
        'road_inspection_alerts',
        sa.Column('longitude', sa.Float(), nullable=True)
    )

    op.add_column(
        'road_inspection_alerts',
        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now()
        )
    )

    op.create_foreign_key(
        'fk_road_inspection_alerts_assigned_to_users',
        'road_inspection_alerts',
        'users',
        ['assigned_to'],
        ['id']
    )


def downgrade() -> None:
    op.drop_constraint(
        'fk_road_inspection_alerts_assigned_to_users',
        'road_inspection_alerts',
        type_='foreignkey'
    )

    op.drop_column('road_inspection_alerts', 'updated_at')
    op.drop_column('road_inspection_alerts', 'longitude')
    op.drop_column('road_inspection_alerts', 'latitude')
    op.drop_column('road_inspection_alerts', 'severity')
    op.drop_column('road_inspection_alerts', 'assigned_to')
