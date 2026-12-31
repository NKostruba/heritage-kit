# How to check a family story

Choose a question a specific document could answer. For example, “Do the school register and the letter refer to the same person?” Before searching, write down what would distinguish people with the same name. If the surname and village match, compare households, ages, relatives and signatures. A single two-page spread is enough for a first session.

## Branch journal

Researchers keep a journal in their own folder under `03_Families/`. The coordinator assigns keys, files and page ranges and reconciles shared entries in `06_Research/`. Copy these blocks into your journal. Append a fresh entry for each attempt. Replace the angle brackets and their contents. In free text, “?” means unknown and “—” means the field does not apply. In CSV files, follow the existing headers and field rules. Use the same keys to record additional details in the journal.

~~~md
### <branch>-Q01 · <date and time with zone> · <human or AI, role>
- Who and where · <person and family IDs, years, place name at the time>
- Question · <last proven link, gap, candidates>
- Test · <which detail would support or contradict each explanation>
- Scope · <access, cost, time, file, pages, person responsible>
- H7 · <checks applied, omissions and reasons>

### <branch>-S01 · <source and event keys> · <who saw it and when>
- Provenance · <author, type, date, institution, title, copy actually read>
- Location · <relative link, exact position, image URL if available>
- Search · <queries, variants, filters, controls, method and coverage>
- Limits · <gaps, scan quality, findings and omissions>

### <mention key> → <source key>
- Excerpt “…” · <line, column, person, role>
- Tentative reading · <alternatives and handwriting comparisons>
- Normalization · <name, place, event and registration dates, calendar>

### <claim key> · <one testable statement>
- Support / opposition / context · <mention keys, origins, dependencies, reasons>
- Reading · <confidence and basis>
- Identity · <confidence, candidates, matches and discrepancies>
- Kinship · <confidence, relationship type, alternatives>
- Decision · <status, who, when, why, what could change it>
- Change · <previous version → new version, affected people, records and album entries>
~~~

## Four passes through a document

1. **Get your bearings.** Preserve the original. For a register, check its cover, parish, years, section and column headings. Record the archive, fonds, inventory, file, folio and side (recto or verso), entry number, PDF page counted from one, line and column. Distinguish repeated entry numbers by folio and position. For a letter, give the filename, sender, recipient, date and page. For a conversation, identify the speaker and message number or timestamp. For a photo, specify the side and area.
2. **Read the text.** Check the whole line, any continuation on the next page and marginal notes. Preserve the exact spelling. Mark omissions with […] and uncertain letters with [?]. Compare the handwriting with other words on the page. For an enlargement, identify the original image and area. Check optical character recognition (OCR) against the scan by eye.
3. **Interpret the entry.** Expand abbreviations and normalize names separately from the transcription. Distinguish birth from baptism and death from burial. Keep the locations of battle, disappearance and reburial separate. Preserve the original date. Explain the calendar and grounds for any conversion. A year inferred from age remains approximate.
4. **Identify people and evidence.** Give each person a stable key in `people.csv`. Use a source-specific local label for anyone unidentified. Enter each role separately in `mentions.csv`, including witnesses, informants, godparents, clergy and signatories. An entry and its index reference share an event key and have separate source links. Split conclusions into individual statements in `claims.csv`. Link them to the relevant mentions through `evidence.csv`. Include contrary evidence. A name match alone cannot establish identity.

## The seven Heritage checks (H7)

Choose the checks that fit your question. These calls require human judgment. Validating a spreadsheet cannot establish kinship.

