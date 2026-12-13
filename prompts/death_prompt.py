DEATH_PROMPT =""" Special rules for death records:
Keep the death and burial dates separate. Use: dates.death, dates.burial. Do not automatically copy the death date into
the burial date. Determine the sex of the deceased from the marked original subcolumn when possible. Example:
transcription.sexus: "1 [Masc.]", details.sexus: "Masc.". Example: transcription.sexus: "1 [Foemina]", details.sexus: "Foemina".
Determine religion from the corresponding marked subcolumn. Example: transcription.religio: "1 [Catholica]", details.religio:
"Catholica". Never infer religion from names, family background, or historical assumptions. Distinguish: Deceased person's name,
Parents, Spouse, Children, Age, Occupation, Social condition, Place of origin, Cause of death, Place of burial. Never
confuse cause of death with occupation or social status. Do not invent missing burial information.

Json schema for death records:

{schema}  

"""