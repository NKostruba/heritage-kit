# Two boys named Lev and one entry number

A marriage entry names Lev as the groom. Two boys with his first and last names were born in the village. Even their birth entry numbers match. Which family should you attach to the groom?

This fictional case includes excerpts, draft tables and a separate worked solution. It tests interpretation of supplied text. There is no handwriting to inspect. Do not describe this exercise as reading a manuscript.

## Try it first

Run these commands from the kit folder. They create a **new** Lab folder. Keep the exercise separate from your family workspace. For this exercise, you are the sole coordinator editing central tables in a training copy.

~~~sh
python practice.py start Lab
python kit.py --root Lab audit
~~~

The structural audit passes. The tables still contain errors. Open Lab/05_Documents/K9.txt and put the hints aside. List each person, role and date. Line 1 describes the register. Lines 2–6 are the only excerpts available. Keep the text file line, image frame and leaf number separate.

**First pass.** For an independent AI reading, give a fresh session only K9.txt without this guide. For a real manuscript provide both the full spread and a close-up.

> Read each line. Make an event table preserving entry numbers and all name variants. Separate what the text says from what you infer. Do not consult a solution. Do we have two independent sources for the name of the first child's father?

**Second pass.** Open people, mentions, claims, evidence and review under Lab/06_Research. Treat CSV fields as text. Find five groups of errors. Record the original and revised values with reasons in Lab/03_Families/towers/journal.md. Change only event, origin, date and status where needed. For this exercise use event keys B8, B9, D32 and W56 based on record type and frame number. Use the original event key for origin here. Elsewhere, one event may have several independent sources.

~~~sh
python practice.py check Lab
~~~

Exit code 1 means discrepancies remain or the structure is invalid. Follow the hints and retry. This checker reads only a marked exercise folder and tests selected fields. Passing does not assess your explanation, every transcription or any handwriting.

## Worked solution

| Warning sign | Evidence and decision | Edit |
|---|---|---|
| Two entries numbered 17 | Lines 2 and 3 have different leaves, dates and parents. Preserve the recorded numbers. Do not invent 18. | In mentions, change event from B8 to B9 for M5–M7. |
| Two votes for Roman | Line 4 was copied from leaf 4v. Keep the index mentions separately but count one origin. | Change origin from IDX to B8 for M8 and M9. The next audit will show one group for C1 instead of two. |
| Burial in the following year | Line 5 distinguishes the events. Ten full months elapsed between 11 February and 30 December. Both parents match. The link to P1 remains probable. | Change C2.date from 1905-01-02 to 1904-12-30. Keep the burial date in the quotation. Do not convert an unspecified calendar. |
| Either boy would have been 21 | The groom's patronymic Danylovych points to a father named Danylo. P1's father was Roman and the child probably died in infancy. P5 fits, but the groom's origin is missing. A third candidate remains possible. | In claims change C3 from confirmed to hypothesis and C4 from hypothesis to rejected. Keep P8 separate from P5. |
| The name Danylo appears in both birth entries | Line 2 names a godfather. Line 3 names a father with the same name. Neither age, address nor patronymic is available to distinguish them. | Change C5 from confirmed to hypothesis. Keep P4 and P6 separate. |

Leave HR7 open. Initials and name frequency cannot resolve a missing letter. Request the whole of frame 9 and nearby examples in the same hand. Do not supply the husband's surname for a wife whose surname is missing.

Make a separate reference folder for comparison. This leaves Lab unchanged.

~~~sh
python practice.py solution Answer
python practice.py check Answer
~~~

Compare Lab and Answer by ID. The solution contains eight local person IDs, 13 mentions, four events, five claims and one open human review. The number of IDs does not establish how many distinct people lived there.

## Continue as a research team

**Sample coordinator's journal**

> Training case K9, lines 2–6. P8 ↔ P5 remains a hypothesis. The father's given name and age evidence are compatible. Origin is missing. P1 has a conflicting paternal name and a probable infant death. The revised C3 and C4 do not justify attaching either set of parents to P8. Next assignment R1, supporting papers for marriage 6. Resume with full frame 56. Coverage limited to five excerpts.

