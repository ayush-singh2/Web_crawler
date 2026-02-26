from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    Float,
    ForeignKey,
    TIMESTAMP
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import DATABASE_URL

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# =========================
# Country Model
# =========================
class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    iso_code = Column(String(10))
    created_at = Column(TIMESTAMP)


# =========================
# Jurisdiction Model
# =========================
class Jurisdiction(Base):
    __tablename__ = "jurisdictions"

    id = Column(Integer, primary_key=True, index=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False)
    name = Column(String(255), nullable=False)
    level = Column(String(50))
    created_at = Column(TIMESTAMP)

    country = relationship("Country")


# =========================
# Authority Model
# =========================
class Authority(Base):
    __tablename__ = "authorities"

    id = Column(Integer, primary_key=True, index=True)
    jurisdiction_id = Column(Integer, ForeignKey("jurisdictions.id"), nullable=False)
    name = Column(String(255), nullable=False)
    source_url = Column(Text)
    created_at = Column(TIMESTAMP)

    jurisdiction = relationship("Jurisdiction")
    
from sqlalchemy import Date, Float


# =========================
# Document Model
# =========================
class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    authority_id = Column(Integer, ForeignKey("authorities.id"), nullable=False)
    title = Column(String(500), nullable=False)
    document_type = Column(String(100))
    enacted_date = Column(Date)
    created_at = Column(TIMESTAMP)

    authority = relationship("Authority")


# =========================
# Document Version Model
# =========================
class DocumentVersion(Base):
    __tablename__ = "document_versions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    content_hash = Column(Text, nullable=False)
    effective_from = Column(Date)
    effective_to = Column(Date)
    change_ratio = Column(Float)
    created_at = Column(TIMESTAMP)

    document = relationship("Document")
    
# =========================
# Section Model
# =========================
class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    section_id_raw = Column(String(100))
    display_label = Column(Text)
    section_path = Column(ARRAY(Integer), nullable=False)
    created_at = Column(TIMESTAMP)

    document = relationship("Document")


# =========================
# Section Version Model
# =========================
class SectionVersion(Base):
    __tablename__ = "section_versions"

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    document_version_id = Column(Integer, ForeignKey("document_versions.id"), nullable=False)
    title = Column(Text)
    content = Column(Text, nullable=False)
    content_hash = Column(Text, nullable=False)
    effective_from = Column(Date)
    effective_to = Column(Date)
    created_at = Column(TIMESTAMP)

    section = relationship("Section")
    document_version = relationship("DocumentVersion")