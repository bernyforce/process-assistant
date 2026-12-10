"""Outils communs de documentation : Markdown vers HTML à 5 thèmes (win98, winxp, macos, linuxmint, void), retour en haut."""
import html
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
D = R / "docs"

THEMES = [("win98", "98"), ("winxp", "XP"), ("macos", "Mac"), ("linuxmint", "Mint"), ("void", "Void")]
CSS = """
:root,[data-theme=macos]{--bg:#f5f5f7;--fg:#1d1d1f;--card:#fff;--ac:#0058b8;--bd:#d2d2d7;--f:-apple-system,sans-serif;--lk:#0058b8}
[data-theme=win98]{--bg:#008080;--fg:#000;--card:#c0c0c0;--ac:#000080;--bd:#808080;--f:Tahoma,Arial,sans-serif;--lk:#ffffff}
[data-theme=winxp]{--bg:#3a6ea5;--fg:#000;--card:#ece9d8;--ac:#0b58d0;--bd:#7a96df;--f:Tahoma,Verdana,sans-serif;--lk:#ffffff}
[data-theme=linuxmint]{--bg:#e8e8e8;--fg:#2e3436;--card:#fafafa;--ac:#2f6b2f;--bd:#c4c4c4;--f:Ubuntu,sans-serif;--lk:#1d5c1d}
[data-theme=void]{--bg:#0d1117;--fg:#e6edf3;--card:#161b22;--ac:#58a6ff;--bd:#30363d;--f:system-ui,sans-serif;--lk:#79b8ff}
body{background:var(--bg);color:var(--fg);font-family:var(--f);margin:0;padding:1rem;line-height:1.55}
a{color:var(--lk)}main{max-width:62rem;margin:auto}
article{background:var(--card);border:1px solid var(--bd);padding:1rem 1.4rem;margin:.8rem 0;color:var(--fg)}
article a{color:var(--ac)}
pre{background:rgba(127,127,127,.15);padding:.6rem;overflow:auto}code{font-family:ui-monospace,Menlo,monospace}
table{border-collapse:collapse;width:100%;display:block;overflow-x:auto}td,th{border:1px solid var(--bd);padding:.3rem .5rem;text-align:left;vertical-align:top}
.theme-selector{display:flex;gap:.4rem;flex-wrap:wrap}.theme-selector button{font:inherit;padding:.3rem .7rem;cursor:pointer}
.theme-selector button.on{outline:2px solid var(--ac)}
"""
JS = """(function(){var t='macos';try{t=localStorage.getItem('odtheme')||'macos'}catch(e){}
document.documentElement.setAttribute('data-theme',t);
window.setTheme=function(n){document.documentElement.setAttribute('data-theme',n);try{localStorage.setItem('odtheme',n)}catch(e){}
document.querySelectorAll('.theme-selector button').forEach(function(b){b.classList.toggle('on',b.dataset.t===n)})};
document.addEventListener('DOMContentLoaded',function(){setTheme(document.documentElement.getAttribute('data-theme'))});})();"""


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    def lien(m):
        cible = re.sub(r"\.md($|#)", r".html\1", m.group(2))
        return '<a href="' + cible + '">' + m.group(1) + "</a>"
    t = re.sub(r"\[!\[([^\]]*)\]\(([^)]+)\)\]\(([^)]+)\)", r'<a href="\3"><img src="\2" alt="\1"></a>', t)
    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", lien, t)


def md2html(md):
    out, lst, tab, code = [], False, [], None
    def fin():
        nonlocal lst, tab
        if lst:
            out.append("</ul>"); lst = False
        if tab:
            rows = [r for r in tab if not re.match(r"^\|[\s:|-]+\|$", r)]
            h = "".join(f"<th>{inline(c.strip())}</th>" for c in rows[0].strip("|").split("|"))
            b = "".join("<tr>" + "".join(f"<td>{inline(c.strip())}</td>" for c in r.strip("|").split("|")) + "</tr>" for r in rows[1:])
            out.append(f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"); tab = []
    for l in md.splitlines():
        if l.startswith("```"):
            if code is None:
                fin(); code = []
            else:
                out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>"); code = None
            continue
        if code is not None:
            code.append(l); continue
        if l.startswith("|"):
            if lst:
                fin()
            tab.append(l); continue
        fin()
        m = re.match(r"^(#{1,4}) (.*)", l)
        if m:
            out.append(f"<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>")
        elif re.match(r"^(- |\d+\. )", l):
            if not lst:
                out.append("<ul>"); lst = True
            out.append("<li>" + inline(re.sub(r"^(- |\d+\. )", "", l)) + "</li>")
        elif l.strip():
            out.append(f"<p>{inline(l)}</p>")
    fin()
    return "\n".join(out)


def ecrire(chemin, titre, md, ecrire_md=True):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if ecrire_md:
        chemin.write_text(md.strip() + "\n", encoding="utf-8")
    th = "".join(f'<button data-t="{k}" onclick="setTheme(\'{k}\')">{v}</button>' for k, v in THEMES)
    page = (f'<!doctype html><html lang="fr" data-theme="macos"><head><meta charset="utf-8"><title>{html.escape(titre)}</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style><script>{JS}</script></head>'
            f'<body id="top"><main><div class="theme-selector">{th}</div><article>{md2html(md)}</article>'
            f'<p><a href="#top">Retour en haut</a></p></main></body></html>')
    chemin.with_suffix(".html").write_text(page, encoding="utf-8")


