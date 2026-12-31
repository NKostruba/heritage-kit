# Reading a handwritten table from a scan

The practical test for an agent is whether another reader can find the same row and verify that the date on the left belongs to the name on the right. This guide covers one session between [obtaining a volume](OPERATIONS.md) and [weighing evidence](METHOD.md). All references and excerpts below are fictional. V15.pdf is not included.

## 1. Find the right copy

Check the assigned key, full path, size and SHA-256 against the acquisition log. Work locally on a complete PDF. Verify the title page, parish name, year, section and column headings in the actual section. Within your assigned range, inspect the target image and both adjacent images. Ask the coordinator for context if the adjacent pages are outside your scope.

Write a small image map in the journal. For example, PDF page 17 shows folios 10 verso and 11 recto. Page 18 shows 11 verso and 12 recto. Page 19 repeats page 18 with less cropping. Compare the numbers on the paper, the gutter and stains. Label any folio number inferred from adjacent images as tentative. Record printed pagination separately if present. The one-based PDF position, viewer label, online image number and physical folio with its side may all differ. Recheck offsets after inserts, omissions and duplicates.

**Check the archival end sheet.** Inspect the last images within your scope or ask the coordinator to locate the archivist’s certification sheet at the end of the file. Record its image number, stated folio count, blank sides, gaps and insertions where listed. Compare it with the image map and inspect doubtful areas visually. For example, folios 24 verso and 25 verso look almost identical. The archivist marked only 24 verso as blank. A closer look at 25 verso shows one short entry. Track “reported by archivist”, “verified on image” and “unchecked” separately. Without a certification sheet, ink density alone cannot establish that a page is blank.

## 2. Save an overview and a working strip

For a graphical workflow, open the local PDF in a viewer. Fit the entire page, rotate the **view** until the text and headers are upright and record the direction. Save separate images of the entire spread, column headings and target row with its neighbors. Zoom in the PDF itself before capturing a small detail. Avoid online converters for private scans.

### Reproducible Python option

This standalone recipe was tested on a synthetic PDF with Python 3.13 and PyMuPDF 1.28.2. Installation is optional. If authorized, run `python -m venv .venv` in a private working folder, followed by `.venv/Scripts/python.exe -m pip install PyMuPDF==1.28.2`. On macOS and Linux use `.venv/bin/python` instead of the Windows path. Save the code as `frame.py` in your own working folder outside the public repository.

~~~python
from pathlib import Path
import hashlib, sys
import pymupdf as pdf

_, filename, number, clockwise, folder, *coords = sys.argv
src, n, turn = Path(filename), int(number), int(clockwise)
if turn not in (0, 90, 180, 270):
    raise ValueError("Use 0, 90, 180 or 270")
with src.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
with pdf.open(src) as doc:
    if doc.needs_pass or not 1 <= n <= len(doc):
        raise ValueError("Check access and page number")
    page = doc[n - 1]
    original = page.rotation
    page.set_rotation((original + turn) % 360)
    frame = page.rect
    area = frame
    if coords:
        x0, y0, x1, y1 = map(int, coords)
        if not (0 <= x0 < x1 <= 1000 and 0 <= y0 < y1 <= 1000):
            raise ValueError("Invalid crop")
        area = pdf.Rect(frame.x0 + x0 * frame.width / 1000,
                        frame.y0 + y0 * frame.height / 1000,
                        frame.x0 + x1 * frame.width / 1000,
                        frame.y0 + y1 * frame.height / 1000)
    scale = min(6 if coords else 2, 3600 / max(area.width, area.height))
    image = page.get_pixmap(matrix=pdf.Matrix(scale, scale), clip=area,
                            colorspace=pdf.csRGB, alpha=False, annots=True)
    target = Path(folder)
    target.mkdir(parents=True, exist_ok=True)
    label = "-".join(coords) if coords else "full"
    path = target / f"{src.stem}-p{n:04}-r{turn}-{label}.png"
    with path.open("xb") as f:
        f.write(image.tobytes("png"))
    print(path, digest, original, page.rotation, frame, area, scale, image.width, image.height)
~~~

Substitute your actual paths and page number. Run one command at a time and inspect the output before proceeding.

