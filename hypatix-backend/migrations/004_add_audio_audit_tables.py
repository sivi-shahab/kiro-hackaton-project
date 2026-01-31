"""Add audio audit tables

Revision ID: 004
Revises: 003
Create Date: 2024-01-30 23:09:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None

def upgrade():
    # Create audio_audits table
    op.create_table('audio_audits',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('audit_id', sa.String(), nullable=True),
        sa.Column('filename', sa.String(), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=False),
        sa.Column('duration_seconds', sa.Float(), nullable=True),
        sa.Column('upload_user_id', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audio_audits_audit_id'), 'audio_audits', ['audit_id'], unique=True)
    op.create_index(op.f('ix_audio_audits_id'), 'audio_audits', ['id'], unique=False)
    
    # Create audio_processing_steps table
    op.create_table('audio_processing_steps',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('audit_id', sa.String(), nullable=False),
        sa.Column('step_name', sa.String(), nullable=False),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('input_data', sa.Text(), nullable=True),
        sa.Column('output_data', sa.Text(), nullable=True),
        sa.Column('metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audio_processing_steps_id'), 'audio_processing_steps', ['id'], unique=False)
    
    # Create compliance_results table
    op.create_table('compliance_results',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('audit_id', sa.String(), nullable=False),
        sa.Column('compliance_type', sa.String(), nullable=False),
        sa.Column('risk_score', sa.Float(), nullable=False),
        sa.Column('risk_level', sa.String(), nullable=False),
        sa.Column('violations', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('recommendations', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_compliance_results_id'), 'compliance_results', ['id'], unique=False)
    
    # Create pii_detections table
    op.create_table('pii_detections',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('audit_id', sa.String(), nullable=False),
        sa.Column('pii_type', sa.String(), nullable=False),
        sa.Column('original_text', sa.Text(), nullable=False),
        sa.Column('redacted_text', sa.Text(), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=False),
        sa.Column('position_start', sa.Integer(), nullable=False),
        sa.Column('position_end', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_pii_detections_id'), 'pii_detections', ['id'], unique=False)

def downgrade():
    op.drop_index(op.f('ix_pii_detections_id'), table_name='pii_detections')
    op.drop_table('pii_detections')
    
    op.drop_index(op.f('ix_compliance_results_id'), table_name='compliance_results')
    op.drop_table('compliance_results')
    
    op.drop_index(op.f('ix_audio_processing_steps_id'), table_name='audio_processing_steps')
    op.drop_table('audio_processing_steps')
    
    op.drop_index(op.f('ix_audio_audits_id'), table_name='audio_audits')
    op.drop_index(op.f('ix_audio_audits_audit_id'), table_name='audio_audits')
    op.drop_table('audio_audits')
