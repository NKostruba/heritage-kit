# Two branches, one volume and a record across a page break

[Team setup](TEAM.md) · [CSV fields](WORKFLOW.md) · [Evidence checks](METHOD.md)

**Goal** — submit two packets and see why two requests, two readings and three images can all point to a single event. All people, dates, references and excerpts are fictional. No PDF is included. The commands create a practice project and test the handoff offline. The reading exercise below is a simulation.

## 1. Two questions for one source

A 400-page volume records marriages in the fictional village of Medovets in 1908. The Garden branch is looking for a bride. The Mill branch wants to identify a witness. Run the following commands as coordinator from the kit folder. On a shared drive, replace **every** occurrence of BookLab with the same mounted path. Use a new folder.

~~~sh
python kit.py init BookLab
python kit.py --root BookLab branch garden
python kit.py --root BookLab branch mill
~~~

As coordinator, add the following rows. Keep only one copy of each existing header. Use a semicolon delimiter and UTF-8 with BOM. In a real project contributors first propose changes in their own folders for the coordinator to review and merge.

**06_Research/people.csv**

~~~csv
id;name;bio;show
G-P1;Inna Yasnolyst;;no
M-P1;Myron Kruhovii;;no
~~~

**07_Archives/queue.csv**

~~~csv
key;archive_ref;page;url;status;sha256
V8;Practice Archive fonds 8 inventory 2 file 5;;;pending;
~~~

**07_Archives/requests.csv**

~~~csv
id;branch;key;person;place;period;event;reason;target
G-R1;garden;V8;G-P1;Medovets;1908;marriage;family story;check bride and parents
M-R1;mill;V8;M-P1;Medovets;1908;witness;postcard inscription;check witness name and signature
~~~

**06_Research/assignments.csv**

~~~csv
branch;owner;key;scope;status;resume
garden;ana;V8;PDF 197–200;planned;197
mill;rob;V8;PDF 201–204;planned;201
~~~

~~~sh
python kit.py --root BookLab audit
~~~

Expect two people and zero mentions. Neither person has been identified in a record yet. Keep the queue entry pending throughout the exercise. The audit does not check page overlaps or confirm that a queued volume exists.

## 2. Reconciling two keys

Suppose an earlier message refers to “old volume B12” while the shared drive has V8.pdf. Compare the archive, fonds, inventory, file, years, parish, part number, catalogue page and direct URL. Check both storage locations, the queue, requests, fetch.jsonl and branch journals. Check for active transfers.

For **existing** copies, use the actual paths in PowerShell.

~~~powershell
$copies = Get-Item -LiteralPath 'D:/Shelf/B12.pdf','R:/Family/05_Documents/archive-books/V8.pdf'
$copies | Select-Object FullName,Length
$copies | Get-FileHash -Algorithm SHA256
~~~

- Matching sizes and full SHA-256 values indicate identical contents. Verify the archive reference on the title page. Record the alias B12 → V8, both paths, the date and hashes in the journal. Keep both requests under V8. Leave active keys unchanged.
- For different hashes, compare the title, first and last pages, image order and omissions. Record offsets, for example that V8 PDF page 200 matches page 202 in a second scan. Retain the older copy. Two scans of a single entry share one origin.
- If one location is offline, leave the check open. For a genuinely missing volume the coordinator checks access terms, page, direct url and an expected sha256 when available. Only after approval with status approved may the designated downloader run `python kit.py --root BookLab fetch V8 HOST` with the actual approved domain in place of HOST. Skip this command in the exercise.

**Interrupted downloads.** After HTTP 429 look for status 429 in 07_Archives/fetch.jsonl. Wait until retry_at, a Unix timestamp in seconds UTC. A later error entry does not cancel the wait. Avoid duplicate requests. A .part or .partial file is incomplete. Check the process and fetch.lock. Once the process has stopped, the coordinator archives any leftovers with a note and decides whether to restart the download from scratch. There is no automatic resume. Before marking a volume received, manually verify its hash, size, title and first and last images. Track actual reading separately.

## 3. Who owns entry 42?

~~~sh
python kit.py --root BookLab take garden ana
python kit.py --root BookLab take mill rob
~~~

