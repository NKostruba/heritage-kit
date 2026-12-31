# Checks before intake and display

Run from a trusted copy of the kit with permission to read all project tables. Output includes private IDs. For the demo run `python kit.py init Demo --demo` once in a new location. Substitute the appropriate path and IDs for other projects. Never initialize over an existing workspace.

~~~sh
python checks.py --root Demo trace M8
python checks.py --root Demo sample 3
python checks.py --root Demo quotes
python checks.py --root Demo album
~~~

Each command runs the regular audit first. Resolve structural errors before relying on results. Success returns 0. An invocation error, unavailable file that prevents the audit, or outdated album returns 2. For quotes, 1 means incomplete verification.

## 1. What to revisit after a correction

In Demo, M8 leads to C6, review item HR1 and person P4. Their request R1 merits another look. Other mentions share the same letter. Revising the date of Levko’s apprenticeship does not by itself change the parentage claims. Trace separates direct dependencies from other claims sharing an event or origin. It cannot find an unlinked retelling, a sentence in an old PDF or an external wiki entry. Follow the [resumption guide](CONTINUE.md) before closing a correction.

**One document, two origins.** In a fictional marriage application a witness describes an employer, but a birth date was copied from an attached extract. Use distinct mention rows for those details even when person, event and file match. Give the first the origin of the testimony and the second the same origin as the underlying birth entry. Separate quotations and locators. Link only relevant mentions to each claim. If the origin of the date is unknown, leave origin blank. The number of files cannot resolve this.

**Different surnames.** Check amendments to the record, when the name appeared, prior marriage, name changes and guardianship records. A discrepancy alone cannot establish adoption. Preserve the exact role in the claim. A guardian, stepfather or head of household should never acquire a parent link simply through co-residence. For documented adoption, record the type of relationship. If the generic “Parents” label could mislead viewers, keep the claim private. These tools do not establish biological descent.

## 2. Select a review sample

Sample cycles through origin groups, picking one previously unselected claim per group until it reaches the limit or exhausts the material. IDs determine order. The ? group pools unknown origins for sampling only. Each result gives a claim ID, starting mention and origin. Open **all** its evidence, including opposing evidence. For an independent first reading give the reviewer the excerpt before showing the conclusion.

This diversifies checks without random sampling. Demo contains only one origin. Three selected claims do not represent three sources. Add disputed links and every sensitive sentence to manual review before sharing. For each claim record “supported”, “contradicted”, “insufficient evidence” or “narrow the wording”, a locator, reason and reviewer. Review revised wording again.

## 3. Check a quotation at its stated line

Quotes looks for an exact excerpt on a specified line of a UTF-8 .txt file up to 8 MiB. Use a one-based locator such as `line 4` or `рядок 4`. Expect eight MATCH results in Demo. Case, internal spaces and punctuation matter. The regular CSV reader strips outer whitespace from fields.

- MATCH means the excerpt occurs on that line. Check interpretation, translation and transcription against the manuscript separately.
- CHECK means the line exists but the quotation differs. Inspect the file version, neighboring lines and previous reading. Preserve the original.
- RANGE means the line does not exist. Check the header and blank lines.
- SKIP means a different file format, compound locator or unsuitable file. Use [visual reading](READING.md). Zero mentions also counts as incomplete.

## 4. Is the saved HTML current?

Album checks the private dependency snapshot including quotes and source bytes, then computes the current page in memory and compares its bytes with 11_Publications/album.html. Changes to visible data, the template or the HTML itself require review. Edits to hidden profiles that do not affect visible fields leave the result unchanged. If the file is outdated or verification stops, pause display. After reviewing permissions, run `python kit.py --root Demo show` and check again. Review mentions of other people inside public biographies separately.

This check cannot detect consent withdrawn outside the tables, verify sources or recall copies. Keep a private log with date, audience, scope of consent, visible claim IDs, the hash of the issued HTML and the person responsible for replacing older copies.

## 5. When an archive moves a file

