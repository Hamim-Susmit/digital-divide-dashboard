# Historical state snapshot · Data quality and interpretation

- [Original CSV](../data/raw/states.csv) and [projected state boundaries](../data/raw/states-albers-10m.json) are preserved. The build checks state names, postal codes and geographic IDs against the map and requires all 50 states exactly once. DC and territories are outside this sample.
- The original school non-enrollment field spans 77.01% to 85.96%. Its denominator is unknown. It is excluded from the dashboard and analysis. Reversing the percentages would introduce another unsupported assumption.
- Published indicators must be finite and nonnegative. Percentage values cannot exceed 100. These checks establish structural consistency only.
- Alabama’s income value matches the Census Bureau’s 2019–2023 QuickFacts figure of $62,027. A single match cannot establish the vintage of the full file. For a source rebuild, reconcile [Census QuickFacts](https://www.census.gov/quickfacts/fact/table/AL/PST045222), [ACS subscription counts](https://api.census.gov/data/2023/acs/acs5/groups/B28002.html) and age-specific enrollment counts against a dated extract before making policy claims.

## Calculations

The unit of observation is a state. The 50 rows have equal weight. The two middle broadband values in ascending order determine the median. The SQL query uses RANK so tied states share a rank and the next rank skips the tied positions. The dashboard recalculates ranks for the chosen indicator. Its search box filters the list while preserving statewide ranks.

The map scale spans the minimum and maximum of the active indicator. Each axis in the comparison chart scales separately across all states. A high position always means a higher numeric value, including for poverty. Use the table for exact values.

Python computes Pearson correlations between the broadband share and three measures across the same 50 states.

| Measure | Pearson r |
| --- | ---: |
| Median household income | +0.866 |
| Share below the poverty line | −0.835 |
| Bachelor’s degree or higher | +0.736 |

These state-level relationships cannot establish household behavior, identify a causal effect or explain whether affordability or infrastructure limits adoption. The file lacks margins of error, so small differences in rank should be treated cautiously.

## Updating the data

Record the publisher, survey period, direct source URL, retrieval date, numerator, denominator and units for every indicator. Compare state totals and sample values with the source before changing the field mapping in [analysis.py](../src/analysis.py). Update the snapshot assertions, regenerate the outputs, and review the new findings in both Markdown files. A missing or invalid input fails the build. No synthetic rows are substituted.
