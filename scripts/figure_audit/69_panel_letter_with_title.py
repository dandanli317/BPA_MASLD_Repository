#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""69_panel_letter_with_title.py -- SUPERSEDED, kept as a no-op record.

History: this script used to give every MD panel a heading of the form
"A. Descriptive Title".  That house style was replaced on request by panel
letters only, with the description left to the figure caption; the change is
implemented by 163_letters_only.py, which edits the generators themselves.

The batch pipeline still calls this module, so it stays as a no-op for both the
imported and the standalone case.  Nothing here reads or writes files.
"""

import sys


def main():
    print("  panel headings: letters only (the caption carries the description)")
    print("  see 163_letters_only.py for the change, 69 is a no-op since 2026-11-24")


if __name__ == "__main__":
    main()
