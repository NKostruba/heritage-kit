# Which relationship does the record establish?

In a fictional school register, Olin calls Petro his stepfather. A separate birth record identifies Ivan as his biological father. Keep two claims about Olin, C21 with Petro's ID in parent and C22 with Ivan's. Link each to its own mention in evidence.csv. Keep the exact role in the quotation. In 06_Research/relationships.csv use one row per typed claim.

~~~csv
claim;kind;basis
C21;step;M21 school register explicitly says stepfather
C22;biological;M22 explicitly identifies biological father and matches household
~~~

Compare the full network with the biological route. Substitute the child's ID and run inside the project.

~~~sh
python kit.py audit
python links.py impact P7
python links.py impact P7 --kind biological
python links.py impact P7 --kind unknown
~~~

With both claims confirmed, the full report reaches both adults. Only Ivan appears in the biological report. The filter applies at every generation. The confirmed count excludes all uncertain steps. The wider count includes open candidates. A single filtered route cannot establish descent.

Use biological, adoptive, step, guardian, other or unknown. A missing row means unknown, even for an old confirmed parent. A conventional father label need not resolve biology. Never infer a type from a surname. A confirmed step, guardian or other link appears as a separate role in the album. Check permission for the type itself and both profiles. Private basis fields stay out of HTML.

## Following an uncertain branch

Suppose M23 records Ivan's likely mother. Two independent addresses agree but a namesake has not been ruled out. Use status working on C23 only with a supporting mention of known origin and a documented reason to continue. Add a row in 06_Research/decisions.csv.

~~~csv
claim;basis;revisit
C23;M23 and M24 match the address and occupation but another Ivan exists;Reopen when the marriage entry identifies his mother or rules out this household
~~~

Link both mentions to C23. Keep show=no. Mark every downstream conclusion conditional on C23 in the branch journal. If contrary evidence appears, record oppose, change the status to disputed and inspect affected biographies. Without support use hypothesis. Keep the previous rationale and dates in the journal before updating a row. Never promote automatically. A visible working claim is labeled and cannot create a confirmed parent edge.

In shared work the researcher submits both CSVs with the packet. For an older branch without them, create the two files with these headers before editing. The coordinator reviews IDs and transfers rows to the central tables. Old packets without these files remain readable.
