"""Put the scores in the app: one drawing per hymn in notes/.

    python tools/notation/build.py
    python tools/notation/export.py

Takes the scores build.py made and draws each as notes/<number>.svg, sized
for a phone; the app scales it to the screen. Each is headed as in the
hymnal: number and title, the scripture, who wrote the words on the left,
the tune, its meter and who wrote the music on the right, and the tempo
over the first bar. notes/notes.json tells the app which hymns have music,
and which of those carry their words between the staves, so the app can
show the verses below the music for the others.
"""
import html, json, os, re, sys
import verovio

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lyrics import app_text

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(ROOT, 'build', 'notation')
NOTES = os.path.join(ROOT, 'notes')


def hymn_of(name):
    """The hymn a tune file is the music for: Th1_014 is hymn 14, and of a
    hymn printed with two tunes, Th1_549f and Th1_549s, the first."""
    m = re.fullmatch(r'(\d{3})(f?)', name)
    return int(m.group(1)) if m else None


def shrink(svg):
    """Drop what a drawing shown as a picture never uses: the ids of every
    element, kept only where something refers to them, and data attributes."""
    styles = ''.join(re.findall(r'<style[^>]*>(.*?)</style>', svg, re.S))
    used = (set(re.findall(r'href="#([^"]+)"', svg)) | set(re.findall(r'url\(#([^)]+)\)', svg))
            | set(re.findall(r'#([A-Za-z][\w-]*)[\s,{.]', styles)))
    svg = re.sub(r'\sid="([^"]*)"', lambda m: m.group(0) if m.group(1) in used else '', svg)
    svg = re.sub(r'\sdata-[a-z-]+="[^"]*"', '', svg)
    return re.sub(r'>\s+<', '><', svg)


def tempo(svg):
    """Draw the note in the tempo mark ("\u2669 = 108") as plain shapes.
    Verovio writes it as a character of its music font and embeds the whole
    font, 58 KB, in every drawing for that one note."""
    m = re.search(r'<g class="tempo"><text x="(\d+)" y="(\d+)"[^>]*>(.*?)</text></g>', svg)
    if not m:
        return svg
    x, y = int(m.group(1)), int(m.group(2))
    glyph = re.search(r'font-family="Leipzig"[^>]*>([^<]*)<', m.group(3))
    size = re.search(r'<tspan font-size="(\d+)px">', m.group(3))
    if not glyph or not size:
        return svg
    rest = ''.join(re.findall(r'<tspan font-size="\d+px">([^<]*)</tspan>', m.group(3)))
    fs = int(size.group(1))
    kind = {'\ueca3': 'half', '\ueca5': 'quarter', '\ueca7': 'eighth'}.get(glyph.group(1), 'quarter')
    # Sized to the numbers beside it: a head as tall as a small letter, a
    # stem a little above the capitals.
    cx, cy, rx, ry = x + 0.22 * fs, y - 0.14 * fs, 0.21 * fs, 0.145 * fs
    sx, top = cx + rx * 0.9, cy - 0.85 * fs
    head = (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" transform="rotate(-20 {cx:.0f} {cy:.0f})"'
            + (f' fill="none" stroke="#000" stroke-width="{0.055 * fs:.0f}"' if kind == 'half' else '') + ' />')
    stem = f'<path d="M{sx:.0f} {cy - 0.03 * fs:.0f} L{sx:.0f} {top:.0f}" stroke="#000" stroke-width="{0.045 * fs:.0f}" />'
    flag = (f'<path d="M{sx:.0f} {top:.0f} q{0.06 * fs:.0f} {0.3 * fs:.0f} {0.3 * fs:.0f} {0.5 * fs:.0f}" fill="none" stroke="#000" '
            f'stroke-width="{0.07 * fs:.0f}" />' if kind == 'eighth' else '')
    words = f'<text x="{sx + (0.35 if kind == "eighth" else 0.08) * fs:.0f}" y="{y}" font-size="{fs}px">{rest}</text>'
    svg = svg.replace(m.group(0), f'<g class="tempo">{head}{stem}{flag}{words}</g>', 1)
    # The font is used for nothing else.
    return re.sub(r'<style type="text/css">@font-face.*?</style>', '', svg, flags=re.S)


def wrap(text, width):
    """Lines of at most `width` characters, broken between words."""
    lines, cur = [], ''
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    return lines


