# Trinity Hymnal Companion

The Trinity Hymnal, original 1961 edition, for a congregation to follow on
their own phones. It installs from a link, and once installed it works with
no signal at all, which is the point: the sanctuary is exactly where mobile
data tends to fail.

729 hymns. Tunes for every one of them. No account, no sign-up, no tracking,
no cost to run.

---

## Part one: installing it on a phone

This is the part to print on a card and hand out. The app is not in the App
Store or on Google Play, and it does not need to be. It installs straight
from the web address in about twenty seconds.

### iPhone and iPad

1. Open the link **in Safari**. This does not work from Chrome on an iPhone.
2. Tap the **Share** button at the bottom of the screen, the square with an
   arrow pointing up.
3. Scroll down the list and tap **Add to Home Screen**.
4. Tap **Add** in the top right.

The icon appears on the home screen like any other app.

### Android

1. Open the link in **Chrome**.
2. A bar usually appears at the bottom offering to install. Tap it.
3. If no bar appears, tap the **three dots** at the top right and choose
   **Install app**, or **Add to Home Screen**.

### On a computer

Open the link in any browser. It works as an ordinary web page. In Chrome or
Edge there is usually an install icon at the right-hand end of the address
bar if you want it in the applications list.

### Worth telling people

- **Open it once at home, while connected.** That first visit is when the
  hymns are stored on the phone. After that it opens without signal.
- **Open the installed icon, not a bookmark.** The installed version fills
  the screen with no address bar, which matters on a small phone.
- A QR code pointed at the address saves older members from typing. It
  removes the step where most people give up.

---

## Part two: what the app does

**Enter a hymn number.** The opening screen after Home is a large keypad,
because on a Sunday the whole task is usually "hymn four hundred and two".
The title appears as the number is typed, so a wrong digit is caught before
opening anything.

**Search the words.** Any line of any verse, including choruses. Useful when
someone remembers a phrase but not the number.

**Browse.** All 729 hymns by number, or alphabetically by first line.

**Save.** Keeps a short list for the day's service.

**Text size.** On the hymn screen itself rather than buried in settings,
adjustable from 16 to 34 point, and remembered.

**Keep screen on.** Stops the phone dimming mid-verse.

**Play the tune.** For learning a hymn that is unfamiliar. It plays all the
verses through, so it runs about three minutes.

**Show notes.** The music for the hymn, treble and bass staves, drawn from
its tune, with the words between the staves as in the hymnal and a heading
naming who wrote the words and the music. Tap it again for the words alone.
Every hymn has music; 694 have their words set between the staves, and the
rest show the verses below the music.

**About the hymn.** Under the title: the tune and meter, the scripture it
comes from, who wrote the words and the music, and its tempo in beats a
minute, the same speed the tune plays at.

**Present.** Puts the words on the whole screen, one stanza to a slide, for a
projector or a shared screen. The button is at the top right of a hymn
whenever the screen is wider than it is tall: a computer, or a phone or
tablet turned sideways. The first slide is the hymn's number and title, and
the first stanza follows. A refrain has its own slide after each verse. The
last slide is always the Amen, which appears only here and not on the hymn
screen. The lettering is made as large as the screen allows, and the screen
stays on.

| To | On a computer or clicker | On a touch screen |
| --- | --- | --- |
| Go forward | Right arrow, Page Down, Space, or click | Tap, or swipe left |
| Go back | Left arrow, Page Up, or click the left edge | Tap the left edge, or swipe right |
| Finish | Escape | Tap, then the cross at the bottom right |

An iPhone does not let a web page hide Safari's own bars, so present from the
installed app there, not from a Safari tab. On Android, a phone that already
had the app may take a few days to start turning sideways, because Android
refreshes installed apps on its own schedule; reinstalling does it at once.

**Dark mode.** Follows the phone's own setting, for when the lights go down.

---

## Part three: putting it online

The app is a folder of files. Any static host will serve it. These
instructions use GitHub Pages because it is free, it supports HTTPS, and it
takes a custom domain.

HTTPS is not optional. Offline support does not work without it.

### Steps

1. Create a **public repository** on GitHub.
2. Copy everything in this folder into it, keeping the folder structure.
3. In the repository, open **Settings**, then **Pages**, and set the source
   to the **main** branch.
4. Wait a minute, then open the address GitHub shows you.

### Getting the files in without the command line

