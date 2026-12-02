from markdownify import markdownify as md


async def parse(articles):
    stri = ""
    for a in articles:
        stri += f"## {a.title}\n => {a.link} \n {markdown_to_gemini(html_to_markdown(a.description))}\n"
    return stri


def markdown_to_gemini(md):
    md = list(md)
    i = 0
    while i < len(md):
        a = md[i]
        if a == "[":
            start_index = i
        if a == "]":
            stri = " "
            j = 0
            while stri == " " and i + j < len(md):
                stri = md[i + j]
                j += 1
                start = i + j
            odkaz = False
            if i + 1 < len(md) and md[i + 1] == "(":
                odkaz = True
            if odkaz:
                found = False
                j = 0
                while not found and i + j < len(md):
                    if md[i + j] == ")":
                        found = True
                        odkaz = md[start : i + j]
                        syntax = f"=> {''.join(odkaz)}"
                        md[start_index : i + j + 1] = list(syntax)
                        i = start_index + len(syntax)
                    j += 1
        i += 1
    return "".join(md)


def html_to_markdown(html):
    return md(html, heading_style="ATX", strip=["span", "div"]).strip()
