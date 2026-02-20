from alembic import op
import sqlalchemy as sa

revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('tg_id', sa.BigInteger(), nullable=False),
        sa.Column('username', sa.String(255), nullable=True),
        sa.Column('referrer_user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('referral_code', sa.String(64), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('tg_id'), sa.UniqueConstraint('referral_code'))
    op.create_table('plans',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('code', sa.String(16), nullable=False),
        sa.Column('title', sa.String(128), nullable=False),
        sa.Column('price_usdt', sa.Integer(), nullable=False),
        sa.Column('interval_days', sa.Integer(), nullable=False),
        sa.Column('provider_interval_code', sa.String(32)),
        sa.UniqueConstraint('code'))
    op.create_table('subscriptions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('plan_id', sa.Integer(), sa.ForeignKey('plans.id'), nullable=False),
        sa.Column('status', sa.String(32), nullable=False),
        sa.Column('auto_renew', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('provider', sa.String(32), nullable=False),
        sa.Column('provider_subscription_id', sa.String(128)),
        sa.Column('current_period_end', sa.DateTime(timezone=True)),
        sa.Column('grace_until', sa.DateTime(timezone=True)),
        sa.Column('y1_cycle_counter', sa.Integer(), nullable=False, server_default='0'),
        sa.UniqueConstraint('user_id', name='uq_subscription_user'))
    op.create_table('payments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('plan_id', sa.Integer(), sa.ForeignKey('plans.id'), nullable=False),
        sa.Column('provider', sa.String(32), nullable=False),
        sa.Column('external_payment_id', sa.String(128), nullable=False),
        sa.Column('amount_usdt', sa.Numeric(10,2), nullable=False),
        sa.Column('currency', sa.String(16), nullable=False),
        sa.Column('status', sa.String(32), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('external_payment_id', name='uq_external_payment_id'))
    op.create_table('webhook_events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('provider', sa.String(32), nullable=False),
        sa.Column('event_key', sa.String(255), nullable=False),
        sa.Column('payload', sa.Text(), nullable=False),
        sa.Column('processed_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('provider','event_key', name='uq_provider_event'))
    op.create_table('invite_links',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('invite_link', sa.Text(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used', sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade() -> None:
    op.drop_table('invite_links')
    op.drop_table('webhook_events')
    op.drop_table('payments')
    op.drop_table('subscriptions')
    op.drop_table('plans')
    op.drop_table('users')
