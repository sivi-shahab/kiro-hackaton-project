"""Add CRM tables

Revision ID: 003
Revises: 002
Create Date: 2024-01-30 23:06:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None

def upgrade():
    # Create customers table
    op.create_table('customers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_code', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=True),
        sa.Column('phone', sa.String(), nullable=True),
        sa.Column('company', sa.String(), nullable=True),
        sa.Column('industry', sa.String(), nullable=True),
        sa.Column('segment', sa.String(), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('acquisition_date', sa.Date(), nullable=True),
        sa.Column('last_activity_date', sa.Date(), nullable=True),
        sa.Column('total_revenue', sa.Float(), nullable=True),
        sa.Column('churn_risk_score', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_customers_customer_code'), 'customers', ['customer_code'], unique=True)
    op.create_index(op.f('ix_customers_email'), 'customers', ['email'], unique=True)
    op.create_index(op.f('ix_customers_id'), 'customers', ['id'], unique=False)
    
    # Create customer_interactions table
    op.create_table('customer_interactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('interaction_type', sa.String(), nullable=False),
        sa.Column('subject', sa.String(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('outcome', sa.String(), nullable=True),
        sa.Column('interaction_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_customer_interactions_id'), 'customer_interactions', ['id'], unique=False)
    op.create_index('ix_customer_interactions_customer_id', 'customer_interactions', ['customer_id'], unique=False)
    
    # Create sales_transactions table
    op.create_table('sales_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('product_name', sa.String(), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=True),
        sa.Column('transaction_date', sa.Date(), nullable=False),
        sa.Column('sales_rep_id', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_sales_transactions_id'), 'sales_transactions', ['id'], unique=False)
    op.create_index('ix_sales_transactions_customer_id', 'sales_transactions', ['customer_id'], unique=False)
    
    # Create churn_predictions table
    op.create_table('churn_predictions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('risk_score', sa.Float(), nullable=False),
        sa.Column('risk_level', sa.String(), nullable=False),
        sa.Column('factors', sa.Text(), nullable=True),
        sa.Column('prediction_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_churn_predictions_id'), 'churn_predictions', ['id'], unique=False)
    op.create_index('ix_churn_predictions_customer_id', 'churn_predictions', ['customer_id'], unique=False)

def downgrade():
    op.drop_index('ix_churn_predictions_customer_id', table_name='churn_predictions')
    op.drop_index(op.f('ix_churn_predictions_id'), table_name='churn_predictions')
    op.drop_table('churn_predictions')
    
    op.drop_index('ix_sales_transactions_customer_id', table_name='sales_transactions')
    op.drop_index(op.f('ix_sales_transactions_id'), table_name='sales_transactions')
    op.drop_table('sales_transactions')
    
    op.drop_index('ix_customer_interactions_customer_id', table_name='customer_interactions')
    op.drop_index(op.f('ix_customer_interactions_id'), table_name='customer_interactions')
    op.drop_table('customer_interactions')
    
    op.drop_index(op.f('ix_customers_id'), table_name='customers')
    op.drop_index(op.f('ix_customers_email'), table_name='customers')
    op.drop_index(op.f('ix_customers_customer_code'), table_name='customers')
    op.drop_table('customers')