Each contributor runs their own command and writes only in their 03_Families/BRANCH/journal.md. On a live share, take creates .busy for that branch. The coordinator handles overlaps across branches. For synchronized folders, agree on one writer per folder in advance.

Use these fictional excerpts for discussion. PDF page numbers start at one.

| Image | Content |
|---|---|
| 200, folio 96 verso, entry 42, bride | “Инна Яснолистъ” |
| 201, folio 97 recto, continuation of entry 42, witness | “Мир[?]нъ Круговій” |
| 399, index, line 7 | “Яснолистъ … 42” |

Check the header, row boundaries, numbering and the start of the next entry. For this exercise the two pages form one record. With the coordinator’s agreement, readers may consult the adjacent image for context without adding it to their coverage. The reader who owns the first page maintains event **V8-1908-M-096v-42**. The second reader adds a separate witness mention under that same event. An index derived from the entry has its own locator and shares the same origin. If another entry repeats the number, use its own folio in the key.

In real research, record each person and role separately, including witnesses and signatories. Use local ID V8-U1 for the uncertain witness pending comparison with M-P1. Give the actual file path, folio, column and exact wording. In the exercise, put practice notes only in the journals. Do not create mentions pointing to a nonexistent PDF.

## 4. Coverage and conflicting readings

Copy each contributor’s part of this **simulation** into their journal. In real work, record the actual date, reader, method, last row and next position.

| Reader | Every row and column | Partial | Gaps | Next action |
|---|---|---|---|---|
| ana | 197, 200 | 199 brides only | 198 missing image | locate an alternate scan for 198 and finish 199 |
| rob | 201–203 | 399 one index line by separate agreement | 204 failed to open | check 204, revisit 201 |

Of eight assigned pages, five were read in full, one partly and two skipped. Neither the additional index lookup nor a second look at the page break increases the five. Record coverage manually. Compare these conclusions.

- **Overstated.** “Myron does not appear in the 1908 volume.”
- **Supported by the search.** “On PDF pages 202–203 we checked every witness row for Мирон, Миронъ, Круговій and Круговий. No certain match there. Page 201 has a candidate and page 204 was inaccessible. This finding excludes all other pages from its scope.”

**Disagreement.** Ana reads “Миронъ” and Rob reads “Мир[?]нъ”. The coordinator preserves both versions with dates and readers. With an actual scan, add open question V8-HR1 to review.csv linked to the witness mention. Include links to the full image and the enlargement in the journal. An independent reader first examines the word without hints. Even if a human confirms the letter, identity with M-P1 and kinship require separate checks. Never close 👁 automatically.

## 5. Handoff, intake and resumption

Close your editors. Each person submits their own packet. Working alone, take both roles in sequence.

~~~sh
python kit.py --root BookLab submit garden ana
python kit.py --root BookLab submit mill rob
~~~

Each command prints a path and SHA-256. Replace GARDEN_PACKET and MILL_PACKET with the **directory paths** only. Compare each READY file with the checksum received separately. After verification, each contributor releases their branch.

~~~sh
python kit.py --root BookLab verify "GARDEN_PACKET"
python kit.py --root BookLab verify "MILL_PACKET"
python kit.py --root BookLab release garden ana
python kit.py --root BookLab release mill rob
~~~

verify checks packet.json against READY and displays metadata. The coordinator separately confirms authorship, reads the packet, backs up the tables and manually merges accepted rows. Resubmitted packets may include old rows. If an ID has conflicting content, record both versions and why a decision is pending. Preserve concurrent edits. Run `python kit.py --root BookLab audit`. The exercise should still show two people and zero mentions.

**Sample 06_Research/search-log/intake.md entry** after adding the actual UTC time, reviewer, packet IDs and hashes.

> V8 simulation · G-R1, M-R1. Two journals accepted. Full coverage 5/8. Entry 42 spans two pages and counts as one event. Witness reading unresolved. No event data imported. Ana checks another copy of page 198 and Rob checks access to 204. Then revisit the column on 201.

Manually update status and resume in the assignments table. After a disconnect, first check .busy, READY, the intake journal and the last saved row. If submit might have completed, verify the existing packet before retrying. Reject any folder without READY. After release, run take again for your assigned range before resuming.
