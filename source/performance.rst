Performance
===========

Performance spreadsheet
-----------------------

The requested detailed performance attribution spreadsheets are attached separately. We also attach standardized performance reports from QuantConnect for each run.   We give a simpler view of performance here.  This strategy highly underperformed SPY during both periods, but produced a positive return also.   This we attribute to alpha, since we subtracted out the SPY-ish component by construction.

We were only able to run in-sample due to technical difficulties with the out of sample data.

The in sample period was 27DEC17 to 31JUL24

* AUM: $100MM
* Return on AUM:
    * Strategy performance over the period: 4.51%
    * Adjusted SPY close 27DEC17: 239.50
    * Adjusted SPY close 31JUL24: 549.13
    * Change in adjusted close: 309.63
    * Benchmark SPY performance over the period: 129%
    * Performance improvement over benchmark: -124.8%
* Orders: 1705
* Sharpe Ratio: -0.123
* Calmar Ratio: 6.69
* Fees: $794,464
* Net profit: $4.5MM
* Fees as % of net profit: 17.6%

The following display shows the P&L of the algo:

.. image:: insample.png
  :width: 700

