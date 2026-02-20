from alembic import op
import sqlalchemy as sa

revision = '0003_notifications'
down_revision = '0002_seed_plans'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('notifications',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('kind', sa.String(64), nullable=False),
        sa.Column('dedupe_key', sa.String(128), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('user_id','kind','dedupe_key', name='uq_notify'),
    )


def downgrade() -> None:
    op.drop_table('notifications')
