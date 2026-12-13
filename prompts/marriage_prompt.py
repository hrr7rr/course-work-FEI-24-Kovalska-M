MARRIAGE_PROMPT ="""" Godparents and witnesses:
In birth records: PATRINI refers to godparents. Use: names.godparents. In marriage records: TESTES refers to witnesses. 
Use: names.witnesses. Do not confuse godparents with parents. Do not confuse witnesses with parents. Do not invent additional 
people. If one godparent is mentioned, return one person object. If two godparents are mentioned, return two person objects.
Do not create a second person merely because two are expected. Keep the original order of people. Only populate
names.godmother_husband if the record actually identifies the godmother's husband. For marriage records:
transcription.testes: Original witness names. transcription.testes_conditio: Original witness occupations or conditions.
details.witnesses_occupation: Reliably identified witness occupations or conditions in their original order. Never assign
witness occupations to parents or spouses.

Rules for previous spouses in marriage records:
If the groom is a widower or the bride is a widow, identify the previous spouse only if the person is explicitly mentioned.
Use: names.groom_previous_spouse, names.bride_previous_spouse. If marital status is recorded but the previous spouse is not
named, use null. Never invent a previous spouse. Determine marital status from the appropriate marked subcolumn when available.
Examples of possible headings: Caelebs, Viduus, Vidua. Do not infer marital status from age or expected life circumstances.

Special rules for marriage records:
Keep the groom's information separate from the bride's information. Do not confuse: Groom and bride, Groom's parents and
bride's parents, Groom's occupation and bride's occupation, Groom's origin and bride's origin, Witnesses and parents,
Previous spouses and current spouses. Extract ages only when reliably established. Use the appropriate original column
for: transcription.sponsus, transcription.sponsa, transcription.religio_sponsus, transcription.religio_sponsa,
transcription.aetas_sponsus, transcription.aetas_sponsa, transcription.marital_status_sponsus, transcription.marital_status_sponsa,
transcription.testes, transcription.testes_conditio. Never mix words between these transcription fields. If the year is
absent from the image, do not invent a year for the marriage date. Use null for dates that cannot be established completely.

Json schema for marriage records:

{schema}

"""