| # | What to do | What to record |
|---|---|---|
| 1 | Imagine removing the disputed link between a child and a parent. Trace the other paths from the starting person. | Which individuals would lose their connection to that person? Use the answer to prioritize research. A large number alone says nothing about the likelihood of an error. |
| 2 | Determine how each author learned about the event. | Give an entry, its scan, its index listing, a quotation in the tree and a retelling based on it one origin key. Two documents based on the same informant may also be dependent. Unknown origins add no independent evidence. |
| 3 | For biographies, search local and trade newspapers using grammatical variants, initials, historical spellings, village names, schools and employers. Test OCR with a known word and change the year to check the filter. | Newspaper, issue date, issues available, gaps, column, byline, continuations and corrections. Check the date of the event itself. |
| 4 | Agree on recording and who may listen. Begin with “What was an ordinary day like?” Follow up with “What did you see yourself?”, “Who told you that?” and “What did you keep at home?” | Who witnessed, retold or corrected the account and when. Preserve distinctive expressions, daily routines, work and relationships. Avoid leading questions. |
| 5 | Verify the jurisdiction in the event year before choosing a fonds. Check villages with the same name, neighboring settlements, parish, denomination or civil registry office. | Former names, dates of use, reference book and page, archive and coverage gaps. Present-day boundaries may mislead you. |
| 6 | Ask another reader to read the source independently before comparing each biographical claim with a precise location in it. | Excerpt, claim key, document, reviewer, date, verdict and rationale. Possible verdicts include supported, narrow the claim, contradicted, insufficient evidence and removed. Mark revisions “awaiting independent review” until checked again. |
| 7 | For Ukrainian research, consult archival inventories and Mistok indexes and texts covering the years in question. Follow references to the original image. | Query, edition or revision, access date, archival reference and accessible sections. A catalog description alone leaves the event unverified. |

## Worked example using a fictional record

Register S01, PDF page 12, folio 6 verso, entry 8, godparents column, line 2. The excerpt reads “восприемникъ Павелъ […]”. The fold obscures all but the start of the word after the name. The normalized name is Pavlo and the role is godfather. This is mention M01. Index entry M02 refers to the same event. Both belong to origin group G01.

| Claim | Finding |
|---|---|
| C01. The column names Pavlo. | M01 supports a confident reading. M02 helps locate the line. |
| C02. This is Pavlo from the neighboring household. | A hypothesis. Neither surname nor household number is visible. Compare the signature on the continuation page. |
| C03. The godfather was the mother’s brother. | Serving as godfather does not establish that relationship. Once identified, compare records naming both people’s parents. |

**👁 Human review · HR-01.** Log the uncertainty in `review.csv`. Link the full image and the enlargement in the journal. Does the word after “Павелъ” give a surname or describe social status? The answer could change C02. After a human responds, append the date, reviewer’s name, reading, reasoning and changes made. Keep an AI rereading as a separate attempt.

## Handing off work and pausing

First check both place names, the archival reference, year, key, URL, available files, catalog, queue and previous reviews. If the document is available, specify the exact gap in coverage. If it is missing, add a request to the journal using the template below. Group questions about the same register. Never guess an exact URL.

~~~md
Request <key> · <branch, ID, question, claim>
Seeking <place, years, event, entry, column, expected identifying detail>
Basis <link to previous finding and exact location>
Archive <reference or “Reference pending”> · <catalog page> · <verified direct URL if available>
Checked <files, registers, duplicates, access> · <remaining unknowns>
Recipient <coordinator> · once received <assigned reader and range>
~~~

Distinguish an inventory, a sample, a column scan and a line-by-line reading. Write “I found no instance of the surname in the godparents column on PDF pages 12–14. Page 13 was partly cropped.” The person’s fate remains an open question.

Reassess your method every hour. Before pausing, check new leads in related branches. Record the last position read, next page, deferred questions and conditions for resuming. Keep rejected hypotheses and the reasons for rejection. Obtain separate permission for tree changes, showing private data, payments or correspondence.

### Acknowledgments

Heritage draws on [Andrii Popovych’s genealogy-kit](https://github.com/AndriiPopovych/genealogy-kit), [relationship analysis and interview preparation](https://github.com/mattprusak/autoresearch-genealogy), [tracking dependencies between sources](https://github.com/DenisSergeevitch/ex-ussr-kinship-research) and [Mistok’s newspaper research and editorial checks](https://github.com/mistok-wiki/chytalnia). These links offer further reading. You can perform every step above manually.
