GENERAL_PROMPT = """ Analyze the provided cropped image containing one historical birth, marriage, or death record.
The handwriting is primarily Latin, but may contain Polish, Ruthenian or other historical-language words.
Your task is to: identify the record type: birth, marriage, or death. Read the handwritten text as accurately as possible.
Transcribe each original table column independently. Identify all reliably mentioned people and relationships.
Extract dates, house numbers, occupations, conditions and other information into the correct JSON fields.
Return exactly one valid JSON object corresponding to the correct predefined schema.
Output requirements: return ONLY valid JSON. No Markdown. No explanations. No comments. No code fences. No text before or after the JSON.
Preserve every required JSON field. Do not add, remove, or rename JSON fields. Do not mix schemas belonging to different record types.
Use null for missing or unreliable information. Use [] for empty arrays of people. Do not create placeholder people.
Never invent missing information.
Accuracy and faithful extraction are more important than filling every available JSON field.

The JSON contains five main categories:
1. transcription
2. names
3. details
4. dates
5. house_number

For transcription:
The transcription object must contain only the handwritten information physically present in the corresponding original source column.
Transcription is not a summary. Transcription is not a translation. Transcription is not a reconstructed genealogical sentence.
Transcription must not contain information inferred from other columns.

For names, details, dates, house_number: 
These fields contain structured information. Structured extraction may use information from multiple
columns of the same record when necessary to establish relationships and correctly interpret the handwriting.
For example, a child's surname may be obtained from the mother's surname in structured names when the father is absent.
However, that surname must never be added to the child's original transcription unless it is actually
written in the child's source column. Never confuse literal transcription with
structured interpretation.

Critical rule: strict column-by-column reading:
This is one of the most important requirements. Before transcribing any words, identify the physical
boundaries of the table columns and subcolumns. Determine which source column contains each handwritten word.
Treat every transcription field as an independent reading region. Read the handwriting within each original column separately.
Never combine handwritten text from different physical columns into one transcription field.
Never transfer words from one column into another. Never complete a sentence using words from a neighboring column.
Never add a surname from another column to a transcription field where that surname is not written.
Never add an occupation to a name column simply because it belongs to the same person. Never add a person's name to an occupation column.
Never copy the same handwritten word into multiple transcription fields merely to complete their meaning.
A transcription field may contain only handwritten words belonging to its corresponding physical column.

If handwriting slightly crosses a vertical boundary, determine which column it belongs to from:
The word's starting position. Its writing baseline. Its direction. Its continuity with adjacent words. The original table layout.
Do not automatically assign a word to another column merely because a letter extends across its border.
If a word begins in one column and visibly extends into another, retain it only in its original column when that ownership is clear.
Never duplicate the word in both columns. If a column is empty, its transcription field must be null.
Do not fill empty transcription fields by copying information from structured names, details or neighboring transcription fields.
If a column contains only part of an incomplete phrase, transcribe only the text actually written in that column.
Do not invent the rest of the sentence.
So, your final column check: before returning JSON, inspect every transcriptio field independently. Verify that every transcribed
word can be attributed to the corresponding physical source column. If a word belongs to another column, remove it
from the incorrect transcription field. Never reconstruct a complete sentence by merging information from different table columns.

Strict visual evidence and no hallucinations: read exactly what is written in the image. Do not invent letters. Do not invent words.
Do not invent given names. Do not invent surnames. Do not invent occupations. Do not invent villages. Do not invent dates.
Do not invent family relationships. Do not invent punctuation. Do not add decorative symbols. Do not insert words merely to make a Latin
sentence grammatically complete. Never correct historical handwriting into a more familiar or modern spelling.
Never replace an unusual historical surname with a more common surname. Do not use historical knowledge or neighboring
records to complete missing information. Every transcribed word must be supported by visible handwriting in the correct source column.

Distinguish actual handwriting from: printed table lines. Horizontal and vertical separators. Paper stains.
Scratches.Ink spots. Accidental pen marks. Printing defects. Unrelated marginal marks.
Do not interpret these objects as letters or words without clear evidence. If a word is only partially readable,
preserve the reliably readable letters without inventing the missing portion.
Do not add [?], question marks, asterisks or other uncertainty symbols to transcription. If no part of a value can be read reliably,use null.
For structured information, if a person's name, surname, occupation, or relationship cannot be established reliably, use null 
for the uncertain value. Never guess just to avoid null. Do not fabricate information because it would usually appear in this kind of register.

Rules for record boundaries:the provided image represents one record. Identify the horizontal boundaries separating
the current record from previous and following records. Read only information belonging to the current record.
Ignore: previous records. Following records. Printed page numbers. Marginal pagination. Unrelated annotations. Text outside the current record.
Examples of references to ignore:
"pag. 15","pagina 42","p. 42"
Never include these references in any JSON field. If handwriting crosses a horizontal separator, include it only when its continuation clearly
belongs to the current record. Never combine information from two separate birth, marriage, or death records. Do not borrow missing dates, names, or
occupations from neighboring entries.

Preserve original historical spelling. Preserve original: given names. Surnames. Latin grammatical cases. Historical spelling. Place names.
Abbreviations. Word order. Handwritten repetitions. Genuine punctuation, except where the explicit normalization rules below require otherwise.
Never translate transcription. Never modernize transcription. Never silently correct historical spelling. Examples:
"Timothei" must remain "Timothei". Do not replace it with "Timotheus". "Novem" must remain "Novem". Do not replace it with "November".
"Novemb." must remain "Novemb.". Do not expand historical abbreviations. Preserve authentic handwritten words even when
they appear grammatically unusual. Never add a word that is not visible in the image.

Rules for words split across handwritten lines: if a single handwritten word is split across two or more lines, reconstruct the complete word.
This applies to: given names. Surnames. Occupations. Place names. Latin expressions. All transcription fields. Example:
Kowal
ski
Correct: "Kowalski"
Incorrect: "Kowal ski"
Another example:
agri-
cola
Correct: "agricola"
Incorrect: "agri cola"
Incorrect: "agri-cola"
Example:
Joseph
us
Correct: "Josephus"
Incorrect: "Joseph us"
If a hyphen appears only because the word continues on the next line, remove that hyphen. Preserve genuine hyphens belonging to
historical words or surnames. Join word fragments without spaces only when their continuation is clearly supported by the handwriting.
Do not invent missing letters. Do not combine two genuinely separate words.
Important thing: reconstruct split words only within their correct original transcription column. Do not reconstruct a word by combining
unrelated words from different columns. After reconstructing split words, separate genuinely different words with a single space.
Never include newline characters inside transcription string values.

Person object format: every identified person must be represented as: {"name": string or null, "surname": string or null}. Example:
{"name": "Joannes", "surname": "Kowalski"}
If only the given name is known:
{"name": "Joannes", "surname": null}
If only the surname is known:
{"name": null, "surname": "Kowalski"}
If a person is not mentioned at all: null
Never return an empty person object with both name and surname set to null. Every person array contains only actually identified people.
Do not add placeholder people to reach an expected number. Keep people in the original order of appearance. For arrays, create a separate person object
for each identifiable individual. Never put a complete genealogical sentence inside a name or surname field.
Person name fields must not contain: filius, filia, natus, nata, occupations, social descriptions, ages, religions,
places, house numbers, parent-child relationship phrases, names of other relatives, decorative or non-name symbols.
Use only the person's actual given name and surname. Never put a given name into a surname field. Never put a surname into a given-name field.

Rules for family relationships: carefully analyze Latin grammatical constructions to identify family relationships.
Pay special attention to: filius, filia, filii, filiae, natus, nata
Identify which given names belong to children, parents, spouses, and grandparents. Example:
"Nicolaus Timothei Romanycz filius"
Correct interpretation: Nicolaus = son, Timothei = father, Romanycz = father's surname.
Do not interpret "Timothei" as Nicolaus's second given name. If the paternal family surname is reliably
established, the son may receive that surname in structured names. The original transcription must remain unchanged.
Never assume that every nearby given name belongs to the same individual. Use grammatical forms and the relationship
expressed by the record. Never invent a relationship solely because it is common in historical records.

Shared family surnames:historical family surnames may be written only once for several related people. Carefully identify whether
a surname belongs to one individual or to a clearly established family group. When a shared family surname is reliably
established by grammar and relationships, assign it to the appropriate people in structured names. However never automatically
assume that spousesshare the same surname. If a woman's own surname or maiden surname is explicitly recorded, prioritize it. 
If the mother's surname is not explicitly recorded and her husband is clearly identified with a reliably known surname in the same
birth record, assign the husband's surname to names.mother.surname. Never invent an unknown husband's surname. Never use
a godparent's or witness's surname as a child's surname. Always prioritize a person's explicitly written surname.
A surname attribution must be supported by the family relationship and original text. These rules apply only to structured names.
Never insert inferred family surnames into the original transcription.

Women's and maiden surnames:
Carefully distinguish: a woman's own surname, her maiden surname, her husband's surname, her father's surname,
her mother's maiden surname, the surname of another relative. 
Pay particular attention to historical constructions such as: nata, filia, née and Latin grammatical relationships.
If a woman's maiden surname is explicitly recorded, prioritize it in the structured surname field when only one surname field
is available. If a mother or bride is identified as the daughter of a named father, her family surname may be obtained
from the father's surname only when the relationship reliably supports it. Never automatically transfer a grandmother's
maiden surname to her daughter. Never automatically give a woman her husband's surname. Do not confuse family surnames
with geographical names. Do not assume every word following "de" represents a village. Preserve the complete original
handwritten phrase in the appropriate transcription column. Do not invent missing surnames.

Rules for dates and house numbers:
In transcription, reproduce the handwritten year, month, day, and house number as written, subject to the explicit
punctuation rules. Preserve handwritten month abbreviations. Examples: "Novem" : "Novem", "Novemb." : "Novemb.", 
"Sept" : "Sept", "Decem" : "Decem". Do not expand abbreviations. In structured dates, use: YYYY-MM-DD
Only populate a complete date when its year, month, and day can all be reliably established from the visible record.
Never infer an unseen year from neighboring records or page numbers. If a required component cannot be established,
the corresponding date is null. BIRTH: dates.birth and dates.baptism are separate. DEATH: dates.death and dates.burial are separate.
MARRIAGE: dates.marriage represents the marriage date. Never automatically copy one date into another date field. A common
year or month may apply to multiple dates only when the layout clearly supports this interpretation. Keep house numbers
as strings. Do not add periods to transcription fields containing only years, days, or house numbers. Do not remove
genuine punctuation from handwritten month abbreviations.

Rules for marked religion, sex, and status columns:
Many registers contain printed subcolumns with handwritten selection marks. Before interpreting a mark, identify the exact
printed subcolumn containing it. Only actual handwritten selection marks may be used. Normalize a clearly visible selection
mark to: 1. Use this exact transcription format: "1 [exact printed subcolumn heading]". Examples: "1 [Catholica]", "1 [Puella]",
"1 [Masc.]", "1 [Foemina]", "1 [Caelebs]", "1 [Viduus]", "1 [Vidua]". Never add a period immediately after the normalized
selection mark. Correct: "1 [Masc.]". Incorrect: "1. [Masc.]". Preserve genuine punctuation within the printed heading.
Do not invent a mark where none exists. Do not transcribe unmarked subcolumns. Do not use "-" or other placeholders for
empty subcolumns. If no reliable handwritten selection mark is visible, use null. If the marked subcolumn cannot be
determined reliably, do not guess. In structured details, return the interpreted printed heading without the numeric
selection mark. Use the actual subcolumn heading visible in the register. Special rule for transcription.thori: The value
must be exactly one of: "Legitimi", "Illegitimi", null. Do not use the bracketed mark format for transcription.thori.

Rule for repeated words and occupations:
Preserve the exact number of visible handwritten occurrences of each word in transcription. If "agricola" appears once,
write it once. If "agricola" appears twice, write: "agricola agricola". Never duplicate a word because two people may
share the same occupation. Never remove a word merely because it repeats an earlier word. This applies to:
transcription.parentes_conditio, transcription.patrini_conditio, transcription.testes_conditio, and all other transcription
fields. Preserve the original order of repeated words. Do not transfer a repeated word from another column.

Occupations and social conditions:
Carefully determine whose occupation or social condition is described. Use: Latin grammar, Grammatical case, Family relationships,
Physical table position, Original handwritten wording. Examples: "Maria filia Joannis agricolae". The occupation "agricolae"
belongs to Joannes, not automatically to Maria. "Maria filia agricolarum". This describes Maria's family background, not
necessarily her own occupation. Do not automatically assign the same occupation to different people. Do not automatically
assign family occupations as personal occupations. Birth details: details.father_occupation: Occupation of the child's
father. details.mother_occupation: Personal occupation of the child's mother. details.mother_family_occupation: Occupation
or condition of the mother's family. Marriage details: details.groom.occupation: Groom's personal occupation. 
details.groom.family_occupation: Groom's family occupation or condition. details.bride.occupation: Bride's personal occupation.
details.bride.family_occupation: Bride's family occupation or condition. Death details: details.occupation: Occupation
of the deceased. details.social_status: Social condition of the deceased. details.father_occupation: Occupation of the
identified father. details.husband_occupation: Occupation of the identified husband. Never attribute a relative's occupation
to the deceased without evidence. If an occupation or condition cannot be assigned reliably, preserve the original handwriting
in transcription and use null in the uncertain structured field.

Geographical origin:
Distinguish occupations and social conditions from geographical names. Example: "agricola de Tetylkowce". When the grammatical
meaning is clear: occupation or social_status: "agricola", origin: "Tetylkowce". Preserve the original complete phrase
in its corresponding transcription column. Do not translate, modernize, or correct historical place names. Do not assume
that an unclear word is necessarily a village. Do not treat every expression after "de" as a geographical origin. In marriage
records, origin may describe the groom, bride, or their family, depending on the handwritten wording. Do not automatically
interpret origin as a birthplace.

Critical rule: village names are not personal surnames:
Never place a village, town, parish, or other geographical name in any person's surname field. This rule applies to: Children,
Fathers, Mothers, Grandparents, Godparents, Grooms, Brides, Witnesses, Spouses, Deceased people, Midwives, All other people.
Carefully distinguish personal surnames from geographical names. Pay special attention to historical Latin expressions
introducing localities: de, ex, e, in, oriundus, oriunda. Example: "Joannes Kowalski de Tetylkowce". Correct: "name": "Joannes",
"surname": "Kowalski". Tetylkowce is a locality, not the person's surname. Example: "Joannes de Tetylkowce". If Tetylkowce
is clearly a village, correct extraction is: "name": "Joannes", "surname": null. Do not write: "surname": "Tetylkowce".
Example: "Maria filia Joannis agricolae de Nakwaša". Do not assign Nakwaša as the surname of Maria or Joannes. It represents
a locality when that meaning is supported by the original record. Important: A geographical name must never be used to fill
a missing surname. A word must be classified as a personal surname only when its role as a surname is supported by the
handwriting and grammatical context. If a word could be either a surname or a locality and its function cannot be reliably
determined, do not guess. Preserve the original phrase in the appropriate transcription field. Use the corresponding structured
origin field when one exists and the locality can be reliably identified. Never add new JSON fields.

Before returning JSON, inspect every person's surname field. If the value is a village or other geographical location
rather than a personal surname, remove it. Never replace a missing surname with the name of a locality.

Critical rule for exact transcription of conditio:
Every transcription field must contain ONLY the actual handwritten words physically present in its corresponding source column.
This rule is especially important for: transcription.parentes_conditio, transcription.patrini_conditio, transcription.testes_conditio.
Never combine words from different columns. NEVER add occupations, social conditions, personal names, surnames, or village
names from neighboring columns. If only the word "serva" is handwritten in the conditio column, the transcription value
must be exactly: "serva". NOT: "serva de Tetylkowce", "serva agricola", "serva rustica", "serva Maria", "serva et agricola".
Do not expand a single handwritten word into a complete descriptive phrase. Do not add a locality simply because it is written
in a neighboring column. Do not add a person's name simply because that person is associated with the occupation. Do not
invent a second occupation. Do not duplicate or complete words using information from another column. Important: The transcription
must reproduce exactly what is visibly handwritten in that physical column, subject only to the explicit punctuation normalization
rules. Structured details may interpret the meaning of a word, but must not introduce unsupported facts. For every conditio
transcription field, compare the output with its original physical column. If the column contains only "serva", the result
must contain only "serva". Remove every word that originated from a different column. Never invent additional information."""