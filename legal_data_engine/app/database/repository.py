import json
import hashlib
from sqlalchemy.orm import Session

from app.database.models import (
    Country,
    Document,
    DocumentVersion,
    Jurisdiction,
    Authority,
    Section,
    SectionVersion
)

# ==========================================================
# COUNTRY
# ==========================================================

def get_country_by_name(db: Session, name: str):
    return db.query(Country).filter(Country.name == name).first()


def create_country(db: Session, name: str, iso_code: str):
    country = Country(name=name, iso_code=iso_code)
    db.add(country)
    db.commit()
    db.refresh(country)
    return country


def get_or_create_country(db: Session, name: str, iso_code: str):
    existing = get_country_by_name(db, name)
    if existing:
        return existing
    return create_country(db, name, iso_code)


# ==========================================================
# DOCUMENT
# ==========================================================

def get_document_by_title(db, authority_id, title):
    return (
        db.query(Document)
        .filter(
            Document.authority_id == authority_id,
            Document.title == title
        )
        .first()
    )


def create_document(db, authority_id, title, document_type=None, enacted_date=None):
    document = Document(
        authority_id=authority_id,
        title=title,
        document_type=document_type,
        enacted_date=enacted_date
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def get_or_create_document(db, authority_id, title, document_type=None, enacted_date=None):
    existing = get_document_by_title(db, authority_id, title)
    if existing:
        return existing
    return create_document(db, authority_id, title, document_type, enacted_date)


# ==========================================================
# DOCUMENT VERSION (FIXED HASHING)
# ==========================================================

def compute_structured_hash(structured_sections: list) -> str:
    """
    Safe deterministic hashing of structured sections.
    Ensures consistent ordering and avoids type errors.
    """

    normalized = []

    for sec in structured_sections:
        normalized.append({
            "section_id": sec.get("section_id"),
            "section_path": sec.get("section_path"),
            "title": sec.get("title"),
            "content": sec.get("content")
        })

    # Sort by section_path to ensure deterministic hash
    normalized = sorted(
        normalized,
        key=lambda x: x.get("section_path") or []
    )

    serialized = json.dumps(normalized, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def get_latest_document_version(db, document_id):
    return (
        db.query(DocumentVersion)
        .filter(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.version_number.desc())
        .first()
    )


def create_document_version(db, document_id, structured_sections: list):
    latest = get_latest_document_version(db, document_id)

    new_hash = compute_structured_hash(structured_sections)

    if latest and latest.content_hash == new_hash:
        print("No document-level change detected.")
        return latest, False

    version_number = (latest.version_number + 1) if latest else 1

    new_version = DocumentVersion(
        document_id=document_id,
        version_number=version_number,
        content_hash=new_hash
    )

    db.add(new_version)
    db.commit()
    db.refresh(new_version)

    print(f"Created new document version: v{version_number}")
    return new_version, True


# ==========================================================
# JURISDICTION / AUTHORITY
# ==========================================================

def get_or_create_jurisdiction(db, country_id, name, level):
    existing = (
        db.query(Jurisdiction)
        .filter(
            Jurisdiction.country_id == country_id,
            Jurisdiction.name == name
        )
        .first()
    )

    if existing:
        return existing

    jurisdiction = Jurisdiction(
        country_id=country_id,
        name=name,
        level=level
    )
    db.add(jurisdiction)
    db.commit()
    db.refresh(jurisdiction)
    return jurisdiction


def get_or_create_authority(db, jurisdiction_id, name, source_url=None):
    existing = (
        db.query(Authority)
        .filter(
            Authority.jurisdiction_id == jurisdiction_id,
            Authority.name == name
        )
        .first()
    )

    if existing:
        return existing

    authority = Authority(
        jurisdiction_id=jurisdiction_id,
        name=name,
        source_url=source_url
    )
    db.add(authority)
    db.commit()
    db.refresh(authority)
    return authority


# ==========================================================
# SECTION
# ==========================================================

def get_or_create_section(db, document_id, section_id_raw, section_path, display_label=None):
    existing = (
        db.query(Section)
        .filter(
            Section.document_id == document_id,
            Section.section_path == section_path
        )
        .first()
    )

    if existing:
        return existing

    section = Section(
        document_id=document_id,
        section_id_raw=section_id_raw,
        display_label=display_label,
        section_path=section_path
    )

    db.add(section)
    db.commit()
    db.refresh(section)
    return section


def get_latest_section_version(db, section_id):
    return (
        db.query(SectionVersion)
        .filter(SectionVersion.section_id == section_id)
        .order_by(SectionVersion.id.desc())
        .first()
    )


def create_section_version_if_changed(db, section_id, document_version_id, title, content):
    new_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

    latest = get_latest_section_version(db, section_id)

    if latest and latest.content_hash == new_hash:
        return latest

    section_version = SectionVersion(
        section_id=section_id,
        document_version_id=document_version_id,
        title=title,
        content=content,
        content_hash=new_hash
    )

    db.add(section_version)
    db.commit()
    db.refresh(section_version)
    return section_version


# ==========================================================
# INGEST DOCUMENT WITH SECTIONS
# ==========================================================

def ingest_document_with_sections(
    db,
    authority_id,
    title,
    document_type,
    structured_sections
):
    document = get_or_create_document(
        db,
        authority_id=authority_id,
        title=title,
        document_type=document_type
    )

    document_version, is_new = create_document_version(
        db,
        document.id,
        structured_sections
    )

    if not is_new:
        print("Skipping section ingestion (no document change).")
        return document_version

    for section_data in structured_sections:
        section = get_or_create_section(
            db,
            document_id=document.id,
            section_id_raw=section_data.get("section_id"),
            section_path=section_data.get("section_path"),
            display_label=section_data.get("title")
        )

        create_section_version_if_changed(
            db,
            section_id=section.id,
            document_version_id=document_version.id,
            title=section_data.get("title"),
            content=section_data.get("content")
        )

    return document_version