import re
from urllib.parse import urlparse

from markdownify import markdownify as md


def html_to_markdown(html):
    return md(html or "", heading_style="ATX", strip=["span", "div"]).strip()


def markdown_to_gemini(text):
    if not text:
        return ""

    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)

    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1 (\2)", text)

    text = re.sub(r"(\*\*|__)(.*?)\1", r"\2", text)
    text = re.sub(r"(\*|_)(.*?)\1", r"\2", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def parse(articles):
    output = ["# RSS Feed", ""]

    for article in articles:
        title = article.get("title", "Untitled")
        link = article.get("link", "")
        date = article.get("published", "")
        description = article.get("description", "")

        description = html_to_markdown(description)
        description = markdown_to_gemini(description)

        output.append(f"## {title}")
        output.append("")

        if link:
            output.append(f"=> {link}")

        if description:
            output.append("")
            output.append(description)
        if date:
            output.append("")
            output.append(date)

        points = article.get("points")
        hn_link = article.get("hn_link")

        if points is not None:
            output.append("")
            output.append(f"{points} points on Hacker News")

        if hn_link:
            output.append("")
            output.append(f"=> {hn_link}")

        output.append("")
        output.append("---")
        output.append("")

    return "\n".join(output).strip() + "\n"


def url_is_http(url):
    try:
        result = urlparse(url)
        return result.scheme in ("http", "https") and bool(result.netloc)
    except ValueError:
        return False
