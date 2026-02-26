def is_likely_csr(html: str) -> bool:
    """
    Detect possible client-side rendered pages.
    Basic heuristic approach.
    """

    if not html:
        return True

    html_lower = html.lower()

    # Common SPA root containers
    if '<div id="root"' in html_lower:
        return True

    if '<div id="app"' in html_lower:
        return True

    # Too many scripts but low visible content
    if html_lower.count("<script") > 10 and len(html) < 5000:
        return True

    return False