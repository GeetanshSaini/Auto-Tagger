"""Schema.org JSON-LD for search engines."""


def json_ld(title: str, tags: list[str]):
    return {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": title[:110],
        "keywords": tags,
        "about": [{"@type": "Thing", "name": t} for t in tags[:5]],
    }
