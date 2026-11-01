# Sheet music from the tunes

These scripts turn the tune files in `tunes/` into printed-style scores, two
staves with soprano and alto above, tenor and bass below, so the app can
show notes without using the book's scans.

The scores are built in `build/`, which is not committed; `export.py` puts
them in `notes/`, where the app finds them.

## Setting up

Python 3.11 or later, then:

```
python3 -m venv .venv
.venv/bin/pip install -r tools/notation/requirements.txt
```

## Making the scores

```
.venv/bin/python tools/notation/build.py          every tune
.venv/bin/python tools/notation/build.py 14 100   just those hymns
```

Each tune becomes `build/notation/<number>.musicxml`, and
`build/notation/report.json` says how each one went: the pickup and where it
came from, how many fermatas were found, and whether the hymn needs checking.

## What the converter has to undo

The OPC files were made by scanning the printed hymnal and then played back
with a little human timing. They hold the right notes, but:

| In the file | What the converter does |
| --- | --- |
| Every verse is played, with a silence between | Keeps the first verse, and the Amen from the last |
| One silent beat before the music | Drops it |
| Every note a little late, later after each breath | Follows the lateness as it grows, and snaps what is left to the beat |
| A fermata played as extra beats | Takes the beats back out and prints a fermata |
| A bar split across a line break, read as two short bars | Joins them |
| A pickup written as a short first bar, or not at all | Uses it when written; otherwise asks the book (see below) |
| The Amen played slowly | Writes it as even chords from the next barline |
| Two parts on the same note, struck as one key twice | Pairs each release with the right note |

The tune files have no words. Those come from the book, below.

## Where the first barline goes

Most of what can go wrong comes down to the pickup: put the first barline in
the wrong place and every bar after it is wrong too. About 280 tunes say
where it is. For the rest, the book does:
`book-facts.json` records, for each hymn, how many syllables of verse 1
come before its first barline in print, and the tune says how many beats
those notes take. The music alone is used only when the book could not be
read, and a hymn is marked for checking when the two disagree.

Checked against the tunes that do say, the book and the music agreeing was
right 97 times in 100. Where they disagreed the book was right about three
times in four, and the hymn is marked for checking.

`book-facts.json` is made once, from the scanned book:

```
.venv/bin/python tools/notation/bookfacts.py "/path/to/Trinity Hymnal.pdf"
```

It holds only those counts, so a build needs no scans.

## The words between the staves

As in the hymnal, each verse runs between the treble and bass staves, a
syllable under each note, with the chorus under its own music.

```
.venv/bin/python tools/notation/lyrics.py "/path/to/Trinity Hymnal.pdf" 1 14 677
.venv/bin/python tools/notation/build.py 1 14 677
```

`lyrics.py` reads each hymn's printed page: where each word breaks into
syllables, and where each syllable sits. The spelling always comes from the
app's own text, so a misread letter never reaches the score; a word the
reading missed is split by dictionary and fitted between its neighbours.
What it reads goes to `build/notation/lyrics/`, and `build.py` uses it
wherever it is there.

Every hymn is read: words are set between the staves for 694. The rest
are hymns whose page could not be found in the book, or whose staves could
not be made out; they keep the verses below the music in the app.

A verse the reading missed takes its places from the verse read best,
syllable by syllable, since the verses share the music. A word one verse
leaves whole is split the way another verse prints it ("a-bove"), and a
verse still a syllable short has its one-letter openings split ("a-way").

The placing is by machine and not every hymn has been checked. Comparing
samples with the book, most match it word for word; the faults seen are a
syllable a note out in one verse, and the odd tune whose bars differ from
the book's (434, whose file is in 8/4). `report.json` gives, for each hymn,
how closely the words fit the bars the book prints (`same bar`), which is
the place to start checking. Hymns checked by eye are marked
`"words": true` in `overrides.json`; one whose words are wrong can keep its
music without them, `"words": false`, and shows the verses below instead.
Known faults: a chorus that starts part way through a line of music (441),
some syllables a note early after a dotted rhythm (13), a bar early in a
long line (78); all three are set to `"words": false`.

## Putting the music in the app

```
.venv/bin/python tools/notation/export.py
```

Draws each score as `notes/<number>.svg`, sized for a phone, with the
hymnal's heading over it: number and title, the scripture, who wrote the
words on the left, the tune, meter and composer on the right, and the
tempo over the first bar. It writes `notes/notes.json` too: which hymns
have music, which carry their words, and for each its writers and tempo,
which the app lists under the hymn's title.

## Who wrote each hymn

```
.venv/bin/python tools/notation/credits.py "/path/to/Trinity Hymnal.pdf"
.venv/bin/python tools/notation/credits.py --fix
```

Reads the credit lines above each hymn's music into `hymn-credits.json`:
names, dates and sources, which are facts, not the book's typesetting. The
reading confuses some letters and digits, so `credits.py` puts right the
names it misreads (`MISREAD`) and holds lines re-read by eye from the book
(`BY_EYE`). `--fix` applies those to the last reading again, with no scans,
after a correction is added. Years have been checked where the reading
showed doubt; a digit misread as another plausible digit would not show.

## Checking against the book

```
.venv/bin/python tools/notation/review.py --book "/path/to/Trinity Hymnal.pdf"
```

This makes `build/notation/review.html`: each hymn's opening from the
scanned book beside the score made from its tune, the doubtful ones first.
Open it in a browser. Add `--check` for only the doubtful ones, or hymn
numbers for just those.

Reading the book uses macOS's own PDF and text recognition, through the
small Swift programs in `book/`, compiled the first time. The scans and the
crops made from them stay in `build/`: the book's typesetting belongs to its
publisher, so it is for checking only and never goes in the app.

## Correcting a hymn

When a score is wrong, add the hymn to `overrides.json` and build it again:

```json
{
 "14": { "pickup": 2, "notes": "two-beat pickup, checked against the book" }
}
```

`pickup` is in beats; 0 means none. The key is the number in the tune's file
name, `tunes/Th1_014.mid`, without the leading zeros.

## Files

```
midi2score.py     the converter, for one tune
build.py          every tune, with the report
bookfacts.py      reads where each hymn's first barline falls from the book
lyrics.py         reads the words of each verse from the book
credits.py        reads who wrote the words and music from the book
export.py         draws the scores into notes/ for the app
hymn-credits.json what credits.py read, corrected
book-facts.json   what bookfacts.py read
review.py         the page for checking against the book
render.py         a quick SVG of one score, for looking at
overrides.json    hand corrections, and hymns confirmed by eye
book/             Swift helpers that read the scanned book (macOS)
requirements.txt  the Python packages, at the versions used
```
