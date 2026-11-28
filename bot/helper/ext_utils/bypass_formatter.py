from html import escape, unescape
from re import compile as re_compile

MAX_LEN = 3800
MAX_ENTITIES = 80
MAX_MEDIA = 8
STREAM_KINDS = {"stream"}
MAGNET_KINDS = {"magnet"}
TAG = re_compile(r"<[a-z]")
STRIP = re_compile(r"<[^>]+>")


def _text(value):
    if value in (None, ""):
        return None
    return str(value).strip() or None


def _display_label(resource):
    label = _text(resource.get("label")) or _text(resource.get("provider")) or "Link"
    quality = _text(resource.get("quality"))
    if quality and quality.casefold() not in label.casefold():
        return f"{label} ({quality})"
    return label


def _resource_url(resource):
    url = resource.get("url")
    return url.strip() if isinstance(url, str) and url.strip() else None


def _unique_resources(resources):
    output = []
    seen = set()
    for resource in resources if isinstance(resources, list) else []:
        if not isinstance(resource, dict):
            continue
        url = _resource_url(resource)
        if not url or url in seen:
            continue
        seen.add(url)
        output.append(resource)
    return output


def _items(payload):
    items = payload.get("items")
    return [i for i in items if isinstance(i, dict)] if isinstance(items, list) else []


def _media(payload):
    media = _unique_resources(payload.get("media"))
    thumb = _text(payload.get("thumbnail"))
    if thumb and thumb.startswith(("http://", "https://")):
        if thumb not in {_resource_url(m) for m in media}:
            media.insert(0, {"kind": "thumbnail", "label": "Thumbnail", "url": thumb})
    return media


def _link_line(resource):
    label = escape(_display_label(resource))
    url = _resource_url(resource)
    if url.startswith(("http://", "https://")):
        return f'• {label} ➙ <a href="{escape(url, quote=True)}">CLICK HERE</a>'
    return f"• {label} ➙ <code>{escape(url)}</code>"


def _item_size(item, resources):
    size = _text(item.get("size"))
    if size:
        return size
    for resource in resources:
        size = _text(resource.get("size"))
        if size:
            return size
    return None


def _item_lines(item, title, index):
    resources = _unique_resources(item.get("resources"))
    name = _text(item.get("name")) or title or f"File {index}"
    lines = [f"<b>Name :</b> {escape(name)}"]

    size = _item_size(item, resources)
    if size:
        lines.append(f"<b>Size :</b> {escape(size)}")

    streams = [r for r in resources if r.get("kind") in STREAM_KINDS]
    magnets = [r for r in resources if r.get("kind") in MAGNET_KINDS]
    downloads = [
        r for r in resources if r.get("kind") not in STREAM_KINDS | MAGNET_KINDS
    ]

    for heading, group in (
        ("• Direct Link •", downloads),
        ("• Magnet •", magnets),
        ("• Watch Online •", streams),
    ):
        if group:
            lines.extend(["", f"<b>{heading}</b>"])
            lines.extend(_link_line(r) for r in group)
    return lines


def _media_lines(media):
    if not media:
        return []
    lines = ["<b>• Thumbnails / Images / Posters / Logos •</b>"]
    for index, resource in enumerate(media[:MAX_MEDIA], 1):
        url = escape(_resource_url(resource), quote=True)
        lines.append(f'{index}. <a href="{url}">Click Here</a>')
    if len(media) > MAX_MEDIA:
        lines.append(f"<i>+{len(media) - MAX_MEDIA} more images</i>")
    return lines


def _ents(text):
    return len(TAG.findall(text))


def _visible(text):
    return len(unescape(STRIP.sub("", text)))


def _pack(blocks):
    pages = []
    current = []
    size = 0
    ents = 0

    def flush():
        nonlocal current, size, ents
        if current:
            pages.append("\n".join(current).strip("\n"))
        current, size, ents = [], 0, 0

    def fits(length, count):
        return size + length <= MAX_LEN and ents + count <= MAX_ENTITIES

    for block in blocks:
        text = "\n".join(block)
        length, count = _visible(text) + 2, _ents(text)
        if length <= MAX_LEN and count <= MAX_ENTITIES:
            if not fits(length, count):
                flush()
            if current:
                current.append("")
            current.extend(block)
            size += length
            ents += count
            continue
        flush()
        for line in block:
            line_len, line_count = _visible(line) + 1, _ents(line)
            if not fits(line_len, line_count):
                flush()
            current.append(line)
            size += line_len
            ents += line_count
    flush()
    return [page for page in pages if page]


def format_bypass_result(data: dict, url: str) -> list[str]:
    if data.get("success") is False:
        error = _text(data.get("error")) or "Could not resolve this link."
        return [f"<b>Error:</b> <code>{escape(error)}</code>"]

    payload = data.get("data") if isinstance(data.get("data"), dict) else {}
    title = _text(payload.get("title"))

    seen_urls = set()
    blocks = []
    for index, item in enumerate(_items(payload), 1):
        original = _unique_resources(item.get("resources"))
        resources = [r for r in original if _resource_url(r) not in seen_urls]
        if original and not resources:
            continue
        seen_urls.update(_resource_url(r) for r in resources)
        blocks.append(_item_lines({**item, "resources": resources}, title, index))

    media = _media_lines(_media(payload))
    if media:
        blocks.append(media)

    if not blocks:
        blocks.append(
            [f"<b>Name :</b> {escape(title)}"] if title else ["<code>No links found.</code>"]
        )

    blocks.append(
        ["<b>⚜ Original URL</b>", f'<a href="{escape(url, quote=True)}">Click Here</a>']
    )

    pages = _pack(blocks)
    if len(pages) > 1:
        total = len(pages)
        pages = [f"<i>Part {i}/{total}</i>\n\n{page}" for i, page in enumerate(pages, 1)]
    return pages
