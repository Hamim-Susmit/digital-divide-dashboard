# The digital divide across 50 U.S. states

Where does household broadband adoption lag, and how does it vary with income, poverty and education? Explore a state map, sort the rankings, or compare states across 11 indicators.

**Data status** — Exploratory snapshot. The original extract has no documented survey year, source query, denominators or margins of error. Use the results for a portfolio demonstration only.

## Findings

| Household broadband | Share | Gap from state median |
| --- | ---: | ---: |
| Washington | 92.96% | +3.59 pp |
| Median of 50 states | 89.37% | — |
| Mississippi | 81.89% | −7.48 pp |

The spread is **11.07 percentage points**. Mississippi, New Mexico and West Virginia have the three lowest recorded shares. Before prioritizing outreach, check the source definitions and compare household counts, prices and service availability within those states. A subscription measure alone cannot identify the barrier.

| State indicator | Pearson correlation with broadband share |
| --- | ---: |
| Median household income | +0.866 |
| Poverty rate | −0.835 |
| Bachelor’s degree or higher | +0.736 |

Each state contributes one observation. The median gives equal weight to each state. The correlations describe geographic associations and cannot establish causality or individual household behavior. Small rank differences may reflect sampling error.

[Full rankings](rankings.csv) · [SQL calculation](rankings.sql) · [Python analysis](analysis.py)

## Explore locally

Download and extract this repository, then open **index.html** in a browser. No server, external scripts or API keys are needed. Keep the static directory alongside the page.

1. Select an indicator to update the map, range and rankings. Darker teal means a higher value.
2. Click a state or use the searchable ranking buttons. Select additional states to compare all indicators below the map.
3. Toggle the sort order or clear the comparison. The CSV download always contains broadband rankings.

## Reproduce

Run from the project root with Python 3.10 or newer. The analysis uses only the standard library.

```sh
python -m unittest
python analysis.py
python app.py
```

The optional local server listens on http://127.0.0.1:8000. Edit templates/index.html and run the build again to regenerate index.html. The build embeds the local map geometry and approved values for offline use. SQLite assigns rank 1 to the highest share, preserves ties and calculates gaps against the median of the two middle values.

For browser checks, install Playwright with `python -m pip install playwright`, then run `python -m playwright install chromium` and `python browser_test.py`. The script checks desktop and mobile layouts and saves two screenshots.

## Data audit

- [Original CSV](static/D_T_with_state_id.csv) and [projected state boundaries](static/states-albers-10m.json) are preserved. The build checks state names, postal codes and geographic IDs against the map and requires all 50 states exactly once. DC and territories are outside this sample.
- The original school non-enrollment field spans 77.01% to 85.96%. Its denominator is unknown. It is excluded from the dashboard and analysis. Reversing the percentages would introduce another unsupported assumption.
- Published indicators must be finite and nonnegative. Percentage values cannot exceed 100. These checks establish structural consistency only.
- Alabama’s income value matches the Census Bureau’s 2019–2023 QuickFacts figure of $62,027. A single match cannot establish the vintage of the full file. For a source rebuild, reconcile [Census QuickFacts](https://www.census.gov/quickfacts/fact/table/AL/PST045222), [ACS subscription counts](https://api.census.gov/data/2023/acs/acs5/groups/B28002.html) and age-specific enrollment counts against a dated extract before making policy claims.
