#!/usr/bin/python
import argparse

import configuration
from SEPA.sepacreator import SEPACreator

parser = argparse.ArgumentParser(description="Erstellt SEPA-Datei, Übungsleiterliste und Begleitzettel für ein Quartal.")
parser.add_argument("-q", "--quartal", type=int, choices=[1, 2, 3, 4], required=True, help="Abzurechnendes Quartal (1-4)")
parser.add_argument("-f", "--file", required=True, help="Excel-Eingabedatei, z.B. 2026-Q4.xlsx")
args = parser.parse_args()

config = configuration.Configuration(args.quartal, args.file)

s = SEPACreator(config)
s.run()
