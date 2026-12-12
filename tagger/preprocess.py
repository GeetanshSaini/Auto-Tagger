"""Turn raw HTML / Markdown blog posts into clean text, keeping headings separate."""
import re
from dataclasses import dataclass

import markdown
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# publishing noise words added on top of the standard English stopwords
NOISE = {"share", "subscribe", "comment", "comments", "click", "read", "written", "post", "blog", "article",
         "tutorial", "guide", "learn", "use", "using", "used", "new", "way", "make", "makes", "need", "like",
         "easy", "simple", "basics", "introduction", "explained", "beginner", "beginners", "help", "helps", "better", "good"}
STOPWORDS = frozenset(ENGLISH_STOP_WORDS | NOISE)


@dataclass
class Document:
    title: str
    headings: str
    body: str

    @property
    def text(self) -> str:
        return "\n".join(p for p in (self.title, self.headings, self.body) if p)

    @property
    def weighted_text(self) -> str:
        """Structural weighting: title counts 3x, headings 2x."""
        return "\n".join([self.title] * 3 + [self.headings] * 2 + [self.body]).strip()


def parse(content: str, title: str = "") -> Document:
    content = re.sub(r"```.*?```", " ", content or "", flags=re.S)  # fenced code
    soup = BeautifulSoup(markdown.markdown(content), "html.parser")  # HTML passes through
    for tag in soup(["script", "style", "pre", "code", "nav", "footer"]):
        tag.decompose()
    headings = []
    for tag in soup(["h1", "h2", "h3"]):
        headings.append(tag.get_text(" ", strip=True))
        tag.decompose()
    body = soup.get_text("\n")
    body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(r"[ \t]+", " ", body)
    body = re.sub(r"\n\s*\n+", "\n", body).strip()
    return Document(title.strip(), ". ".join(headings), body)
