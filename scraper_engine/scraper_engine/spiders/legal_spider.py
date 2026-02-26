import scrapy
import json
from urllib.parse import urlparse, urlunparse

from scrapy.http import HtmlResponse

from app.database.models import SessionLocal
from app.database.repository import (
    get_or_create_country,
    get_or_create_jurisdiction,
    get_or_create_authority,
    ingest_document_with_sections
)

from app.structurer.html_structurer import extract_sections_from_html
from app.validator.legal_validator import is_likely_legal_html


class LegalSpider(scrapy.Spider):
    name = "legal"

    MAX_PAGES = 20
    MAX_DEPTH = 4

    def __init__(self, url=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if not url:
            raise ValueError("Provide URL using -a url=...")

        parsed = urlparse(url)
        parts = parsed.path.strip("/").split("/")

        if len(parts) < 3:
            raise ValueError("Invalid legislation Act URL")

        self.act_prefix = "/" + "/".join(parts[:3])
        self.allowed_domain = parsed.netloc

        # First attempt structured source
        self.start_urls = [
            f"{parsed.scheme}://{parsed.netloc}{self.act_prefix}/data.html",
            f"{parsed.scheme}://{parsed.netloc}{self.act_prefix}"
        ]

        self.visited = set()
        self.page_count = 0

        self.section_map = {}
        self.act_metadata = {}
        self.structured_success = False

        self.logger.info(f"Act boundary set to: {self.act_prefix}")

    # ------------------------------------------------
    # Canonicalization
    # ------------------------------------------------
    def canonicalize_url(self, url):
        parsed = urlparse(url)
        clean_path = parsed.path.rstrip("/")
        return urlunparse((parsed.scheme, parsed.netloc, clean_path, "", "", ""))

    def is_same_act(self, url):
        parsed = urlparse(url)
        return parsed.path.startswith(self.act_prefix)

    # ------------------------------------------------
    # PARSE
    # ------------------------------------------------
    def parse(self, response):

        if not isinstance(response, HtmlResponse):
            return

        canonical = self.canonicalize_url(response.url)

        if canonical in self.visited:
            return

        self.visited.add(canonical)
        self.page_count += 1

        self.logger.info(f"Crawling: {canonical}")

        try:
            if not is_likely_legal_html(response.text):
                return

            sections = extract_sections_from_html(response.text)

            print("URL:", response.url)
            print("Sections extracted:", len(sections) if sections else 0)

            if sections:
              # Ensure sections are dicts
              if isinstance(sections, list):
                sections = [s for s in sections if isinstance(s, dict)]
              else:
               sections = []

              if sections:
                 self.process_sections(response, sections)

                 if "data.html" in response.url:
                  self.structured_success = True
                 return
  
        except Exception as e:
            self.logger.error(f"Extraction error: {e}")

        # If structured failed, crawl deeper
        if not self.structured_success:
            depth = response.meta.get("depth", 0)
            if depth >= self.MAX_DEPTH:
                return

            for href in response.css("a::attr(href)").getall():
                absolute = response.urljoin(href)

                if not absolute.startswith("http"):
                    continue

                if urlparse(absolute).netloc != self.allowed_domain:
                    continue

                if not self.is_same_act(absolute):
                    continue

                yield scrapy.Request(
                    absolute,
                    callback=self.parse,
                    meta={"depth": depth + 1}
                )

    # ------------------------------------------------
    # PROCESS SECTIONS
    # ------------------------------------------------
    def process_sections(self, response, sections):

        page_title = response.xpath("//title/text()").get()
        clean_title = page_title.strip() if page_title else "Unknown Act"

        if not self.act_metadata:
            self.act_metadata = {
                "title": clean_title,
                "url": response.url,
                "jurisdiction": "United Kingdom",
                "act_prefix": self.act_prefix
            }

        db = SessionLocal()

        try:
            country = get_or_create_country(db, "United Kingdom", "UK")

            jurisdiction = get_or_create_jurisdiction(
                db,
                country.id,
                "National",
                "federal"
            )

            authority = get_or_create_authority(
                db,
                jurisdiction.id,
                "Legislation Authority",
                self.act_prefix
            )

            ingest_document_with_sections(
                db,
                authority_id=authority.id,
                title=self.act_metadata["title"],
                document_type="law",
                structured_sections=sections
            )

            self.logger.info("DB ingestion successful.")

        except Exception as e:
            self.logger.error(f"DB ingestion error: {e}")

        finally:
            db.close()

        # Accumulate for JSON export
        for sec in sections:
            sid = sec.get("section_id")
            if not sid:
                continue
            self.section_map[sid] = sec

    # ------------------------------------------------
    # EXPORT JSON
    # ------------------------------------------------
    def closed(self, reason):

        if not self.section_map:
            self.logger.warning("No structured data collected.")
            return

        output = {
            "act": self.act_metadata,
            "structure": list(self.section_map.values())
        }

        filename = f"{self.act_prefix.strip('/').replace('/', '_')}_normalized.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        self.logger.info(f"Normalized JSON exported to {filename}")
        
    #head -n 40 ukpga_1986_64_normalized.json