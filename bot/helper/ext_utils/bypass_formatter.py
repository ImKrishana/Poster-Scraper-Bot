from html import escape

MAX_LEN = 3900
MAX_MEDIA = 8
STREAM_KINDS = {"stream"}
MAGNET_KINDS = {"magnet"}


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
    # magnet: and other non-http schemes are not valid Telegram link targets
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
    lines = ["", "<b>• Thumbnails / Images / Posters / Logos •</b>"]
    for index, resource in enumerate(media[:MAX_MEDIA], 1):
        url = escape(_resource_url(resource), quote=True)
        lines.append(f'{index}. <a href="{url}">Click Here</a>')
    if len(media) > MAX_MEDIA:
        lines.append(f"<i>+{len(media) - MAX_MEDIA} more</i>")
    return lines


def format_bypass_result(data: dict, url: str) -> str:
    if data.get("success") is False:
        error = _text(data.get("error")) or "Could not resolve this link."
        return f"<b>Error:</b> <code>{escape(error)}</code>"

    payload = data.get("data") if isinstance(data.get("data"), dict) else {}
    title = _text(payload.get("title"))
    items = _items(payload)

    footer = "\n".join(
        ["", "<b>⚜ Original URL</b>", f'<a href="{escape(url, quote=True)}">Click Here</a>']
    )
    media_text = "\n".join(_media_lines(_media(payload)))
    budget = MAX_LEN - len(footer) - len(media_text) - 80

    blocks = []
    used = 0
    hidden = 0
    for index, item in enumerate(items, 1):
        lines = _item_lines(item, title, index)
        size = len("\n".join(lines)) + 2
        if used + size > budget:
            if not blocks:
                # first item alone is too big: keep as many lines as fit
                kept, total = [], 0
                for line in lines:
                    if total + len(line) + 1 > budget:
                        break
                    kept.append(line)
                    total += len(line) + 1
                blocks.append("\n".join(kept))
                hidden += 0
            else:
                hidden = len(items) - index + 1
                break
        else:
            blocks.append("\n".join(lines))
            used += size

    if not blocks:
        blocks.append(f"<b>Name :</b> {escape(title)}" if title else "<code>No links found.</code>")

    text = "\n\n".join(blocks)
    if hidden:
        text += f"\n\n<i>+{hidden} more item(s) not shown (message limit).</i>"
    return text + media_text + footer