~~~sh
.venv/Scripts/python.exe frame.py V15.pdf 18 0 proof
.venv/Scripts/python.exe frame.py V15.pdf 18 270 proof
.venv/Scripts/python.exe frame.py V15.pdf 18 270 proof 50 180 950 360
~~~

1. The first command renders the page with its existing PDF rotation. The second adds 270° clockwise in memory only. Use it if the top of the document was on the right. For an already upright page, keep 0 for the crop too.
2. Select the rectangle on the **upright** overview. Start at the top left. The four numbers are the left, top, right and bottom edges in thousandths of the visible width and height. On a 1200 × 1600 image, a rectangle from (60, 288) to (1140, 576) gives 50 180 950 360. Recalculate for other images. Leave a margin so the edges of letters remain visible.
3. Record the command and output in the journal — path, source SHA-256, original and final rotations, visible frame, selected area, scale and PNG dimensions. The longer side is capped at roughly 3600 pixels. The script refuses to overwrite an existing PNG. Choose another folder to repeat the run.
4. In the control test, a 600 × 800 point page with a PDF rotation of 90° and a further 270° produced a 1200 × 1600 overview and a 3240 × 864 strip. For real material, check both images against the PDF. Match two landmarks such as a digit on the left and a kink in a ruling on the right. If they differ, check which side of the spread you selected, rotation and clipped margins. Recalculate coordinates for each scan.

If a PDF boundary hides the edge, compare another available copy. Magnification cannot recover missing strokes. Keep the color PNG and each contrast adjustment separately. Describe the processing. Do not rely on algorithmically generated contours to identify letters.

### Before searching a text layer

Pick a page in the middle of the volume. Compare the image with several lines copied into a text editor. Page separators alone, a scanner preface without book text or Latin gibberish in place of visible Cyrillic can explain a failed search. Log which parts are searchable. For the rest, return to the images or a verified alternative text.

Change the search method for the control. Try a word fragment, another apostrophe and a case-insensitive search. Save this standalone Python standard-library script as `find_text.py` for local UTF-8 text. It builds search variants in memory and prints the text file line number, match type and original line.

~~~python
from pathlib import Path
import re, sys, unicodedata

def fold(text):
    text = unicodedata.normalize("NFC", text)
    return text.translate(str.maketrans("’ʼ", "''")).casefold()

def variants(text):
    yield "plain", fold(text)
    joined = re.sub(r"(?<=[А-Яа-яІіЇїЄєҐґ])C[ \t]+(?=[а-яіїєґ])", "", text)
    if joined != text:
        yield "possible-join", fold(joined)

assert fold("ПʼЯТНИЦЯ") == fold("п’ятниця") == fold("п'ятниця")
assert ("possible-join", "медолуки") in variants("МедоC луки")
source, query = sys.argv[1:]
needle = fold(query.strip())
if not needle:
    raise ValueError("Empty query")
for number, line in enumerate(Path(source).read_text(encoding="utf-8-sig").splitlines(), 1):
    for mode, candidate in variants(line):
        if needle in candidate:
            print(number, mode, line)
            break
~~~

Create a two-line `check.txt` for the test and run the commands.

~~~text
ПʼЯТНИЦЯ
МедоC луки
~~~

~~~sh
python find_text.py check.txt "п’ятниця"
python find_text.py check.txt "Медолуки"
~~~

Expect `1 plain` and `2 possible-join`. The second line contains a Latin C after “Медо”, simulating a misrecognized word break within a single extracted line. Check the image to see if the fragments belong to one word. The script never joins separate lines or columns. Locate the quotation on the image. A search match does not alter the literal transcription.

## 3. Trace the row across the spread

