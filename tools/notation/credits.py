"""Read who wrote each hymn's words and music from the scanned book.

    python tools/notation/credits.py "/path/to/Trinity Hymnal.pdf"
    python tools/notation/credits.py --fix      corrections only, no scans

Each hymn's page names, above the music, the author of the words (and any
translator or source) on the left, and the composer or arranger on the
right. This reads those lines and keeps them in hymn-credits.json beside it,
so a build needs no scans. Names and dates are facts, free to state.

The tune name and meter on the same lines come from the app's own data,
which is checked, so only the people are taken from the print.

What was read goes to build/notation/credits-read.json; the corrections
below are applied to it to give hymn-credits.json. Misread names are put
right by MISREAD, and lines the reading got badly wrong were read again by
eye from the book into BY_EYE.
"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bookfacts import page_map, staves
from lyrics import hymn_image, read_lines

CREDITS = os.path.join(HERE, 'hymn-credits.json')
READ = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'build', 'notation', 'credits-read.json')

# A line that credits someone: it carries a year, or says what kind of
# credit it is.
CREDIT = re.compile(r'\b1[0-9]{3}\b|\b[0-9]{3}\b|^(From|Tr\.|Based|Para|Ver|Arr|Harm|Adapted|Words|Music|Melody|Traditional)', re.I)


def tidy(text):
    """Put back the dash reading loses between two years, and the spacing
    it adds round punctuation."""
    text = re.sub(r'\b(\d{3,4})\s*[-\u2013]?\s+(\d{3,4})\b', '\\1\u2013\\2', text)
    text = re.sub(r'\s+([,.;:])', r'\1', text)
    text = re.sub(r',(?=[A-Za-z])', ', ', text)
    return re.sub(r'\s{2,}', ' ', text).strip()


def credits_of(path):
    """{'words': [...], 'music': [...]} from the lines above the first staff."""
    ink = np.asarray(Image.open(path).convert('L')) < 128
    H = ink.shape[0]
    st = staves(ink)
    if not st:
        return None
    top = st[0][0]
    lines = [l for l in read_lines(path) if l['syllables'] and l['bottom'] * H < top]
    words, music = [], []
    for l in sorted(lines, key=lambda l: l['top']):
        text = tidy(' '.join(s[2] for s in l['syllables']))
        left, right = l['syllables'][0][0], l['syllables'][-1][1]
        # A credit names someone: a number with its tune ("460 (FIRST
        # TUNE)") or dates whose name was read apart are not one.
        if not CREDIT.search(text) or not re.search(r'[A-Za-z]{2}', text) or re.match(r'^\d+\s*\(', text):
            continue
        # The scripture quoted under the heading is centred and names a book
        # and verse; credits sit flush to one side.
        if left > 0.12 and right < 0.9:
            continue
        # The tune name and meter, in capitals, are on the right too.
        if right > 0.85 and re.search(r'\d+\.\s*\d+', text) and text.upper() == text:
            continue
        (words if left < 0.3 else music).append(text)
    return {'words': words, 'music': music}

# Letters the reading confuses, in names that are certain.
MISREAD = {'Asoribed':'Ascribed','Baraby':'Barnby','Baruby':'Barnby','Beajamin':'Benjamin','Camphell':'Campbell','Christiun':'Christian',
'Fraacis':'Francis','Geaangbuch':'Gesangbuch','Gesanghüchlein':'Gesangbüchlein','Gregoriaa':'Gregorian','Heary':'Henry','Hollaad':'Holland',
'Horatiug':'Horatius','Iaaac':'Isaac','Isaaa':'Isaac','Jaae':'Jane','Jaokson':'Jackson','Jobann':'Johann','Jogeph':'Joseph','Joha':'John','Johu':'John',
'Kirkpatriok':'Kirkpatrick','Kobert':'Robert','Latharina':'Katharina','Lowcll':'Lowell','Magon':'Mason','Margh':'Marsh','MoGranahan':'McGranahan',
'MontgomerY':'Montgomery','Nealc':'Neale','Parzphrases':'Paraphrases','Pealter':'Psalter','Poalter':'Psalter','Psulmodia':'Psalmodia','Psulms':'Psalms',
'Purish':'Parish','Soottish':'Scottish','Stookton':'Stockton','Sucred':'Sacred','Thomes':'Thomas','Thontas':'Thomas','phomas':'Thomas','Toplaay':'Toplady',
'Wealey':'Wesley','Wegley':'Wesley','Willeox':'Willcox','Wittonberg':'Wittenberg','aad':'and','oento':'cento','eremiah':'Jeremiah','Calleott':'Callcott',
'Dutoh':'Dutch','Cottitil':'Cotterill','Venaa':'Venua','Gogs':'Goss','hyma':'hymn','TheNew':'The New','Hymnя':'Hymns','PSAIM':'PSALM','Vattendon':'Yattendon',
'Koraulboek':'Koraalboek','Ihe':'The','Att':'Alt','Ir':'Tr'}

BY_EYE = {
 '17': {'words': ['Richard Baxter, 1672, alt.']},
 '67': {'music': ['Heinrich C. Zeuner, 1832']},
 '97': {'music': ['Maurice Greene, 1696–1755']},
 '105': {'music': ['William J. Kirkpatrick, 1838–1921']},
 '111': {'words': ['The Psalter, 1912'], 'music': ['George J. Webb, 1837']},
 '121': {'music': ['Samuel Webbe, 1782']},
 '147': {'words': ['Latin antiphons, 12th century. Latin hymn, 1710', 'Tr. by John Mason Neale, 1851'],
         'music': ['Ancient plain song, 13th century', 'Adapted by Thomas Helmore, 1856']},
 '185': {'music': ['John B. Dykes']},
 '208': {'music': ['David Evans, 1874–1948']},
 '252': {'words': ['Frances R. Havergal, 1872']},
 '257': {'music': ['Gottfried W. Fink, 1842']},
 '259': {'music': ['John B. Dykes, 1875']},
 '311': {'music': ['Sir Joseph Barnby, 1872']},
 '322': {'words': ['Philip Doddridge, 1737; alt. by', 'Thomas Cotterill, 1819, and others']},
 '336': {'words': ['Henry Twells, 1868; st. 1, line 1, alt.']},
 '373': {'words': ['William Williams, 1772; all stanzas alt.']},
 '421': {'words': ['Augustus M. Toplady, 1776', 'St. 4, line 2, alt. by Thomas Cotterill, 1815']},
 '479': {'music': ['Henry J. Gauntlett, 1852']},
 '492': {'music': ['John B. Dykes, 1862']},
 '500': {'music': ['William B. Bradbury, 1864']},
 '518': {'words': ['St. 1–2, Thomas Moore, 1816, alt.', 'St. 3, Thomas Hastings, 1832'], 'music': ['Arr. from Samuel Webbe, 1792']},
 '579': {'words': ['Katharina von Schlegel, b. 1697', 'Tr. by Jane Borthwick, 1855']},
 '584': {'words': ['Christian L. Scheidt, 1742, cento', 'Tr. by H. Breuckner']},
 '594': {'music': ['Albert L. Peace, 1885']},
 '599': {'music': ['Arr. from Chrétien Urhan, 1834,', 'by Edward F. Rimbault, 1867']},
 '603': {'words': ['"F. B. P." in MS. of 16th or 17th century', 'St. 1, line 1 from W. Prid, 1585', 'Alt. by David Dickson, 1583–1663']},
 '620': {'words': ['Henry Scott Holland, 1902']},
 '646': {'music': ['Berthold Tours, 1872']},
 '731': {'words': ['Charles Wesley, 1707–1788', 'St. 3 alt.'], 'music': ['Thomas Campbell, Bouquet, 1825']},
}

REF = r'\b[Pp](?:salm|SALM)\s+\d+:[\d ,\u2013-]+$'


def correct(read, with_source):
    """The credits as read, put right. `with_source` is the hymns whose
    psalm the app already names, so the book's line for it only repeats."""
    def refs(m):
        r = re.sub(r':\s+', ':', m.group(0))
        r = re.sub(r',\s*(?=\d)', ', ', r)
        return re.sub(r'(?<=\d) (?=\d)', '\u2013', r)
    out = {}
    for k, v in read.items():
        if k.startswith('_'):
            out[k] = v
            continue
        nv = {}
        for side in ('words', 'music'):
            keep = []
            for t in v.get(side, []):
                t = re.sub(r"[A-Za-z\u00c0-\u017e\u044f]+", lambda m: MISREAD.get(m.group(0), m.group(0)), t)
                t = t.strip('\u2022\u00ab\u00bb" ')
                t = re.sub(r'([,.])(?=[A-Za-z]{2}|\d)', r'\1 ', t) if re.search(r'[,.][A-Za-z]{2}|b\.\d', t) else t
                # The scripture quoted over the music, which the app shows
                # already: prose ending in a reference, or the reference
                # alone in ordinary case.
                prose = len(re.findall(r'\b(?!and\b|from\b)[a-z]{3,}', t))
                if re.search(REF, t) and (prose >= 2 or re.match(r'^(\.\.\.)?\s*Psalm\s', t)):
                    continue
                if k in with_source and re.match(r'^(From\s+)?PSALMS?\s+\d', t):
                    continue
                # Reading drops the dash in verse ranges: "135:1 7,21" is 1-7, 21.
                keep.append(re.sub(r'\d+:[\d ,]*\d', refs, t))
            nv[side] = keep
        nv.update(BY_EYE.get(k, {}))
        if nv['words'] or nv['music']:
            out[k] = nv
    return out


def save(read):
    from lyrics import app_text
    with_source = {str(n) for n, h in app_text().items() if h.get('src')}
    json.dump(correct(read, with_source), open(CREDITS, 'w'), indent=1, ensure_ascii=False)


def main(pdf):
    starts = page_map(pdf)
    numbers = sorted(n for n in starts if n <= 731)

    def one(n):
        try:
            return n, credits_of(hymn_image(pdf, starts, n))
        except Exception:
            return n, None

    with ThreadPoolExecutor(max_workers=6) as pool:
        got = dict(pool.map(one, numbers))
    out = {'_about': 'Read from the scanned book by credits.py: who wrote the words and the music.'}
    out.update({str(n): c for n, c in sorted(got.items()) if c and (c['words'] or c['music'])})
    os.makedirs(os.path.dirname(READ), exist_ok=True)
    json.dump(out, open(READ, 'w'), indent=1, ensure_ascii=False)
    save(out)
    print(len(out) - 1, 'hymns with credits read')


if __name__ == '__main__':
    if sys.argv[1] == '--fix':
        save(json.load(open(READ)))
    else:
        main(sys.argv[1])
