
from datetime import datetime, timezone

import aiofiles
import feedparser


async def load_url():
    async with aiofiles.open("url.txt", mode="r") as f:
        contents = await f.read()
    return contents.splitlines()


# Pridat custom url
async def load_all(url="all"):
    urls = await load_url()
    if url != "all":
        urls = [url]
    feeds = []
    for a in urls:
        if (a[0] == '/' and a[1] == '/'):
            continue
        d = feedparser.parse(a)
        feeds.append(d)
    articles = []
    for feed in feeds:
        for entry in feed.entries:
            published = entry.get("published_parsed")

            if published:
                published_date = datetime(*published[:6], tzinfo=timezone.utc)
            else:
                published_date = datetime.min.replace(tzinfo=timezone.utc)

            articles.append(
                {
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "description": entry.get("description", ""),
                    "published": entry.get("published", ""),
                    "published_date": published_date,
                    "id": entry.get("id", ""),
                }
            )

    articles.sort(key=lambda x: x["published_date"], reverse=True)

    return articles[:20]
