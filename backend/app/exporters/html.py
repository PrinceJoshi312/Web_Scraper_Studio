import html
from pathlib import Path
from typing import List

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class HTMLExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        selected_set = set(selected_ids) if selected_ids else None

        body_parts = []
        body_parts.append(f"<h1>{html.escape(document.page.title or 'Extracted Web Content')}</h1>")
        if document.page.url:
            body_parts.append(f'<p class="meta">Source: <a href="{document.page.url}" target="_blank">{html.escape(document.page.url)}</a></p>')
        body_parts.append("<hr>")

        item_map = {}
        all_categories = [
            document.content.headings,
            document.content.paragraphs,
            document.content.lists,
            document.content.tables,
            document.content.images,
            document.content.videos,
            document.content.audio,
            document.content.links,
            document.content.files,
            document.content.code_blocks,
            document.content.quotes,
            document.content.embeds,
        ]
        for cat in all_categories:
            for item in cat:
                item_map[item.id] = item

        for item_id, item in item_map.items():
            if selected_set and item_id not in selected_set:
                continue

            if item.type == "heading":
                lvl = min(max(item.level, 1), 6)
                body_parts.append(f"<h{lvl}>{html.escape(item.text)}</h{lvl}>")

            elif item.type == "paragraph":
                body_parts.append(f"<p>{html.escape(item.text)}</p>")

            elif item.type == "list":
                tag = "ol" if item.list_type == "ordered" else "ul"
                items_html = "".join([f"<li>{html.escape(b)}</li>" for b in item.items])
                body_parts.append(f"<{tag}>{items_html}</{tag}>")

            elif item.type == "table":
                if item.title:
                    body_parts.append(f"<h3>{html.escape(item.title)}</h3>")

                t_html = ['<div class="table-container"><table>']
                if item.headers:
                    t_html.append("<thead><tr>")
                    for h in item.headers:
                        t_html.append(f"<th>{html.escape(h)}</th>")
                    t_html.append("</tr></thead>")

                t_html.append("<tbody>")
                for row in item.data:
                    t_html.append("<tr>")
                    for cell in row:
                        t_html.append(f"<td>{html.escape(str(cell))}</td>")
                    t_html.append("</tr>")
                t_html.append("tbody></table></div>")
                body_parts.append("".join(t_html))

            elif item.type == "image":
                alt = html.escape(item.alt or "")
                body_parts.append(f'<figure><img src="{item.src}" alt="{alt}">')
                if item.caption:
                    body_parts.append(f'<figcaption>{html.escape(item.caption)}</figcaption>')
                body_parts.append('</figure>')

            elif item.type == "quote":
                body_parts.append(f'<blockquote><p>"{html.escape(item.text)}"</p>')
                if item.author:
                    body_parts.append(f'<cite>— {html.escape(item.author)}</cite>')
                body_parts.append('</blockquote>')

            elif item.type == "code_block":
                body_parts.append(f'<pre><code>{html.escape(item.code)}</code></pre>')

        full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(document.page.title or 'Export')}</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.6;
      color: #1e293b;
      max-width: 900px;
      margin: 0 auto;
      padding: 2rem 1rem;
      background: #f8fafc;
    }}
    .meta {{ color: #64748b; font-size: 0.9rem; }}
    h1, h2, h3, h4 {{ color: #0f172a; margin-top: 1.5em; }}
    p {{ margin-bottom: 1em; }}
    .table-container {{ overflow-x: auto; margin: 1.5em 0; }}
    table {{ width: 100%; border-collapse: collapse; background: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
    th, td {{ padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid #e2e8f0; }}
    th {{ background: #1e293b; color: #ffffff; font-weight: 600; }}
    tr:nth-child(even) {{ background: #f1f5f9; }}
    blockquote {{ border-left: 4px solid #3b82f6; margin: 1.5em 0; padding: 0.5em 1rem; background: #eff6ff; border-radius: 0 4px 4px 0; }}
    pre {{ background: #0f172a; color: #f8fafc; padding: 1rem; border-radius: 6px; overflow-x: auto; }}
    figure {{ margin: 1.5em 0; text-align: center; }}
    img {{ max-width: 100%; height: auto; border-radius: 6px; }}
    figcaption {{ font-size: 0.85rem; color: #64748b; margin-top: 0.5rem; }}
  </style>
</head>
<body>
  {"".join(body_parts)}
</body>
</html>"""

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(full_html)

        return output_path