**Where to search.** First check the whole page, reverse and attachments. Applications may have been filed separately. The sample queries “Twin Towers marriage applications 1925”, “Twin Towers civil registration inventories” and “Twin Towers marriage registers 1924 1926” target supporting papers, the responsible office, and coverage in adjacent years respectively. Replace fictional names with current and historical names in the language of the catalog. These queries are illustrative and have not been run.

| What turns up | What to do |
|---|---|
| Only a collection title | Keep K10 at clarify. Find the inventory and check office, dates and record type. |
| A precise description without scans | Save the permanent catalog link, reference and access conditions. Check other copies and local publications. Draft an inquiry without sending it. |
| A local historian's list | Record author, date, line and provenance. If copied from K9, do not count it as independent evidence. |
| An application with an exact birthplace and birth date | Check both entries, calendar and other candidates. A different village changes the search route. Do not promote the claim automatically. |

**Draft inquiry.** “Do you hold the application or supporting papers for marriage entry 6 of 25 February 1925 in Twin Towers village? I am interested in the groom's date and place of birth and the names of his parents. Please advise on the archival reference, access conditions and potential copying fees. I am not authorizing paid work at this stage.”

## When a second reader changes the father's name

A separate fictional exercise. In register K12, frame 44, row 3, a first reader transcribes “Petro”. A second reader, unaware of that reading, suggests “Pavlo”. The index gives “P.” The proposed identification affects the child's marriage and two possible brothers.

1. Withhold both suggestions from a third reader until their first pass. Provide the full column, adjacent rows and clear examples of both names in the same hand. Rule out a name leaking over from the godparents column.
2. Keep both readings with reader, date and rationale. “P.” fits either. Open a review item. Do not replace the source quotation with a guess.
3. Follow the mention through evidence to affected claims, then check profiles, marriage, brothers, narrative and album captions. Withhold the disputed relationship from display. Preserve the birth date if it is independently legible.
4. After human review, record the reason for the decision and reassess each dependent claim. Even a clear reading of “Pavlo” cannot identify him as the Pavlo in the next household.

[Reconstruct generations](FIELDWORK.md) · [Life stories and wartime searches](STORIES.md) · [Working through a large register](OPERATIONS.md)

## Live catalog exercise · Two registers with the same title

This separate example uses public catalog records. It has no connection to the fictional K9 family. The file descriptions were checked on 31 December 2026. No PDF pages were read. Do not add these volumes to your queue unless they address your own research question.

Try `site:commons.wikimedia.org "Метрична книга" Одеса 1890 file pdf`. The results include two Odesa rabbinate birth registers for the same year. Without their archival references, the titles are easy to confuse.

| File description | What to record | Next step |
|---|---|---|
| [State Archives of Odesa Region 39/5/52](https://commons.wikimedia.org/wiki/File:ДАОО_39-5-52._1890._Метрична_книга_Одеського_рабинату._Народження.pdf) | 348 pages, listed as 154.69 MB | Verify title page and date boundaries. If needed, check the Original file link, access terms and authorization. |
| [State Archives of Odesa Region 39/5/53](https://commons.wikimedia.org/wiki/File:ДАОО_39-5-53._1890._Метрична_книга_Одеського_рабинату._Народження.pdf) | 352 pages, listed as 680.35 MB | Keep a separate key. This exceeds the downloader’s 512 MiB limit. Use a page viewer if available or obtain a permitted copy separately. |

**Before drawing conclusions.** These are two distinct archival references. The descriptions alone do not establish how entries are divided, where coverage overlaps or which dates are missing. A lower file number does not prove that the first volume covers January through June. Do not log 700 pages as read.

**Repeat for your own place.** Identify the community, religious affiliation and historical place name at the time. Try the [Ukrainian archival search portal](https://searcharchives.net.ua/) and [FamilySearch Catalog](https://www.familysearch.org/en/search/catalog). Search by place, institution and name in the catalog language. Try reference formats with different separators and queries such as `"ДАОО" "39-5-52"` and `"Одеса" "рабинат" "1890"`. If another platform holds a copy of the same volume, keep both access paths and one origin group for the same entry. These follow-up searches are proposed exercises.

**Sample journal entry**

> Question — will one register cover a birth search for 1890? Method — compared two Commons descriptions. Checked reference, year, title and size. Two candidate files, zero entries read. Next compare section headings and the first and last dated entries of each section. Check indexes and internal gaps. No conclusion yet about any individual.