Install **GitHub Desktop**, free for Windows and Mac. Clone the repository
once and it becomes an ordinary folder on your computer. Drop files in, type
a short note, click a button, and the change is live in about a minute.

The GitHub website also lets you drag files into a folder in the browser, but
it caps at 100 files per batch, and there are 761 tune files.

### A custom domain

Add it under Settings then Pages, point the domain's DNS at GitHub using the
records in their documentation, then tick **Enforce HTTPS** once the
certificate is issued. A `.org` reads right for a church.

### Limits

GitHub Pages allows a site of up to 1 GB and about 100 GB of traffic a month.
This app is roughly 90 MB including every tune and all the sheet music, so
neither is close. A phone only downloads the music for hymns it opens.

---

## Part four: settings

Open `index.html` and find `var CONFIG` near the top of the script.

| Setting | What it does |
| --- | --- |
| `logo` | Path to the church logo, for example `icons/logo.svg`. Leave empty and the app uses its own drawn mark. |
| `audio` | Already set up for the `tunes` folder. Nothing to change. |
| `scans` | The sheet music, in the `notes` folder. Nothing to change; see "Sheet music" below. |

Replace the files in `icons/` with the church logo when you have one. Keep
the same names and sizes. The maskable icon needs its artwork inside the
middle 60 percent, because Android crops the corners into a circle.

---

## Part five: how it works

**Offline.** A service worker stores the app and all the hymn text on the
phone at first visit. After that it opens from the phone's own storage.
Tunes are not stored up front, since that would be 7 MB nobody asked for.
Each tune is kept once someone plays it.

**Tunes.** The files are MIDI, which stores notes rather than sound, so all
761 come to 7 MB. Browsers cannot play MIDI on their own, so the app reads
the file and plays the notes itself using the browser's audio engine. No
player library, no soundfont to host, and the files keep the names the OPC
gave them. It sounds like a plain organ, which is what it is for.

Notes are scheduled a few seconds ahead rather than all at once, so a long
hymn does not stall an older phone when playback starts.

**Choruses.** The source prints a chorus once, unlabelled, straight after
verse one. Left alone, that makes the chorus look like verse two and pushes
the real verse two to three. 85 hymns now show the chorus separately, under
a Refrain heading, repeated after each verse. Hymn 218 carries a note
instead, because its repeat is in the singing rather than the printed text.

`chorus-check.txt` records what was decided for which hymn.

**Search.** Runs over all 16,367 lines in about 20 milliseconds, so it feels
instant while typing.

---

## Part six: changing things later

Edit, commit, and the change is live in about a minute. Phones that already
installed the app pick it up the next time they are opened with a
connection.

**When you change `index.html`, bump `VERSION` in `sw.js`** from `v1` to
`v2`, and so on. Without that, installed phones keep serving the old copy
from their own cache and your correction never arrives.

**Then add a note to the top of `changes.json`** with the same version, so
people are told what changed:

```json
[
 {
  "version": "v6",
  "date": "2026-11-01",
  "notes": [
   "Hymn 100 has its chorus shown separately.",
   "Bigger buttons on the keypad."
  ]
 },
 ...the older entries stay below...
]
```

Write the notes for the congregation, a line each. A phone that is open
when the new version arrives shows them with a **Refresh now** button; one
that updated while closed, or where someone chose **Later**, shows them as
"What's new" the next time it opens. Each phone is told once. A version with
no entry still offers the refresh, with a general line instead of notes.

Hymns you add or correct in `extra-hymns.json` need neither step. Phones
pick them up on their own and say "Hymn 582 was added or corrected".

To change how a chorus is handled, edit `refrains.py` in the build tooling:
add the hymn number to `CONFIRMED_BLOCK2` to separate its chorus, or to
`NOT_A_CHORUS` to leave it numbered, then rerun the build.

---

## Adding a hymn, or correcting one

The 729 hymns from the printed book are built into `index.html`. Anything you
add lives in a separate file, `extra-hymns.json`, so your additions are never
lost when the app itself is rebuilt.

An entry whose number is already in use **replaces** that hymn. So the same
file both adds new hymns and corrects existing ones.

### The easy way

Open `editor.html` on the site, or from the folder on your computer. Fill in
the number, paste the verses with a blank line between each, paste the chorus
separately if there is one, and press Add. When you are done, press Download
and put the file in the repository beside `index.html`.

