from parsel import Selector
import re


MIN_CONTENT_LENGTH = 30


# ==========================================================
# Utilities
# ==========================================================

def clean_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def contains_subsections(text: str) -> bool:
    return bool(re.search(r"\(\d+\)", text))


def is_valid_content(text: str) -> bool:
    if not text:
        return False
    if len(text.strip()) < MIN_CONTENT_LENGTH:
        return False
    if not contains_subsections(text):
        return False
    return True


# ==========================================================
# SECTION PAGE EXTRACTOR (STRICT)
# Works ONLY for /section/X pages
# ==========================================================

def extract_legislation_section(selector: Selector):

    snippet = selector.xpath("//div[@id='viewLegSnippet']")
    if not snippet:
        return None

    paragraphs = snippet.xpath(
        ".//p[contains(@class,'LegP2Container')]"
    )

    if not paragraphs:
        return None

    # Heading
    heading_parts = snippet.xpath(
        ".//h3[contains(@class,'LegClearFix')]//text()"
    ).getall()

    heading = clean_text(" ".join(heading_parts))

    match = re.match(r"(\d+)", heading)
    section_number = match.group(1) if match else "1"

    subsections = []

    for p in paragraphs:

        number = clean_text(
            p.xpath(".//span[contains(@class,'LegP2No')]/text()").get()
        )

        text_parts = p.xpath(
            ".//span[contains(@class,'LegP2Text')]//text()"
        ).getall()

        text = clean_text(" ".join(text_parts))

        if number and text:
            subsections.append({
                "number": number,
                "text": text
            })

    if not subsections:
        return None

    return {
        "section_id": section_number,
        "title": heading,
        "subsections": subsections
    }


# ==========================================================
# GENERIC FALLBACK (ONLY for NON legislation sites)
# ==========================================================

def extract_generic_sections(selector: Selector):

    # Remove non-content nodes
    for bad in selector.xpath("//script | //style | //nav | //footer | //aside"):
        parent = bad.root.getparent()
        if parent is not None:
            parent.remove(bad.root)

    sections = []
    current_section = None
    section_counter = 0

    elements = selector.xpath("//h1 | //h2 | //h3 | //p")

    for element in elements:

        text = clean_text(element.xpath("string()").get())
        if not text:
            continue

        # Detect numeric heading
        if re.match(r"^\d+", text):

            if current_section and is_valid_content(current_section["content"]):
                sections.append(current_section)

            section_counter += 1
            current_section = {
                "section_id": str(section_counter),
                "section_path": [section_counter],
                "title": text,
                "content": ""
            }

        elif current_section:
            current_section["content"] += text + "\n"

    if current_section and is_valid_content(current_section["content"]):
        sections.append(current_section)

    return sections


# ==========================================================
# MAIN ENTRY POINT
# ==========================================================

def extract_sections_from_html(html: str):

    selector = Selector(text=html)
    selector.remove_namespaces()

    # STRICT: If viewLegSnippet exists → ONLY run section extractor.
    # Never allow fallback for legislation section pages.
    if selector.xpath("//div[@id='viewLegSnippet']"):
        return extract_legislation_section(selector)

    # Only use fallback for non-legislation sites
    return extract_generic_sections(selector)