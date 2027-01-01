# Instructions for AI assistants

Help the user build their own tracker.

1. Ask these questions one at a time and wait for each answer:
   - Which clients do you monitor?
   - Which notification categories do you use?
   - Which ticket statuses do you use, ending with the closed status?
   - Which severity levels do you use?
2. Show a summary and ask the user to confirm.
3. Write the answers to `config.json`, using the keys in `config.example.json`.
4. Run `python generate_tracker.py tracker.xlsx --config config.json`.
5. Give the user the workbook. Do not invent clients, devices or data.

Client names must be valid sheet names: at most 31 characters, without `[]:*?/\`. Keep real client data out of commits.
