# The Tableau dashboard

**[See the dashboard online](https://public.tableau.com/app/profile/haykal.rubiarto/viz/bank_run_blind_test/Blindtest)**, or open [`bank_run_blind_test.twbx`](bank_run_blind_test.twbx) in the free Tableau Desktop Public Edition ([public.tableau.com](https://public.tableau.com)). It has two pages, **Blind test** and **Look up a bank**. The button at the top right switches between them. Each page also has a one-column phone layout, which phones get automatically.

| File | Contents |
|---|---|
| `bank_run_blind_test.twbx` | The finished workbook |
| `banks.csv` | One row for each of the 903 scored banks |
| `comparison.csv` | The score against its rivals and the machine learning models |

The workbook was opened in Tableau 2026.3.3 on a Mac on 30 December 2026. Its data matched the two CSV files cell for cell, and the figures under "Check the result" matched, except that the 865 dots were not counted one by one. If the CSV files ever change, the workbook must be rebuilt, because its copy of the data does not update.

## Update the online version

Anything saved to Tableau Public [can be seen and downloaded by anyone](https://help.tableau.com/current/pro/desktop/en-us/publish_workbooks_tableaupublic.htm).

1. Open the workbook, make the change, and look at both pages. Click **Phone** at the top left to see the phone layout. The lookup page has a second table, `Bank details (phone)`, that is hidden on computers. If you change `Bank details`, change it too.
2. Choose **File > Save to Tableau Public**. Keep the same name so the link does not change.

## Check the result

- The scatter has 865 dots. Silicon Valley Bank and Signature have none, because they failed before reporting.
- Silicon Valley Bank shows position 1 and a blank deposit change.
- First Republic shows position 8 and a deposit change of about -40.8%.
- The frozen score shows 21.8 on the comparison chart, and uninsured share alone shows 27.6.
