# CLAUDE.md

## What this project is
A collection of small Python scripts for administrative tasks at a German non-profit sports club (TSG). Code, comments and domain terms are mostly German. There is no test suite, no build and no packaging; scripts are run by hand, usually from IntelliJ.

Domain terms:
- **Übungsleiter**: trainers/coaches who receive a quarterly allowance (Übungsleiterpauschale)
- **Abteilung**: club department (Basketball, Fussball, Hockey, Leichtathletik, Tischtennis, Turnen, Kurse, …)
- **Quartal**: quarter (1–4) for which payments are made
- **Begleitzettel**: cover sheet listing all payments plus the total, handed to the treasurer/bank
- **Austritte**: members who have left the club

## Dependencies
Python 3 with `pandas`, `openpyxl`/`xlrd` (Excel reading), `xlsxwriter` (Excel writing) and `schwifty` (IBAN/BIC validation). No requirements file exists.

## Modules

### `SEPA/`: quarterly trainer payments as a SEPA bank file
Entry point: `SEPA/main.py`. Call it as `python main.py -q <1-4> -f <input.xlsx>` (argparse; both arguments are required), then it runs `SEPACreator.run()`.

- `configuration.py`: `Configuration` loads `secrets.json` (bank IBAN/BIC/account name, payment message, sheet name, output name, input/output paths). `secrets.json` is gitignored; `secrets-example.json` is the template. **Never commit real bank data.**
- `sepacreator.py`: `SEPACreator` reads the input sheet and walks the rows from index 2 onward. Department header rows are mapped through `abteilungen_dict`, and the amount column for the chosen quarter comes from `quartal_dict` (quarter → column index). Rows with no IBAN, a zero amount, header rows or "Zwischensumme" rows are skipped, and amounts are rounded up to whole cents. It then writes:
  - `YYYYMMDD-<OUTPUT_NAMES_FILE>.xlsx`: Abteilung + Name of everyone paid (the `FU` aide rows are excluded)
  - `YYYYMMDD-SEPA.xml`: via `SEPAPaymentGenerator`
  - `Begleitzettel.xlsx`: all payments plus a "Gesamtbetrag" row
  - `Überweisungen_Übungsleiter.zip`: the three files above
- `sepa_file_generator.py`: `SEPAPaymentGenerator` builds a pain.001.001.03 credit transfer XML (Proficash-style IDs) by string concatenation. It validates every IBAN/BIC with `schwifty`, pads BICs to 11 characters with `X`, and adds the quarter to the remittance text.
- `zipper.py`: zip helpers.
- `example.xls` / `test.xls`: reference layout for the input file.

The column positions are hard-coded. If the club's spreadsheet layout or its list of departments changes, update `quartal_dict` and `abteilungen_dict` in `sepacreator.py`.

Run notes: outputs and `secrets.json` resolve relative to the current working directory, so run from inside `SEPA/`. The imports mix `SEPA.xxx` and bare `configuration`, so the repo root must also be on `PYTHONPATH` (IntelliJ does this automatically).

### `app/IdentifiziereAustritte.py`: members to downgrade in the club app
Reads `App-Users.xlsx` (sheet `Mitgliederverzeichnis`, membership number in column 29) and `austritte.csv` (`;`-separated, member number with a 2-character prefix). It prints the member numbers found in both files: people who have left the club but still have member status in the app.

### `uebungsleiter/StundenBerechnen.py`: trainer hours report
Reads `Zeiten.xlsx` (columns: Name, Datum, Titel, Stunden, Abteilung, Notiz, Eingereicht). It writes one summary file per department (`BA.xlsx`, `HO.xlsx`, `FU.xlsx`, `LA.xlsx`, `TT.xlsx`, `TU.xlsx`, `OhneAbteilung.xlsx`) with total hours per person, plus a department folder holding one file per trainer with all their entries. It calls `os.mkdir`, so it fails if those folders already exist.

## Data files
The `*.xlsx`, `*.csv`, `*-SEPA.xml`, `.zip` files and `Überweisungen_Übungsleiter*/` folders in the working tree are real inputs/outputs containing personal and bank data. They are untracked on purpose: don't read them unless asked, and never commit them.