def head(svg, hymn, credits):
    """Put the hymnal's heading over the music, inside the drawing, so it
    scales with it. Returns the drawing with its view grown upward."""
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    W, H = float(m.group(1)), float(m.group(2))
    big, small = W * 0.036, W * 0.026        # title, and everything else
    pad = W * 0.03
    cw = lambda size: size * 0.46            # a serif letter, roughly
    rows = []                                # (text, x, anchor, size, style)
    y = pad
    def line(text, x, anchor, size, style, at):
        rows.append((text, x, anchor, size, style, at))
    title = f"{hymn['n']}. {hymn.get('t', '')}".strip()
    for t in wrap(title, int((W - 2 * pad) / cw(big))):
        y += big * 1.15; line(t, W / 2, 'middle', big, 'font-weight:bold', y)
    if hymn.get('src'):
        y += small * 1.5; line(hymn['src'], W / 2, 'middle', small, 'font-style:italic', y)
    left = list(credits.get('words', []))
    right = [' '.join(x for x in (hymn.get('tune', '').upper(), hymn.get('meter', '')) if x)] if hymn.get('tune') else []
    right += credits.get('music', [])
    # Each side takes the room the other leaves, wrapping only past it.
    room = int((W - 2 * pad) / cw(small)) - 4
    lw, rw = max(map(len, left), default=0), max(map(len, right), default=0)
    if lw + rw > room:
        rw = min(rw, max(room // 2, room - lw))
        lw = room - rw
    L = [t for x in left for t in wrap(x, lw)]
    R = [t for x in right for t in wrap(x, rw)]
    top = y + small * 0.6
    for i, t in enumerate(L):
        line(t, pad, 'start', small, '', top + small * 1.3 * (i + 1))
    for i, t in enumerate(R):
        line(t, W - pad, 'end', small, 'letter-spacing:0.02em' if i == 0 and hymn.get('tune') else '', top + small * 1.3 * (i + 1))
    y = top + small * 1.3 * max(len(L), len(R)) + pad
    text = ''.join(f'<text x="{x:.1f}" y="{yy:.1f}" text-anchor="{a}" font-size="{size:.1f}" style="{st}">{html.escape(t)}</text>'
                   for t, x, a, size, st, yy in rows)
    # Laid out from the top of the heading; the music starts at 0, below it.
    group = f'<g font-family="Times New Roman, Times, serif" fill="#000" transform="translate(0 {-y:.1f})">{text}</g>'
    svg = svg.replace(m.group(0), f'viewBox="0 {-y:.1f} {W} {H + y:.1f}"', 1)
    # The heading goes just inside the outer <svg>, before the music.
    at = svg.index('>', svg.index('<svg')) + 1
    return svg[:at] + group + svg[at:]


def main():
    report = json.load(open(os.path.join(BUILD, 'report.json')))
    tk = verovio.toolkit()
    tk.setOptions({'pageWidth': 1100, 'pageHeight': 60000, 'scale': 40, 'adjustPageHeight': True,
                   'header': 'none', 'footer': 'none', 'breaks': 'auto', 'lyricSize': 3.6, 'lyricWordSpace': 3.0,
                   'pageMarginLeft': 30, 'pageMarginRight': 30, 'pageMarginTop': 20, 'pageMarginBottom': 20,
                   'svgViewBox': True, 'svgRemoveXlink': True})
    os.makedirs(NOTES, exist_ok=True)
    have, words, skipped = [], [], []
    about = {}
    hymns = app_text()
    try:
        credits = {int(k): v for k, v in json.load(open(os.path.join(HERE, 'hymn-credits.json'))).items() if not k.startswith('_')}
    except FileNotFoundError:
        credits = {}
    for name in sorted(report):
        n, r = hymn_of(name), report[name]
        # The app plays Th1_077.mid over Th1_077f.mid when both exist, so
        # the music shown must be that one too.
        if n is None or (name.endswith('f') and name[:-1] in report):
            continue
        if 'error' in r:
            skipped.append(n)
            continue
        tk.loadFile(os.path.join(BUILD, name + '.musicxml'))
        svg = tempo(shrink(tk.renderToSVG(1)))
        if n in hymns:
            svg = head(svg, hymns[n], credits.get(n, {}))
        open(os.path.join(NOTES, f'{n:03d}.svg'), 'w').write(svg)
        have.append(n)
        # What the app lists beside the hymn: who wrote it, and its speed.
        c = credits.get(n, {})
        about[n] = {k: v for k, v in (('words', c.get('words')), ('music', c.get('music')),
                                      ('bpm', r.get('bpm')), ('beat', r.get('beat'))) if v}
        if '<g class="verse"' in svg or 'class="syl"' in svg:
            words.append(n)
    # A drawing left from an earlier export for a hymn now held back goes.
    for f in os.listdir(NOTES):
        m = re.fullmatch(r'(\d{3})\.svg', f)
        if m and int(m.group(1)) not in have:
            os.remove(os.path.join(NOTES, f))
    json.dump({'have': sorted(have), 'words': sorted(words), 'about': {str(n): about[n] for n in sorted(about)}},
              open(os.path.join(NOTES, 'notes.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    size = sum(os.path.getsize(os.path.join(NOTES, f)) for f in os.listdir(NOTES))
    unchecked = sum(1 for name, r in report.items() if hymn_of(name) in have and r.get('check'))
    print(f'{len(have)} hymns with music, {len(words)} with their words between the staves; '
          f'{unchecked} of them not yet confirmed by the words; {len(set(skipped))} failed; {size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