- Copy the main headings and subheadings first. A single “day” heading may span two dates. If the heading appears on another image, record its locator and verify that the form is unchanged.
- Start at the entry number. Follow the top and bottom rulings to the gutter, then work back from the rightmost column. Check the heights of neighboring entries, sentence endings and letters crossing the lines. For a skewed page, extract several strips that overlap by one full column. A straight horizontal guide across a warped scan may land on the wrong entry.
- For a continuation, transcribe the last words of the previous image and the first words of the next. Check for a new number, grammatical continuity and the next entry boundary. If the join is uncertain, keep both fragments with separate locators and an open question. Distinguish an empty field, a ditto mark, a deletion, a later addition and a hidden area.
- Identify separate numbering sequences by sex, section, parish or year. Include series, folio side and visible entry number in the key. Two entries numbered 7 in male and female columns can be separate events. If a number repeats within one sequence, distinguish the entries by row without inventing a new number.

| Source | What to trace before extracting data |
|---|---|
| Births | Follow the appropriate number column to the child’s name and the birth and baptism dates. Use headings to separate parents from godparents. For twins, check both names, numbers and any shared brace. |
| Marriages | Check the date, both spouses’ blocks, ages and marriage order for each. Separate witnesses by side where the form specifies it. Keep banns, permission and ceremony distinct. |
| Deaths | Read the entire phrase “the daughter of … died”. Identify the deceased, named relative, death date and burial date. Check whether age is in years, months or days. |
| Confession lists | Start at the first row of the household. Trace braces, indentation, pronouns such as “his” and the next household boundary. Separate household and individual counters. Take the reason for absence only from the appropriate field. |
| Revision lists | Read the headings on both sides. Match previous and current family numbers, age at the previous enumeration, departure or arrival notes and current age. A departed person may remain in an earlier column. Do not join the two lists by row height alone. |

## 4. Turn one row into an entry card

Here is a compact example for journal.md. In real work, substitute the actual details and link the available files.

~~~text
V15-B-F-11v-7 · 2026-04-06 · AI, first reading · training example
Fictional Grass Archive, fonds T, inventory 1, file 15, Ozerne Pole, births 1886. Scribe unknown.
05_Documents/archive-books/V15.pdf · PDF 18 left, folio 11 verso, female no. 7, third entry from top.
Continuation on folio 12 recto at right. Heading on PDF 17. URL unknown. Duplicate on PDF 19.
Strip proof/V15-p0018-r270-50-180-950-360.png. Add SHA-256 and rendering settings for a real file.
V15-M3 · V15-U3 · child · name field “Мар[?]я”. Candidate readings “Мария” or “Марія”.
Normalized as Mariia, uncertain. Adjacent fields “мая 3” and “5”. Birth on May 3, baptism on May 5 from the headings and shared month. Calendar unknown.
Identity with the target person unresolved. Kinship unassessed. 👁 V15-HR3.
~~~

In mentions.csv enter the exact name, role, quotation and locator under V15-M3. Give each other person and role a separate mention. Without an actual source, keep this fictional example out of the register.

**One form, two readers.** Before reading, agree on the image, numbering series, range and blank form. Give each reader an independent copy without answers. This filled example is for comparison afterward. Log the date, reader and source file for each copy.

| Folio | Series | Row | Exact heading | Inscription | State | Note |
|---|---|---|---|---|---|---|
| 25 verso | female | 7 | Місце | | blank | entire field visible |
| 25 verso | female | 8 | Місце | Лу | illegible | only the beginning is clear |
| 25 verso | female | 9 | Місце | 〃 | ditto | check the preceding row |

Match on the first four fields. For repeated numbers add the position from the top. Give totals a label of their own. If one reader skipped row 8, flag the omission and compare row 9 with row 9. A missing row is different from a blank cell. Normalize after comparison.

## 5. Independent review and resumption

Give another reader the full image, heading and coordinates without the proposed name. Ask them to reconstruct the entry boundaries, read the word and find two examples of the doubtful letter in the same hand. After they reply, show both candidates and compare the duplicate image. Record each attempt, date and reason for disagreement in the journal. Only a human may close V15-HR3 in review.csv after personally checking it. Resolving a letter does not establish identity.

**Sample stopping point.** PDF 17 — headings checked. PDF 18 — third entry and continuation only, uncertain letter V15-HR3. PDF 19 — duplicate checked. Pages read in full 0. Resume at the first entry on PDF 18. After the second, check the transition to the third entry already described. Before resuming, verify SHA-256, the number on the left and the final column. If the scan changed, reconstruct the page map first.
