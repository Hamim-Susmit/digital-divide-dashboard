# County broadband adoption and outreach priorities

## Decision

Use two lists when deciding where to investigate adoption barriers. A rate-first list highlights counties where exclusion is widespread. A count-first list identifies places where outreach can potentially reach more households. Check local subscription prices, service availability, language access and program costs before committing funds. The atlas cannot identify addresses or determine whether a household needs new infrastructure.

## Evidence and denominators

The [source manifest](../site/atlas/data/sources.json) lists ten U.S. Census Bureau downloads and their SHA-256 digests. The [extraction code](../atlas/prepare.py) reads the table-based ACS summary files, keeps county geography 050 for the 50 states and DC, preserves five-digit FIPS and rejects missing or duplicate geographic keys. All three releases match the same 3,144 codes. Codes alone cannot establish exact historical boundary stability. The separate [legacy state analysis](methodology.md) contributes no observations.

| Source | Calculation and population |
| --- | --- |
| [B28002](https://api.census.gov/data/2024/acs/acs5/groups/B28002.html) | All households E001. Broadband of any type E004, cellular-only E006, no internet access E013. M001 and M004 give published 90% count margins. |
| [B28004](https://api.census.gov/data/2024/acs/acs5/groups/B28004.html) | Under $20,000 households E002 + E006. Subscribing households in these two brackets E004 + E008. Remaining income brackets use the complement of those counts. |
| [B28001](https://api.census.gov/data/2024/acs/acs5/groups/B28001.html) | No computer E011 / all households E001. The ACS includes smartphones as computers. |
| [B19013](https://api.census.gov/data/2024/acs/acs5/groups/B19013.html) | E001 median household income in 2024 dollars. De Baca County, NM has no usable estimate. |
| [B17001](https://api.census.gov/data/2024/acs/acs5/groups/B17001.html) | Below poverty E002 / people for whom poverty status is determined E001. |
| [B15003](https://api.census.gov/data/2024/acs/acs5/groups/B15003.html) | Bachelor’s or higher E022 through E025 / population aged 25 and older E001. |
| [2020 Census urban and rural populations](https://www.census.gov/programs-surveys/geography/guidance/geo-areas/urban-rural.html) | At least 50% rural population defines the rural group here. Nine Connecticut planning regions have no matching 2020 code and remain unclassified. These groups describe counties, not individual households. |
| [2024 county cartographic file](https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_5m.zip) | Generalized 1:5 million polygons. WGS 84 export with repaired geometries. Use for regional patterns only. |

Household-weighted adoption equals total subscribers divided by total households in the selected counties. Counts below are sums of county estimates. Releases overlap and should never be added together. Each period contains five years of responses.

| ACS window | Households | Without broadband | Weighted adoption |
| --- | ---: | ---: | ---: |
| 2018–2022 | 125,736,353 | 14,652,439 | 88.35% |
| 2019–2023 | 127,482,865 | 13,115,603 | 89.71% |
| 2020–2024 | 129,227,496 | 11,654,423 | 90.98% |

The endpoints differ by 2.63 percentage points and share three survey years. This is a descriptive comparison. Annual growth and statistical significance of the change cannot be inferred. The change layer always uses 2018–2022 as baseline.

## Where the gap is concentrated

| County group | Counties | Households | Without broadband | Adoption |
| --- | ---: | ---: | ---: | ---: |
| Majority rural | 2,008 | 18,552,365 | 2,626,003 | 85.85% |
| Majority urban | 1,127 | 109,241,124 | 8,916,253 | 91.84% |
| Unclassified | 9 | 1,434,007 | 112,167 | 92.18% |

A six-point rural disadvantage coexists with 76.5% of the total household gap in mostly urban counties. Los Angeles County illustrates the difference. Its 92.99% subscription rate exceeds the national aggregate, yet 239,580 households lack a subscription. In Washington County, Mississippi, 50.20% subscribe and the absolute gap is 8,522 households.

Among 14,663,127 households earning under $20,000, 10,997,146 subscribe (75.00%). The corresponding share at or above $20,000 is 93.03%. These are household income brackets within the same ACS table universe. They do not identify a causal price effect. The survey also records 14,818,703 cellular-only households and 8,407,267 with no internet. Cellular-only households count as broadband subscribers, while the broader subscription gap includes households with other forms of access.

## Spatial evidence

The [neighbor graph](../site/atlas/data/neighbors.csv) contains 9,120 undirected pairs with touching boundaries, including point contacts. Six counties have no neighbors on this map. They remain in totals and are excluded from both spatial tests. This graph reflects generalized geography, which can change apparent adjacency near coastlines.

- **Global Moran’s I = 0.4638** for 3,138 county subscription rates using row-standardized weights without self-links. None of 999 seeded permutations reached the observed statistic. The one-sided pseudo-p is 0.001 using the plus-one correction. Counties carry equal weight before spatial weighting.
- **Getis–Ord Gi\*** uses binary weights including the focal county. Two-sided normal approximation p-values receive Benjamini–Hochberg adjustment at 5%. There are 216 counties in low-adoption clusters, 114 in high-adoption clusters and 2,808 without a detected signal. These are county counts, not numbers of distinct clusters.
- The 216 low-cluster counties represent 400,655 households without broadband. Georgia contributes 41 counties, Mississippi 35 and Louisiana 21. A cluster flags local concentration, not causation. The tests treat ACS estimates as measured values and do not propagate sampling error. Overlapping neighborhoods and small samples warrant local validation.

## Adjusted associations

An unweighted county OLS model uses state fixed effects and standard errors clustered by state. It includes 3,134 complete observations in 50 state-level groups including DC, with adjusted R² of 0.5845. Connecticut planning regions lack rural shares, and one New Mexico county lacks income. The outcome is subscription percentage. Coefficients compare counties within states holding other included variables fixed.

| Predictor change | Estimated percentage points | 95% interval |
| --- | ---: | ---: |
| Double median income | +6.46 | +5.22 to +7.70 |
| 10 points more poverty | −1.18 | −1.86 to −0.49 |
| 10 points more bachelor’s attainment | +0.64 | +0.28 to +1.00 |
| 10 points more rural population | −0.48 | −0.57 to −0.39 |

Income is log base two. Confidence intervals use a cluster-adjusted t reference. Unobserved service availability, cost, age structure, measurement error and spatial dependence across state lines limit interpretation. This model is descriptive. It has no out-of-sample performance claim.

## Uncertainty and sensitivity

For subscriber share p and household count H, the approximate 90% margin in percentage points is 100 × sqrt(M004² − p² × M001²) / H. A negative radicand uses addition under the ratio approximation. A computed zero can occur at 100% adoption and does not imply certainty. [Census guidance](https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2018_Instructions_for_Stat_Testing_ACS.pdf) describes derived margins. Context indicators and group totals do not display propagated margins.

The model ranks the unsubscribed share and unsubscribed count separately across all counties using average tied percentile ranks. Scores are 100 times the weighted mean of those fractions. The screening list excludes 266 counties with margins over five percentage points, leaving 2,878. This analyst-selected threshold can disadvantage small counties. Review excluded areas separately. The web map displays all eligible scores, with a national top-50 comparison below it.

| Scenario | Share / count weights | Majority rural in top 50 | Households without broadband in top 50 | Shared with balanced |
| --- | --- | ---: | ---: | ---: |
| Rate first | 80 / 20 | 40 | 210,600 | 34 |
| Balanced | 50 / 50 | 30 | 270,192 | 50 |
| Count first | 20 / 80 | 15 | 977,565 | 25 |

The count-first list includes 4.64 times as many households without a subscription as the rate-first list. Only half the balanced list survives the switch to count-first. A team should agree on its objective before choosing counties. San Juan County, NM and Washington County, MS lead the balanced list. The counts are neither projected conversions nor returns on investment.

[Reproducible calculations](../atlas/analyze.py) · [Model results](../site/atlas/data/summary.json) · [PostGIS queries](../sql/counties.sql)
