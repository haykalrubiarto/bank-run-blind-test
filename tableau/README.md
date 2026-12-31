# Tableau dashboard

**[Open the dashboard online](https://public.tableau.com/app/profile/haykal.rubiarto/viz/bank_run_blind_test/Blindtest)**, or open [`bank_run_blind_test.twbx`](bank_run_blind_test.twbx) in the free Tableau Desktop Public Edition ([public.tableau.com](https://public.tableau.com)).

- **Blind test** shows which of the worst outflows the score caught, and how it compares with other rankings.
- **Look up a bank** finds any of the 903 scored banks by name, city or FDIC certificate number.

The button at the top right switches pages. Phones get a one-column layout.

| File | Contents |
|---|---|
| `bank_run_blind_test.twbx` | The finished workbook |
| `banks.csv` | One row for each of the 903 scored banks |
| `comparison.csv` | The score against its rivals and the machine learning models |

`src/tableau_export.py` writes the two CSV files. The workbook keeps its own copy of the data, so if they change it must be rebuilt.

## Check the result

- The scatter has 865 dots. Silicon Valley Bank and Signature have none, because they failed before reporting.
- Silicon Valley Bank shows position 1 and a blank deposit change.
- First Republic shows position 8 and a deposit change of about -40.8%.
- The frozen score shows 21.8 on the comparison chart, and uninsured share alone shows 27.6.

These were checked in Tableau 2026.3.3 on a Mac on 30 December 2026, except that the dots were not counted one by one. The workbook's data matched the two CSV files cell for cell.

## Update the online version

Anything saved to Tableau Public [can be seen and downloaded by anyone](https://help.tableau.com/current/pro/desktop/en-us/publish_workbooks_tableaupublic.htm).

1. Change the workbook and look at both pages. Click **Phone** at the top left to see the phone layout. If you change the `Bank details` table, also change `Bank details (phone)`, which is hidden on computers.
2. Choose **File > Save to Tableau Public**. Keep the same name so the link does not change.
