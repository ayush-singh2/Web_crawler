# Legal Ingestion Engine

![Python](https://img.shields.io/badge/python-3.12-blue)
![Status](https://img.shields.io/badge/status-active-success)
![License](https://img.shields.io/badge/license-MIT-green)

Structured legal document ingestion pipeline for legislation data.

---

## Overview

Legal Ingestion Engine converts legislation sources into structured, normalized, and version-controlled datasets.

It transforms raw legal content into machine-readable formats ready for:

- Search indexing  
- Legal analytics  
- AI processing  
- API distribution  
- Change tracking  

---

## What It Does

- Extracts structured sections from legislation  
- Supports HTML / JSON / RDF sources  
- Normalizes content into a consistent schema  
- Prevents duplicate ingestion  
- Stores documents with version tracking  
- Exports machine-readable JSON  
- Designed for multi-country expansion  

Currently tested with:

- 🇬🇧 legislation.gov.uk  

---

## Example Output

```json
{
  "section_id": "1",
  "section_path": [1],
  "title": "1 Riot.",
  "content": "Full legal text..."
}
```

---

## Architecture

1. **Source Detection**  
   Identifies structured endpoints such as `/data.html`, `/data.rdf`, etc.

2. **Extraction Layer**  
   Parses sections into a normalized schema.

3. **Validation Layer**  
   Ensures structural integrity of extracted content.

4. **Persistence Layer**  
   Stores documents and sections with version awareness.

5. **Export Layer**  
   Generates normalized JSON for downstream systems.

---

## Tech Stack

- Python 3.12  
- Scrapy  
- PostgreSQL  
- SQLAlchemy  
- Structured HTML parsing  
- Designed for Playwright integration (dynamic content support)

---

## Project Structure

```
scraper_engine/
├── spiders/
├── database/
├── structurer/
├── validator/
├── models/
└── utils/
```

---

## Running Locally

Activate virtual environment:

```bash
source .venv/bin/activate
```

Run ingestion:

```bash
scrapy crawl legal -a url=https://www.legislation.gov.uk/ukpga/1986/64
```

Output file generated:

```
ukpga_1986_64_normalized.json
```

---

## Version Control Logic

If a document has not changed:

```
No document-level change detected.
Skipping section ingestion.
```

This prevents redundant storage and maintains clean update handling.

---

## Roadmap

- Multi-country ingestion support  
- JSON & RDF native ingestion routing  
- Playwright fallback for dynamic sites  
- Amendment diff tracking  
- REST API exposure  
- Search indexing integration  

---

## Status

Phase 1: UK ingestion pipeline operational  
Phase 2: Multi-format expansion in progress  

---

## License

MIT License
