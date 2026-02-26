from app.database.models import SessionLocal
from app.database.repository import (
    get_or_create_country,
    get_or_create_jurisdiction,
    get_or_create_authority,
    ingest_document_with_sections
)


def test_full_ingestion():
    db = SessionLocal()

    try:
        print("Starting ingestion...")

        country = get_or_create_country(db, "United States", "US")

        jurisdiction = get_or_create_jurisdiction(
            db,
            country.id,
            "Washington",
            "state"
        )

        authority = get_or_create_authority(
            db,
            jurisdiction.id,
            "Washington Human Rights Commission",
            "https://example.com"
        )

        structured_sections = [
            {
                "section_id": "1",
                "section_path": [1],
                "title": "Right to Equality",
                "content": "All persons are equal before the law."
            },
            {
                "section_id": "2",
                "section_path": [2],
                "title": "Right to Freedom",
                "content": "Every person has the right to freedom."
            }
        ]

        version = ingest_document_with_sections(
            db,
            authority_id=authority.id,
            title="Human Rights Act",
            document_type="act",
            structured_sections=structured_sections
        )

        print("Ingestion complete. Version:", version.version_number)

    except Exception as e:
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    test_full_ingestion()