Fictional example for a private log. Use one row per change. A fonds number alone is ambiguous without repository, department and prefix.

| From | To | Basis | Scope |
|---|---|---|---|
| Archive A, F-4/2/7 | Archive A, F-4/2/17 | Inventory note, p. 6 | Entire file renumbered |
| Archive A, F-4/2/17 | Archive B, R-3/1/9 | Transfer document, item 2 | Leaves 8–11 only, remainder unresolved |

For leaf 12, the second transfer remains unverified. Keep the old reference in the quotation. Retain intermediate references, exact wording, review date and locator for each step. Search both ends in the catalog and queue, checking adjacent descriptions and extent. Follow the [search guide](SEARCH.md). Record repeat readings in the [coverage log](COVERAGE.md).

## Upstream review

On 31 December 2026 we compared 1.4 against selected instructions, templates and tools at the linked revisions. The checks are independent implementations for our own tables. This review does not certify compatibility.

| Source | In 1.4 | Changes |
|---|---|---|
| Andrii Popovych · [coverage](https://github.com/AndriiPopovych/genealogy-kit/blob/dfab19464a87a6a15006f052a9064ea445648bc8/templates/records.md#L35), [edition inputs](https://github.com/AndriiPopovych/genealogy-kit/blob/dfab19464a87a6a15006f052a9064ea445648bc8/guide/family_presentation.md#L15) | Manual log and stale HTML warning | Range checks and a read-only comparison of the album |
| Matt Prusak · [weak links](https://github.com/mattprusak/autoresearch-genealogy/blob/ce3c31ac7698f0599c934dc757e8c7d42f0b6376/prompts/15-weakest-link-audit.md), [siblings](https://github.com/mattprusak/autoresearch-genealogy/blob/ce3c31ac7698f0599c934dc757e8c7d42f0b6376/prompts/18-sibling-sweep.md), [witnesses](https://github.com/mattprusak/autoresearch-genealogy/blob/ce3c31ac7698f0599c934dc757e8c7d42f0b6376/vault-template/Witness_Network.md) | Mental link removal and single mentions | [Alternate paths, events by ID and collateral checks](LINKS.md) |
| DenisSergeevitch · [provenance by detail](https://github.com/DenisSergeevitch/ex-ussr-kinship-research/blob/2c8e2b3b85e58c526ab053ec7e646dc0cc93d9ca/references/evidence-protocol.md#L73-L85), [relationship types](https://github.com/DenisSergeevitch/ex-ussr-kinship-research/blob/2c8e2b3b85e58c526ab053ec7e646dc0cc93d9ca/references/evidence-protocol.md#L221-L253), [changed call numbers](https://github.com/DenisSergeevitch/ex-ussr-kinship-research/blob/2c8e2b3b85e58c526ab053ec7e646dc0cc93d9ca/references/search-result-validation.md#L34-L59) | One origin per mention and general reference checks | Split mentions by the origin of each detail, check relationship type and log reference changes |
| Mistok · [pitfalls](https://github.com/mistok-wiki/chytalnia/blob/c2e1fed7d3f07827db79fc5efa9c453902147cf5/materials/pastky.md#L11-L17), [table reading](https://github.com/mistok-wiki/chytalnia/blob/c2e1fed7d3f07827db79fc5efa9c453902147cf5/skills/metryky/references/chytannia.md#L50-L71), [sampling](https://github.com/mistok-wiki/chytalnia/blob/c2e1fed7d3f07827db79fc5efa9c453902147cf5/skills/zvirka/references/audyt.md#L5-L13) | Control word and second reading | [Certification sheet, OCR checks and shared row layout](READING.md) plus a cross-source sample |

Review [relationship types and working hypotheses](RELATIONSHIPS.md), [source hashes and dependencies](PROVENANCE.md) and [approved image excerpts](EXCERPTS.md). For an existing 1.5 workspace, use the [upgrade rehearsal and rollback guide](UPGRADE.md) before switching tools.
