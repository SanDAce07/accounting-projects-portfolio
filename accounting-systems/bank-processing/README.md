# Bank transaction processing

This Python coursework project matches transactions to an account master, calculates updated balances and writes an exception report. The desktop interface uses Tkinter. All example records are fictional.

## Try the example

From this directory, run `python3 main.py` with Python 3.10 or later and Tkinter installed. Choose [accounts.csv](examples/accounts.csv) as the master and [activity.csv](examples/activity.csv) as the transactions. Use an empty output directory to avoid overwriting previous results.

| Record | Expected result |
| --- | --- |
| DEMO-01 | A $300 deposit and $100 check bring $1,000 to $1,200. Interest adds $0.30. |
| DEMO-02 | No transactions. The $500 balance carries forward. |
| DEMO-03 | No matching account. The $50 deposit appears in the exception report. |

Inspect [the processing logic](services/reconciliation.py) for the sort, merge and duplicate check handling. The 0.025% interest rule is specific to this exercise. Use fictional inputs only.
