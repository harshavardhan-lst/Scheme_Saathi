"""Add source metadata, extended eligibility profile fields, and indexed documents."""

from alembic import op

revision = "20261119_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute(
        """
        DO $migration$
        BEGIN
            IF to_regclass('public.users') IS NOT NULL THEN
                ALTER TABLE public.users ADD COLUMN IF NOT EXISTS district VARCHAR(100);
                ALTER TABLE public.users ADD COLUMN IF NOT EXISTS family_size INTEGER;
                ALTER TABLE public.users ADD COLUMN IF NOT EXISTS dependents_count INTEGER;
                ALTER TABLE public.users ADD COLUMN IF NOT EXISTS household_type VARCHAR(100);
            END IF;
            IF to_regclass('public.schemes') IS NOT NULL THEN
                ALTER TABLE public.schemes ADD COLUMN IF NOT EXISTS source_title VARCHAR(500);
                ALTER TABLE public.schemes ADD COLUMN IF NOT EXISTS issuing_authority VARCHAR(300);
                ALTER TABLE public.schemes ADD COLUMN IF NOT EXISTS source_url VARCHAR(1000);
                ALTER TABLE public.schemes ADD COLUMN IF NOT EXISTS publication_date DATE;
                ALTER TABLE public.schemes ADD COLUMN IF NOT EXISTS source_language VARCHAR(10);
                ALTER TABLE public.schemes ADD COLUMN IF NOT EXISTS source_verified BOOLEAN NOT NULL DEFAULT FALSE;
            END IF;
            IF to_regclass('public.chat_history') IS NOT NULL THEN
                ALTER TABLE public.chat_history ADD COLUMN IF NOT EXISTS source_refs JSONB NOT NULL DEFAULT '[]'::jsonb;
            END IF;
        END
        $migration$;
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS content_sources (
            id UUID PRIMARY KEY,
            content_type VARCHAR(20) NOT NULL,
            title VARCHAR(500) NOT NULL,
            issuing_authority VARCHAR(300),
            official_url VARCHAR(1000),
            publication_date DATE,
            source_language VARCHAR(10) NOT NULL,
            filename VARCHAR(255),
            content_text TEXT NOT NULL,
            content_hash VARCHAR(64) NOT NULL,
            is_verified BOOLEAN NOT NULL DEFAULT FALSE,
            verified_by VARCHAR(255),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS ix_content_sources_content_type ON content_sources (content_type)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_content_sources_content_hash ON content_sources (content_hash)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_content_sources_is_verified ON content_sources (is_verified)")
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS content_chunks (
            id UUID PRIMARY KEY,
            source_id UUID NOT NULL REFERENCES content_sources(id) ON DELETE CASCADE,
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            embedding vector(768)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS ix_content_chunks_source_id ON content_chunks (source_id)")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS content_chunks")
    op.execute("DROP TABLE IF EXISTS content_sources")
    op.execute(
        """
        DO $migration$
        BEGIN
            IF to_regclass('public.chat_history') IS NOT NULL THEN
                ALTER TABLE public.chat_history DROP COLUMN IF EXISTS source_refs;
            END IF;
            IF to_regclass('public.schemes') IS NOT NULL THEN
                ALTER TABLE public.schemes DROP COLUMN IF EXISTS source_title;
                ALTER TABLE public.schemes DROP COLUMN IF EXISTS issuing_authority;
                ALTER TABLE public.schemes DROP COLUMN IF EXISTS source_url;
                ALTER TABLE public.schemes DROP COLUMN IF EXISTS publication_date;
                ALTER TABLE public.schemes DROP COLUMN IF EXISTS source_language;
                ALTER TABLE public.schemes DROP COLUMN IF EXISTS source_verified;
            END IF;
            IF to_regclass('public.users') IS NOT NULL THEN
                ALTER TABLE public.users DROP COLUMN IF EXISTS district;
                ALTER TABLE public.users DROP COLUMN IF EXISTS family_size;
                ALTER TABLE public.users DROP COLUMN IF EXISTS dependents_count;
                ALTER TABLE public.users DROP COLUMN IF EXISTS household_type;
            END IF;
        END
        $migration$;
        """
    )
