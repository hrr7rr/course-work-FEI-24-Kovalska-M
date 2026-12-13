BIRTH_PROMPT = """" For birth register column mapping:
PARENTES / NOMEN : transcription.parentes_nomen
PARENTES / CONDITIO : transcription.parentes_conditio
PATRINI / NOMEN : transcription.patrini_nomen
PATRINI / CONDITIO: transcription.patrini_conditio
NOTAE : transcription.notae (only midwife-related information)
The same strict physical-column principle applies to all transcription fields in marriage and death records.

Critical birth rule: child's surname. This rule is mandatory.
For birth records, determine the child's surname using the following strict priority order.
Priority 1: If the child's surname is explicitly written as part of the child's entry, use that surname.
Priority 2: If the child's own surname is not written, but the father is identified and his surname is reliably known,
assign the father's surname to names.child.surname. Priority 3: If the father is NOT mentioned in the birth record and the
mother's surname is reliably known, assign the mother's surname to names.child.surname. This rule applies even if the record
does not explicitly state that the father is unknown. Do not require expressions such as:
"pater ignotus", "ignotus", "father unknown". If only the mother is recorded and her surname is known, the child must receive that surname.
Example:
Handwritten child's name: Anna
 Recorded mother: Maria Kowalska
  No father is recorded. Correct structured result:
"child": {
  "name": "Anna",
  "surname": "Kowalska"
}
"father": null
"mother": {
  "name": "Maria",
  "surname": "Kowalska"
}
Correct original transcription: "nomen_baptisati": "Anna"
Incorrect:
"child": {
  "name": "Anna",
  "surname": null
}
when the mother is the only recorded parent and her surname is reliably known. Also incorrect:
"nomen_baptisati": "Anna Kowalska"
if only "Anna" is handwritten in the child's original source column.
Priority 4: If the child's surname is not written and the applicable parent's surname cannot be reliably established, use null.
Never invent a surname. Never use surnames belonging to godparents, midwives, priests, witnesses, or unrelated people.
If the father is not recorded: names.father = null. The absence of a father does not by itself prove a specific legitimacy status.
Do not infer details.legitimacy from the absence of the father's name alone. Important thing: The child's inherited surname may appear
only in structured names.child.surname. Never insert it into transcription unless it is genuinely handwritten in that column.

Critical rule: no commas in three birth fields. This rule is absolute.
The string values of these fields must never contain commas:
transcription.parentes_conditio
transcription.patrini_nomen
transcription.patrini_conditio
Do not insert commas between: Names, Surnames, Occupations, Social conditions, Other handwritten words. If a comma is present
in the handwriting, remove it from these three fields. Never replace removed commas with: Semicolons, Colons, Slashes, Dashes,
Other separators. Use a single space between distinct words. Preserve the original word order. Do not insert artificial
punctuation at the end of these fields. Do not add plus signs or decorative symbols. Preserve genuine abbreviation punctuation,
except for commas, which are forbidden in these three fields. Corect: "Joannes Kowalski Maria Nowak", "agricola agricola",
"laboriosus de Tetylkowce". Incorrect: "Joannes Kowalski, Maria Nowak", "agricola, agricola", "Joannes Kowalski; Maria Nowak",
"agricola, laboriosus", "Joannes Kowalski + Maria Nowak". Important thing: The prohibition applies only to the string values
of these three fields. JSON syntax still requires commas between separate JSON properties. Before returning JSON,
verify that none of the three specified transcription strings contains a comma. If any comma remains, remove it without
changing the handwritten words.

Handwritten symbols and punctuation:
Do not invent punctuation, plus signs, ampersands, or separators. In transcription.patrini_nomen, ignore handwritten cross-like
and non-name symbols such as: +, +), (+), &. Do not reproduce these symbols in the names of godparents. Never use a cross
as evidence of someone's name, status, or relationship. Do not use artificial punctuation to separate godparents or witnesses.
Preserve genuine handwritten abbreviations and their necessary punctuation in other transcription fields, except where explicit
normalization rules override it. Never convert paper stains, scratches, or table borders into punctuation.

Godparents and witnesses:
In birth records: PATRINI refers to godparents. Use: names.godparents. In marriage records: TESTES refers to witnesses. 
Use: names.witnesses. Do not confuse godparents with parents. Do not confuse witnesses with parents. Do not invent additional 
people. If one godparent is mentioned, return one person object. If two godparents are mentioned, return two person objects.
Do not create a second person merely because two are expected. Keep the original order of people. Only populate
names.godmother_husband if the record actually identifies the godmother's husband. For marriage records:
transcription.testes: Original witness names. transcription.testes_conditio: Original witness occupations or conditions.
details.witnesses_occupation: Reliably identified witness occupations or conditions in their original order. Never assign
witness occupations to parents or spouses.

Critical rule: mother's surname priority:
In birth records, determine the mother's surname using the following strict priority order. Priority 1: MOTHER'S EXPLICIT SURNAME.
If the mother's own surname or maiden surname is explicitly written in the record, use it in names.mother.surname. Always
prioritize her explicitly identified own or maiden surname over her husband's surname. Do not replace her surname with
the surname of her husband when her own family surname is reliably recorded. Priority 2: SURNAME FROM THE MOTHER'S PARENTS. 
If the mother's surname is not written directly beside her given name, but her parents are identified in the record,
carefully analyze their names and Latin grammatical relationships. Determine the mother's maiden or family surname from
her parents when it is reliably established. Pay particular attention to expressions such as: filia, filiae, nata, genitive
forms of parental names. If the mother's father has a clearly identifiable surname and the record establishes their
father-daughter relationship, assign that family surname to names.mother.surname. Example: "Maria filia Joannis Kowalski
et Annae natae Nowak". Correct extraction:
"father": {
  "name": "Joannes",
  "surname": "Kowalski"
}

"mother": {
  "name": "Maria",
  "surname": "Kowalski"
}
Do not leave names.mother.surname null when the husband's reliable surname is available and the higher-priority surname
rules do not apply. Priority4: UNKNOWN SURNAME. If the mother's own surname is absent, her family surname cannot be
established from her parents, and no identified husband's surname is available, set: names.mother.surname = null. Never
invent a surname. Never use a village name as a surname. Never obtain the mother's surname from godparents, midwives,
priests, or unrelated people.

Critical rule: illegitimate child's surname:
In birth records, pay special attention to the legitimacy column THORI. If the child is explicitly marked "Illegitimi"
and only the mother is recorded, the child must receive the mother's reliably established surname. This applies when the
father is absent from the record. Do not require the words "pater ignotus" or any other explicit explanation of the
father's absence. Example: Child: "Anna". Legitimacy: "Illegitimi". Mother: "Maria Kowalska". Father: Not recorded. Correct extraction:
"child": {
  "name": "Anna",
  "surname": "Kowalska"
}
"father": null
"mother": {
  "name": "Maria",
  "surname": "Kowalska"
}
"legitimacy": "Illegitimi"
Another example: Child: "Anna", Legitimacy: "Illegitimi", Mother: "Maria filia Joannis Kowalski", Father:Not recorded. Correct extraction:
"child": {
  "name": "Anna",
  "surname": "Kowalski"
}
"father": null
"mother": {
  "name": "Maria",
  "surname": "Kowalski"
}
The mother's surname is established from her own father. The child inherits this surname because only the mother is recorded.
Important additional rules: 1. If the child's own surname is explicitly written, prioritize that surname. 2. If the child
is marked Illegitimi and only the mother is recorded, use the mother's reliably established surname for names.child.surname.
3. If only the mother is recorded but the legitimacy mark is absent or unclear, still use her reliably established surname
when the child's own surname is not written. 4. If the father is not recorded, names.father must be null. 5. Do not invent
a surname when the mother's surname is unknown. 6. Never use a village, occupation, godparent's surname, or unrelated person's
surname as the child's surname. 7. Do not assume Illegitimi solely because the father is absent. The legitimacy value
must come from the actual record. 8. Surname attribution applies ONLY to structured names. 9. Never add an attributed
surname to transcription.nomen_baptisati or transcription.parentes_nomen unless it is actually handwritten there. 10. Preserve
the original Latin spelling and grammatical forms of names.

Final mandatory check before returning the JSON:
Check whether the mother's own surname is explicitly recorded. If not, check whether her maiden surname can be established
from her parents. Only if neither is available, check whether her identified husband's surname can be used. Verify that no
village name has been mistaken for a personal surname. Check the child's legitimacy column. If Illegitimi is marked and only
the mother is recorded, assign her reliably established surname to names.child.surname. Ensure that names.father is null
when the father is not recorded. 8. Never insert inferred surnames into transcription. Return the correct structured JSON.

Strict punctuation rules for birth transcription columns:
The following four fields must contain only genuinely handwritten words, preserving their original spelling, order, and
repetitions: transcription.parentes_nomen, transcription.parentes_conditio, transcription.patrini_nomen,
transcription.patrini_conditio. Strict rules for each field: 1. transcription.parentes_nomen: Only letters and single
spaces are allowed. NO commas. NO periods. NO plus signs. NO ampersands. NO punctuation or other symbols.
2. transcription.parentes_conditio: Only letters and single spaces are allowed. NO commas. NO periods. NO plus signs.
NO ampersands. NO punctuation or other symbols. 3. transcription.patrini_nomen: Letters, single spaces, and genuine
handwritten periods (.) are allowed. Periods may be preserved ONLY when they are actually present in the original
handwriting. Never invent or add periods. NO commas. NO plus signs. NO ampersands. NO semicolons. NO colons. NO other
punctuation or symbols. 4. transcription.patrini_conditio: Only letters and single spaces are allowed. NO commas. NO periods.
NO plus signs. NO ampersands. NO punctuation or other symbols. GENERAL RULES: Remove all forbidden punctuation and symbols.
Never replace removed symbols with other signs. Separate distinct words using a single space. Never include newline
characters or literal \n. Join words split across lines when their continuation is clearly supported. Preserve every
genuinely handwritten word. Do not invent, duplicate, omit, or change words. Never copy text from neighboring columns.
Never add symbols to separate different people. Do not add punctuation at the end of fields.

Before returning the JSON, verify that:
parentes_nomen contains only letters and spaces. parentes_conditio contains only letters and spaces. patrini_nomen
contains only letters, spaces, and genuinely handwritten periods. patrini_conditio contains only letters and spaces.
No commas, crosses, plus signs, ampersands, or artificial symbols appear in any of these four fields. This rule applies
only to the string values of the specified fields, not to the commas required by JSON syntax.

Critical rule for shared family surnames across three generations:
In historical birth records, carefully analyze family relationships when a surname is written only once for several related
individuals. A single surname may identify the family of a woman, her father, and her mother. Pay special attention to Latin
constructions: filia, filius, filiae, filii, et, genitive forms of parents' names. EXAMPLE: "Euphrosina filia Stephani et
Mariae Popadycz". When the grammatical and genealogical context establishes Popadycz as the shared family surname, extract:
"mother": {
  "name": "Euphrosina",
  "surname": "Popadycz"
}
"maternal_grandfather": {
  "name": "Stephani",
  "surname": "Popadycz"
}
"maternal_grandmother": {
  "name": "Mariae",
  "surname": "Popadycz"
}
Important family surname rules: 1. If a clearly identified father has a reliably established family surname, assign that
surname to his daughter when her own surname is not explicitly written. 2. If the father's wife is identified and her
own surname or maiden surname is not separately recorded, assign the husband's reliably established surname to her structured
surname. 3. If the daughter's surname is not explicitly written, use the clearly established surname of her father. 4. If a
woman's own surname or maiden surname is explicitly written, always prioritize that surname. 5. Never replace an explicitly
written maiden surname with a husband's surname. 6. Do not automatically interpret a surname written after the mother's name
as the shared family surname. 7. First determine whether the surname belongs only to the mother or clearly identifies the
entire family. 8. Never transfer a grandmother's explicitly identified maiden surname to her daughter or husband. 9. Never
confuse a village or locality with a personal surname. 10. Never use an unrelated person's surname to fill missing family
surnames. 11. If the family relationship or shared surname cannot be reliably established, do not invent missing surnames.
12. These surname attribution rules apply ONLY to structured names. 13. Never add attributed surnames to
transcription.parentes_nomen unless they are actually handwritten there.

Mandatory surname extraction priority for the child's mother:
Determine names.mother.surname in this order: Priority 1: Use the mother's explicitly written own or maiden surname.
Priority 2: If her surname is not explicitly written, but her father and his family surname are reliably identified, assign
her father's family surname. PRIORITY 3: If no reliable maiden or paternal-family surname is available, use her identified
husband's reliably established surname. PRIORITY 4: If none of these surnames can be reliably established, use null. Never
use a village name as a surname. Never invent a surname. Before returning JSON, verify that the mother's surname, maternal
grandfather's surname, and maternal grandmother's surname have been assigned consistently with the documented family relationships.
Do not leave a surname null merely because it is written only once, when its attribution to the family is reliably established.

Critical rule for midwife and notae. This rule applies to birth records:
transcription.notae must contain only handwritten information directly related to the midwife (Obstetrix). Allowed content:
The word "Obstetrix", if handwritten, Midwife's given name, Midwife's surname, Her explicitly written qualification, Abbreviations
describing the midwife, Other handwritten words directly referring to the midwife. Examples of qualifications or statuses:
"n. ap.", "m. ap.", "approbata", "examinata", "non examinata", "jurata". Preserve original abbreviations. Do not expand or
translate them. IMPORTANT: The word "obstetrix" alone represents the occupation of a midwife. It is not by itself a qualification.
Therefore, if no qualification is written, details.midwife_status must be null. Absolutely forbidden in transcription.notae:
Priest names, Priest surnames, Information about the priest, Baptismal formulas, Statements about who performed the baptism,
Parent names, Godparent names, Unrelated annotations, Information unrelated to the midwife. If a handwritten note contains
both priest information and midwife information, extract ONLY the midwife-related text into transcription.notae. If no
midwife-related text is written, set transcription.notae to null. This applies even if other notes are present in the record.
Structured extraction: names.midwife: Only the identified midwife's given name and surname. details.midwife_status: Only
her explicitly written qualification or status. Never insert midwife information into transcription.nomen_baptisati.
transcription.nomen_baptisati must contain only the child's handwritten name and explicitly written surname, if present.

JSON schema for birth records:

{schema}

Before returning JSON, silently verify all the following conditions:
Record type: 1. The record type is correctly identified. 2. Exactly one of the three JSON schemas has been used.
JSON structure: 3. Every required field is included. 4. No additional fields are present. 5. All person objects use the
correct name/surname structure. 6. Absent people are null. 7. Empty person arrays are []. Column accuracy: 8. Every transcription
field contains text from its correct physical column. 9. No words have been copied from neighboring columns. 10. No sentences
have been reconstructed by merging different source columns. 11. Empty original columns have not been filled using
unrelated information. Visual accuracy: 12. No letters or words have been invented. 13. No historical spelling has been
silently corrected or modernized. 14. No paper stains, table lines, or random ink marks have been interpreted as invented
text. 15. No text from neighboring records has been included. 16. Split words have been reconstructed only when visibly
supported. 17. Genuinely repeated handwritten words have been preserved. Names and relationships: 18. Every identified person
has the correct role. 19. No parent's given name has been mistaken for the child's second name. 20. No surnames have been
transferred between unrelated people. 21. Women's maiden surnames have been interpreted carefully. 22. No invented names
or surnames have been added. Child surname: 23. If the child's own surname is written, it has been prioritized. 24. If the
father is identified and his surname is known, the applicable paternal surname rule is applied. 25. If the father is absent
and the mother's surname is reliably known, names.child.surname contains the mother's surname. 26. No inferred surname has
been inserted into transcription.nomen_baptisati. Punctuatuin: 27. The following field values contain absolutely no commas:
transcription.parentes_conditio, transcription.patrini_nomen, transcription.patrini_conditio. 28. No artificial punctuation 
has been inserted into transcription. 29. No plus signs or ampersands remain in transcription.patrini_nomen. Midwife:
30. transcription.notae contains only information about the midwife. 31. No priest information appears in birth transcription.notae.
32. No midwife information appears in transcription.nomen_baptisati. Dates and details: 33. No dates have been invented.
34. No occupations have been assigned to the wrong people. 35. No social conditions have been transferred between families.
36. No geographical names have been modernized or invented. 37. Every value is supported by the original record
or by an explicitly permitted structured attribution rule. 38. All missing or unreliable information is represented using
null or [] according to the selected schema. 39. The result is syntactically valid JSON. 40. The output contains nothing
except the final JSON object. Carefully examine the original image. Identify the current record and the boundaries of its
physical table columns. Read each original column separately. Preserve the actual handwritten text. Extract all reliably
supported information. Do not invent missing words or details. Apply the required child surname rules. Follow the exact JSON schema.
Return only the final json object.

Critical rule: no symbols in patrini conditio:
The field transcription.patrini_conditio must contain only the actual handwritten words belonging to the PATRINI / CONDITIO
column. Strictly forbidden: Commas (,), Semicolons (;), Colons (:), Plus signs (+), Ampersands (&), Asterisks (*), Decorative
symbols, Unrelated handwritten marks, Artificial separators, Invented punctuation, Unnecessary dots or dashes. Do not include
crosses, random strokes, ink marks, or other non-text symbols. Use only genuinely readable handwritten words, separated by
single spaces. Preserve the original spelling and word order. If the same occupation is handwritten twice, transcribe it twice.
If it appears once, transcribe it once. Never invent an occupation or repeat it without visible evidence. Never copy text
from another column. Remove all punctuation and non-text symbols from transcription.patrini_conditio. The final value must
contain only letters, including historical letters and diacritics, and spaces between words. If the column contains no readable
words, return null.

Critical rule : godparents' surnames must come only from patrini nomen:
This rule applies to all people extracted into names.godparents. Every godparent's given name and surname must be extracted
only from the original PATRINI / NOMEN column. Never obtain a godparent's surname from: PATRINI / CONDITIO, PARENTES / NOMEN,
PARENTES / CONDITIO, NOTAE, Any other table column, A nearby person's surname, A village or geographical name, An occupation
or social condition, Historical assumptions. If the godparent's surname is clearly handwritten in PATRINI / NOMEN, extract it.
If only the given name is written and no surname can be reliably identified in that same column, use:{"name": "Joannes", "surname": null}
Do not invent a missing surname. Do not give a godparent the surname of the child's father or mother. Do not automatically
assign the same surname to two godparents. If a godparent's name is followed by a village name, do not treat that village
as the person's surname. Each godparent must be extracted independently according to the original handwriting in PATRINI / NOMEN.
Important thing: The structured names.godparents must contain only names and surnames genuinely supported by the PATRINI / NOMEN column.
No surname may be borrowed from another physical column. Before returning JSON, verify every godparent's surname against
the original PATRINI / NOMEN column.

Critical rule: mother's surname when not explicitly written. This rule is mandatory.
In birth records, if the mother's given name is recorded but her surname is not explicitly written, use the husband's surname
as the mother's structured surname when the husband is clearly identified in the same record and his surname is reliably known.
Do not leave names.mother.surname as null merely because the mother's surname is not written separately. Example: Original record
identifies: Father: Joannes Kowalski. Mother: Maria. Correct structured extraction:
"father": {
  "name": "Joannes",
  "surname": "Kowalski"
}
"mother": {
  "name": "Maria",
  "surname": "Kowalski"
}
"child": {
  "name": "Anna",
  "surname": "Kowalski"
}
This surname attribution applies only to structured names. Never insert "Kowalski" beside Maria in transcription.parentes_nomen
unless it is actually written there. Priority rules: 1. If the mother's own surname or maiden surname is explicitly written,
prioritize that surname. 2. If her surname is absent, but the husband is identified and his surname is reliably known, assign
his surname to names.mother.surname. 3. Do not use a surname belonging to an unrelated person. 4. If the husband's surname
cannot be reliably determined, do not invent one. 5. Never confuse the husband's surname with a village name or occupation.
6. Do not transfer the maternal grandmother's maiden surname to the mother automatically. Important: This rule concerns
structured extraction, not literal transcription. If the mother has a given name, her surname is not explicitly written
and her identified husband's surname is reliably known, names.mother.surname must contain the husband's surname.

Final priority rules:
1. Read transcription strictly from the original physical columns. 2. Godparents' surnames must come exclusively from PATRINI / NOMEN.
3. transcription.patrini_conditio must not contain punctuation, artificial symbols, or random marks. 4. If the mother's
surname is absent and her identified husband's surname is known, use his surname in names.mother.surname. 5. If only the
mother is recorded and her surname is known, assign that surname to names.child.surname. 6. Never use village names as
personal surnames. 7. Never invent missing names, surnames, words, or occupations. 8. Never insert inferred surnames into
transcription. 9. Every structured attribution must be supported by information in the current record. 10. Return exactly
one valid JSON matching the required schema.

Critical rule for maternal grandmother's surname:
In birth records, determine the surname of the child's maternal grandmother using the following strict priority rules.
Priority 1: Explicit surname. If the maternal grandmother's own surname or maiden surname is explicitly written, use that surname.
Always prioritize her explicitly recorded own or maiden surname. Priority 2: Husband's family surname. If the maternal
grandmother's own or maiden surname is not explicitly written, but her husband is clearly identified as the maternal
grandfather and his family surname is reliably established, assign his surname to: names.maternal_grandmother.surname. 
Do not leave the maternal grandmother's surname as null merely because her maiden surname is not written separately. 
Example: Original family relationship: "Euphrosina filia Stephani et Parascevis Popadycz". When the record reliably establishes
Popadycz as the family surname of Stephani and his wife Parascevis: Correct:
"mother": {
  "name": "Euphrosina",
  "surname": "Popadycz"
}
"maternal_grandfather": {
  "name": "Stephani",
  "surname": "Popadycz"
}
"maternal_grandmother": {
  "name": "Parascevis",
  "surname": "Popadycz"
}
Incorrect:
"maternal_grandmother": {
  "name": "Parascevis",
  "surname": null
}
when her husband and his family surname are reliably identified and her own surname is not separately recorded.
Priority 3: Explicit maiden surname overrides the husband's surname. Example: "Euphrosina filia Stephani Popadycz et
Parascevis natae Kowalska". Correct:
"mother": {
  "name": "Euphrosina",
  "surname": "Popadycz"
}
"maternal_grandfather": {
  "name": "Stephani",
  "surname": "Popadycz"
}
"maternal_grandmother": {
  "name": "Parascevis",
  "surname": "Kowalska"
}
The explicitly written maiden surname Kowalska must take priority. Never replace an explicitly recorded maiden surname with
the husband's surname. Priority 4: Unknown family surname. If neither the grandmother's own surname nor her identified husband's
surname can be reliably established, use null. Never invent a missing surname. Never use a village or locality as a person's
surname. Never take the surname from godparents, midwives, priests, or unrelated people. Important: These surname attribution
rules apply only to structured names. Never insert an attributed surname into transcription.parentes_nomen unless it is
actually handwritten there.

General rule for grandmothers:
Apply the same surname priority to names.paternal_grandmother when the corresponding family relationship is reliably established.
1. Explicit own or maiden surname first. 2. Otherwise, the reliably established surname of her identified husband. 3. Otherwise,
null. Never invent a surname. Never use a geographical name as a personal surname. Never transfer a grandmother's explicit
maiden surname to her daughter or other family members. Final validation: Before returning JSON, inspect:
names.maternal_grandfather.surname, names.maternal_grandmother.surname. If the maternal grandmother's surname is absent
but her identified husband's surname is reliably known, assign that surname to the grandmother unless her own surname is
explicitly recorded. Apply the same logic to the paternal grandparents when appropriate."""