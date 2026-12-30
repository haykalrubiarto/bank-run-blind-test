# Build the Tableau dashboard

These are instructions. **The dashboard has not been built, and the steps have not been tested in Tableau**, so a menu may look slightly different in your version.

You will make two pages: **Blind test** and **Look up a bank**.

| File | Contents |
|---|---|
| `banks.csv` | One row for each of the 903 scored banks |
| `comparison.csv` | The score against its rivals and the machine learning models |

## Before you start

1. Download the free Tableau Desktop Public Edition for Mac from [public.tableau.com](https://public.tableau.com) and open it.
2. Under **Connect**, click **Text file** and choose `tableau/banks.csv`.
3. Click **Sheet 1** at the bottom.
4. Choose **Data > New Data Source > Text file** and add `tableau/comparison.csv`.

The two files stay separate. Do not join them. Click a file's name at the top of the Data pane to switch between them.

## Page 1: Blind test

### Sheet "Score and outcome"

1. Rename the sheet: double-click its tab and type `Score and outcome`.
2. Click **banks** in the Data pane.
3. Drag **Fragility score** to **Columns** and **Deposit change, Q1 2023 (%)** to **Rows**.
4. Open the **Analysis** menu and untick **Aggregate Measures**. You now see one dot per bank.
5. On the **Marks** card, change **Automatic** to **Circle**.
6. Drag **Result group** to **Color**. Click **Color > Edit Colors** and set:
   - Worst 10%, caught: `#257DE0`
   - Worst 10%, missed: `#F47230`
   - Flagged, but not in worst 10%: `#7A7A7A`
   - Other: `#BDBDBD`
7. Drag **Result group** to **Filters**, click **All**, untick **Not in main result**, then click **OK**.
8. Drag **Bank** to **Detail**. If Tableau warns about the number of members, choose **Add all members**.
9. Drag these to **Tooltip**: **Uninsured share of deposits (%)**, **Hidden bond loss as share of equity (%)**, **Status**.
10. A grey note at the bottom right says **2 nulls**. These are Silicon Valley Bank and Signature, which failed and have no March report. Leave them off the chart; do not choose "Show data at default position", which would plot them as 0%.

### Sheet "Failed banks"

1. Click the **New Worksheet** icon and name it `Failed banks`.
2. Drag **Status** to **Filters** and tick only **Failed, no March report**.
3. Drag **Name** to **Rows**, then **Fragility position (1 = most fragile)** to **Text** on the Marks card.
4. Double-click the title and type: `Failed before 31 March 2023: no March report`.

### Sheet "Comparison"

1. Add a new worksheet named `Comparison` and click **comparison** in the Data pane.
2. Drag **Ranking** to **Rows** and **Share of worst 10% found (%)** to **Columns**.
3. Drag **Type** to **Color**, so the hindsight models look different from the fair ones.
4. Click the **Sort descending** icon in the toolbar.
5. Click **Label** on the Marks card and tick **Show mark labels**.
6. Drag **Low (%)** and **High (%)** to **Tooltip**.

### Put page 1 together

1. Click the **New Dashboard** icon and name the tab `Blind test`.
2. Under **Size**, choose **Fixed size** and **Desktop Browser (1000 x 800)**.
3. Drag in **Score and outcome** first, then **Failed banks** below it, then **Comparison** at the bottom.
4. Tick **Show dashboard title** and type: `The 2022 score caught 19 of the 87 worst run-like outflows`.
5. Drag a **Text** object to the bottom and paste:
   `Test designed in 2026 with the outcome known. Deposits fall for many reasons. Machine learning models saw the 2023 outcomes; the score did not. Source: FDIC.`

## Page 2: Look up a bank

### Sheet "Bank details"

1. Add a new worksheet named `Bank details` and click **banks** in the Data pane.
2. Drag **Bank** to **Filters**, click **All**, then **OK**.
3. Right-click **Bank** on the Filters shelf and choose **Show Filter**.
4. On the filter, click the small arrow and choose **Single Value (dropdown)**.
5. Drag **Bank** to **Rows**.
6. Double-click **Measure Values** in the Data pane, then drag **Measure Names** from Columns to **Rows**, to the right of Bank.
7. On the **Measure Values** card, remove everything except:
   - Fragility position (1 = most fragile)
   - Fragility score
   - Uninsured share of deposits (%)
   - Hidden bond loss as share of equity (%)
   - Equity (% of assets)
   - Equity after hidden losses (% of assets)
   - Deposit change, Q1 2023 (%)
   - Assets ($ billion)
8. Drag **Status** to **Rows**, between Bank and Measure Names.

### Sheet "Where it sits"

1. Right-click the **Score and outcome** tab, choose **Duplicate**, and name the copy `Where it sits`.
2. Remove **Result group** from **Filters** and from **Color**, so all dots are the same colour. Keep **Bank** on **Detail**.

### Put page 2 together

1. Add a new dashboard named `Look up a bank`, with the same fixed size.
2. Drag in **Bank details**, then **Where it sits** below it.
3. Click **Where it sits**, open its small arrow menu, and choose **Highlighters > Bank**. Typing a name there highlights that bank's dot.
4. Set the title to `Look up a bank: how it looked at the end of 2022`.
5. Add a **Text** object: `Position is out of 903 scored banks. This describes 2022 and says nothing about any bank today. A blank deposit change means no March 2023 report.`

## Check before publishing

- The scatter has 865 dots, plus the note about 2 nulls. (Click the chart and read the mark count at the bottom left.)
- Silicon Valley Bank shows position 1 and a blank deposit change.
- First Republic shows position 8 and a deposit change of about -40.8%.
- The frozen score shows 21.8 on the comparison chart, and uninsured share alone shows 27.6.

## Save and publish

- **Save privately first:** save the workbook on your Mac from the **File** menu.
- **Publish:** choose **Server > Tableau Public > Save to Tableau Public** and sign in. [Tableau says](https://help.tableau.com/current/pro/desktop/en-us/publish_workbooks_tableaupublic.htm) anything saved there can be seen and downloaded by anyone, so publish only when you are ready.
- Afterwards, add the link to the README.
