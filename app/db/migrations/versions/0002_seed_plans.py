from alembic import op
import sqlalchemy as sa

revision = '0002_seed_plans'
down_revision = '0001_init'
branch_labels = None
depends_on = None


def upgrade() -> None:
    plans = sa.table('plans',
        sa.column('code', sa.String),
        sa.column('title', sa.String),
        sa.column('price_usdt', sa.Integer),
        sa.column('interval_days', sa.Integer),
        sa.column('provider_interval_code', sa.String),
    )
    op.bulk_insert(plans, [
        {'code':'m1', 'title':'1 месяц', 'price_usdt':29, 'interval_days':30, 'provider_interval_code':'30'},
        {'code':'m3', 'title':'3 месяца', 'price_usdt':79, 'interval_days':90, 'provider_interval_code':'90'},
        {'code':'y1', 'title':'1 год', 'price_usdt':249, 'interval_days':365, 'provider_interval_code':'365'},
    ])


def downgrade() -> None:
    op.execute("DELETE FROM plans WHERE code in ('m1','m3','y1')")