To change something later, open the editor, press **Load an existing file**,
pick your current `extra-hymns.json`, edit, and download it again.

### The file, if you prefer to type it

```json
[
  {
    "n": 731,
    "t": "First line as it should appear in the list",
    "tune": "Nettleton",
    "meter": "8.7.8.7 Double",
    "src": "Psalm 23",
    "v": [
      ["First line of verse one,", "second line of verse one."],
      ["First line of verse two,", "second line of verse two."]
    ],
    "refrain": ["First line of the chorus,", "second line of the chorus."],
    "note": "Shown under the tune name, for anything the printed text does not say."
  }
]
```

Only `n` and `v` are required. Leave `t` out and the first line of verse one
is used. Leave `refrain` out for a hymn without a chorus. Enter the chorus
once; the app repeats it after every verse and labels it, so it is never
numbered as a verse.

### It goes live on its own

`extra-hymns.json` is the one file fetched fresh whenever there is a
connection, so added hymns appear without bumping `VERSION` in `sw.js`. The
last copy is kept on the phone for when there is no signal.

If the file is missing or malformed the app ignores it and carries on with
the 729 built-in hymns, so a typo can never leave the congregation without a
hymnal.

### Before you add anything

Check who owns the words. The 1961 Trinity Hymnal texts are public domain,
which is why they could be included here. Hymns written since then usually
are not. If a hymn is still under copyright, you need permission from the
copyright holder or a licence such as CCLI before putting it on a public web
page. That responsibility sits with the church, not with the app.

---

## Sheet music

The music in `notes/` is made from the tunes by the tools in
`tools/notation`; its README says how. After changing anything there:

```
.venv/bin/python tools/notation/build.py
.venv/bin/python tools/notation/export.py
```

then bump `VERSION` in `sw.js` and add a line to `changes.json`, as for any
release. The words are placed by machine, from where the book prints each
syllable. Most land as printed; where one is a note out, mark the hymn in
`tools/notation/overrides.json` once it is checked or corrected, as its
README describes.

---

## Part seven: what is not included, and why

**Hymn 27 is deliberately absent.** Unlike the rest of the 1961 edition,
which is public domain, its text is still under an active copyright held by
its publisher. The build script refuses to run if it is added back.

**The scanned pages from the printed hymnal are not included.** The hymn
texts are public domain, but the typesetting and layout of the book belong
to Great Commission Publications. The sheet music in the app is drawn
fresh from the OPC's tunes instead; the scanned book is used only on the
computer that builds it, to check the music and read where the words go,
and none of it is published.

**Check the edition.** This app follows the original 1961 numbering, which
runs to 730. If your congregation's books are a different edition, the
numbers will not match. The home screen names the edition on purpose, so a
mismatch is visible rather than quietly misleading.

---

## Part eight: files

```
index.html              the app, including all 729 hymns
manifest.webmanifest    makes it installable, sets the icon and launch screen
sw.js                   offline support
icons/                  the logo and app icons, made from the church logo
tunes/                  761 MIDI tunes from the OPC
notes/                  the sheet music, one drawing per hymn, and notes.json
tools/notation/         turns the tunes into the sheet music
extra-hymns.json        hymns you have added or corrected
changes.json            what changed in each version, shown to people when it arrives
editor.html             a form that builds extra-hymns.json for you
chorus-check.txt        what was decided about each hymn's chorus
README.md               this file
```

---

## Part nine: if something goes wrong

**The app does not install on an iPhone.** It has to be Safari. Chrome on
iOS does not offer Add to Home Screen.

**A correction is not showing up.** `VERSION` in `sw.js` was probably not
bumped. Change it, commit, and reopen the app with a connection.

**It does not work offline.** Check that the site is served over HTTPS and
that it has been opened at least once with a connection.

**A tune will not play.** Confirm the file exists in `tunes/` with the name
the app expects, `Th1_` plus the three digit hymn number, for example
`Th1_087.mid`.

**A hymn looks wrong.** Report the number. Nearly everything is a one line
change in the data.

---

## Credits

Hymn texts and tunes are published freely by the Orthodox Presbyterian
Church at opc.org. The texts of the 1961 edition are public domain.

This app is not produced by, endorsed by, or affiliated with Great Commission
Publications or the Orthodox Presbyterian Church.

Typefaces are Source Serif 4 and Libre Franklin, both openly licensed.
