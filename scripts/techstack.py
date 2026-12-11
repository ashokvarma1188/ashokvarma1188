"""Builds the animated tech-stack SVGs (assets/techstack-dark.svg, assets/techstack-light.svg).
Icon artwork comes from the open-source devicon package (npm), inlined so GitHub can render it."""
import re, subprocess, tarfile, pathlib, glob

ITEMS = [("JavaScript","javascript"),("Java","java"),("Node.js","nodejs"),("Express.js","express"),("MongoDB","mongodb"),
         ("HTML5","html5"),("CSS3","css3"),("Git","git"),("GitHub","github"),("VS Code","vscode")]
W, H, COLS = 1000, 430, 5
EASE = 'calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"'

def load_icons():
    subprocess.run(["npm", "pack", "devicon@2.18.0", "--silent"], check=True)
    out = {}
    with tarfile.open(glob.glob("devicon-*.tgz")[0]) as t:
        for _, slug in ITEMS:
            s = t.extractfile(f"package/icons/{slug}/{slug}-original.svg").read().decode()
            out[slug] = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", s.strip())
    return out

def icon(svg, slug, i, dark):
    for m in set(re.findall(r'id="([^"]+)"', svg)):
        svg = svg.replace(f'id="{m}"', f'id="i{i}{m}"').replace(f"url(#{m})", f"url(#i{i}{m})").replace(f'href="#{m}"', f'href="#i{i}{m}"')
    if slug == "express":
        svg = svg.replace("<path d=", f'<path fill="{"#f2f2f2" if dark else "#222"}" d=')
    if slug == "github" and dark:
        svg = svg.replace("#181616", "#f2f2f2")
    return svg

def build(icons, dark):
    txt, ring, sh = ("#c9d1d9", "#58a6ff", "#000") if dark else ("#57606a", "#0969da", "#1f2328")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tech stack">', "<defs>"]
    for i in range(len(ITEMS)):
        o.append(f'<filter id="w{i}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.018" numOctaves="2" seed="{i+3}" result="n"><animate attributeName="baseFrequency" dur="{6.5+(i%4)*.9:.1f}s" begin="-{i*.7:.1f}s" values="0.010 0.016;0.016 0.026;0.010 0.016" repeatCount="indefinite" {EASE}/></feTurbulence><feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>')
    o.append(f'<radialGradient id="sh"><stop offset="0" stop-color="{sh}" stop-opacity="{.38 if dark else .22}"/><stop offset="1" stop-color="{sh}" stop-opacity="0"/></radialGradient></defs>')
    for i, (name, slug) in enumerate(ITEMS):
        cx, cy = 1000/COLS*(i%COLS)+100, 40+200*(i//COLS)
        bob, dur, beg, sway = 9+(i%3)*2, 4.6+(i%5)*.55, -i*.83, 2.2+(i%2)*1.2
        o.append(f'<g transform="translate({cx:.0f},{cy})">')
        o.append(f'<ellipse cx="0" cy="138" rx="46" ry="8" fill="url(#sh)"><animate attributeName="rx" values="46;34;46" dur="{dur}s" begin="{beg:.2f}s" repeatCount="indefinite" {EASE}/><animate attributeName="opacity" values="1;.55;1" dur="{dur}s" begin="{beg:.2f}s" repeatCount="indefinite" {EASE}/></ellipse>')
        for k in range(2):
            rb = beg - k*2.4
            o.append(f'<ellipse cx="0" cy="138" rx="20" ry="4" fill="none" stroke="{ring}" stroke-width="1.4" opacity="0"><animate attributeName="rx" values="20;70" dur="4.8s" begin="{rb:.2f}s" repeatCount="indefinite"/><animate attributeName="ry" values="4;12" dur="4.8s" begin="{rb:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.55;0" dur="4.8s" begin="{rb:.2f}s" repeatCount="indefinite"/></ellipse>')
        o.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -{bob};0 0" dur="{dur}s" begin="{beg:.2f}s" repeatCount="indefinite" {EASE}/>')
        o.append(f'<g transform="translate(-48,22)"><g><animateTransform attributeName="transform" type="rotate" values="-{sway} 48 48;{sway} 48 48;-{sway} 48 48" dur="{dur*1.35:.2f}s" begin="{beg:.2f}s" additive="sum" repeatCount="indefinite" {EASE}/>')
        o.append(f'<g transform="scale(.75)" filter="url(#w{i})">{icon(icons[slug], slug, i, dark)}</g></g></g></g>')
        o.append(f'<text y="172" text-anchor="middle" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="15" font-weight="600" fill="{txt}">{name}</text></g>')
    o.append("</svg>")
    return "\n".join(o)

if __name__ == "__main__":
    icons = load_icons()
    out = pathlib.Path("assets"); out.mkdir(exist_ok=True)
    (out/"techstack-dark.svg").write_text(build(icons, True))
    (out/"techstack-light.svg").write_text(build(icons, False))
