import hashlib
import io
import re
import uuid
from datetime import date
from urllib.parse import urlparse

from pypdf import PdfReader
from pypdf.errors import PdfReadError
from sqlalchemy.orm import Session

from app.ai.embeddings import cosine_similarity
from app.ai.gemini_client import generate_embedding
from app.models.content_chunk import ContentChunk
from app.models.content_source import ContentSource
from app.utils.exceptions import NotFoundError, ValidationError

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 200
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 160


def extract_text(filename: str, content_type: str, data: bytes) -> str:
    suffix = filename.rsplit(".", 1)[-1].casefold() if "." in filename else ""
    if suffix == "pdf" and content_type == "application/pdf":
        if not data.startswith(b"%PDF-"):
            raise ValidationError("The uploaded file is not a valid PDF.")
        try:
            reader = PdfReader(io.BytesIO(data), strict=True)
            if len(reader.pages) > MAX_PDF_PAGES:
                raise ValidationError(f"PDFs are limited to {MAX_PDF_PAGES} pages.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except (PdfReadError, ValueError, OSError) as exc:
            raise ValidationError("The PDF could not be read.") from exc
    elif suffix in {"txt", "md"} and content_type in {"text/plain", "text/markdown"}:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValidationError("Text files must use UTF-8 encoding.") from exc
    else:
        raise ValidationError("Only PDF, UTF-8 TXT, and Markdown files are supported.")

    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        raise ValidationError("No readable text was found in the uploaded document.")
    return text


def split_text(text: str) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - CHUNK_OVERLAP, start + 1)
    return chunks


def _validate_source_url(url: str | None, is_verified: bool) -> None:
    if not url:
        if is_verified:
            raise ValidationError("A source URL is required before marking content verified.")
        return
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValidationError("Source URLs must use HTTPS.")
    if is_verified:
        hostname = (parsed.hostname or "").casefold()
        official_domain = (
            hostname == "gov.in"
            or hostname.endswith(".gov.in")
            or hostname == "nic.in"
            or hostname.endswith(".nic.in")
        )
        if not official_domain:
            raise ValidationError("Verified sources must use a .gov.in or .nic.in domain.")


def ingest_source(
    db: Session,
    *,
    filename: str,
    mime_type: str,
    data: bytes,
    content_type: str,
    title: str,
    issuing_authority: str | None,
    official_url: str | None,
    publication_date: date | None,
    source_language: str,
    is_verified: bool,
    verified_by: str,
) -> tuple[ContentSource, int]:
    if not title.strip():
        raise ValidationError("A source title is required.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValidationError(f"Uploads are limited to {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.")
    if content_type not in {"scheme", "notice", "policy", "rights"}:
        raise ValidationError("Content type must be scheme, notice, policy, or rights.")
    if source_language not in {"en", "hi", "te"}:
        raise ValidationError("Source language must be en, hi, or te.")
    if is_verified and not issuing_authority:
        raise ValidationError("An issuing authority is required for verified content.")
    if is_verified and publication_date is None:
        raise ValidationError("A publication date is required for verified content.")
    _validate_source_url(official_url, is_verified)

    text = extract_text(filename, mime_type, data)
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    chunks = split_text(text)

    existing = None
    if official_url:
        existing = (
            db.query(ContentSource)
            .filter(
                ContentSource.official_url == official_url,
                ContentSource.title == title,
                ContentSource.content_type == content_type,
            )
            .first()
        )
    if existing and existing.content_hash == content_hash:
        existing.issuing_authority = issuing_authority
        existing.publication_date = publication_date
        existing.source_language = source_language
        existing.is_verified = is_verified
        existing.verified_by = verified_by if is_verified else None
        db.commit()
        return existing, db.query(ContentChunk).filter(ContentChunk.source_id == existing.id).count()

    embeddings = [generate_embedding(chunk) for chunk in chunks]
    source = existing or ContentSource(title=title, content_type=content_type, content_hash=content_hash, content_text=text)
    source.title = title
    source.content_type = content_type
    source.issuing_authority = issuing_authority
    source.official_url = official_url
    source.publication_date = publication_date
    source.source_language = source_language
    source.filename = filename[:255]
    source.content_text = text
    source.content_hash = content_hash
    source.is_verified = is_verified
    source.verified_by = verified_by if is_verified else None
    db.add(source)
    db.flush()

    if existing:
        db.query(ContentChunk).filter(ContentChunk.source_id == source.id).delete(synchronize_session=False)
    db.add_all(
        ContentChunk(source_id=source.id, chunk_index=index, content=chunk, embedding=embeddings[index])
        for index, chunk in enumerate(chunks)
    )
    db.commit()
    db.refresh(source)
    return source, len(chunks)


def source_response(source: ContentSource, excerpt: str | None = None) -> dict:
    return {
        "id": str(source.id),
        "content_type": source.content_type,
        "title": source.title,
        "issuing_authority": source.issuing_authority,
        "official_url": source.official_url,
        "publication_date": source.publication_date,
        "source_language": source.source_language,
        "is_verified": source.is_verified,
        "verified_by": source.verified_by,
        "excerpt": excerpt,
    }


def search_sources(
    db: Session,
    *,
    query: str | None = None,
    content_type: str | None = None,
    limit: int = 20,
) -> list[ContentSource]:
    statement = db.query(ContentSource)
    if content_type:
        statement = statement.filter(ContentSource.content_type == content_type)
    if query:
        pattern = f"%{query}%"
        statement = statement.filter(
            ContentSource.title.ilike(pattern)
            | ContentSource.content_text.ilike(pattern)
            | ContentSource.issuing_authority.ilike(pattern)
        )
    return statement.order_by(ContentSource.publication_date.desc().nullslast(), ContentSource.created_at.desc()).limit(limit).all()


def explain_source(db: Session, source_id: str, language: str, mode: str) -> tuple[ContentSource, str, bool]:
    from app.ai.simplifier import simplify_text

    try:
        parsed_id = uuid.UUID(source_id)
    except ValueError as exc:
        raise NotFoundError("Source document not found.") from exc
    source = db.query(ContentSource).filter(ContentSource.id == parsed_id).first()
    if source is None:
        raise NotFoundError("Source document not found.")
    max_chars = 12000
    truncated = len(source.content_text) > max_chars
    text = simplify_text(source.content_text[:max_chars], language=language, mode=mode)
    return source, text, truncated


def retrieve_chunks(db: Session, query: str, limit: int = 5) -> list[tuple[ContentSource, str]]:
    query_embedding = generate_embedding(query)
    statement = (
        db.query(ContentChunk, ContentSource)
        .join(ContentSource, ContentSource.id == ContentChunk.source_id)
        .filter(ContentChunk.embedding.isnot(None))
    )
    if hasattr(ContentChunk.embedding.type, "cosine_distance"):
        statement = statement.order_by(ContentChunk.embedding.cosine_distance(query_embedding)).limit(limit * 3)
    rows = statement.all()
    ranked = []
    for chunk, source in rows:
        embedding = chunk.embedding
        if embedding is None:
            continue
        score = cosine_similarity(query_embedding, list(embedding))
        ranked.append((score, source, chunk.content))
    ranked.sort(key=lambda result: (-result[0], not result[1].is_verified))
    return [(source, text) for _, source, text in ranked[:limit]]
