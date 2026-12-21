# Power BI Desktop project

Download [Broadband.zip](Broadband.zip), extract both folders beside the .pbip file, and open Broadband.pbip in Power BI Desktop with project and enhanced report support enabled. Select **Refresh** and use anonymous web access to raw.githubusercontent.com for the two public CSVs. The ZIP contains the model definition and four report pages. It has no cached user credentials or imported dataset.

- Subscription trends compares overlapping survey windows. The year is the period end.
- Rural and urban counties shows the under-$20,000 subscription rate and overall adoption in the latest release.
- Outreach screening shows the balanced score. Select True under reliable_screen, then sort the score descending.
- Device and access indicators compares cellular-only subscriptions and no internet access.

County filters Survey by five-character FIPS. The measures sum counts for the latest period in context before dividing, preventing double counting across overlapping releases. Context, clusters, eligibility and priority belong to 2020–2024. County names can repeat across states, so filter state or FIPS.

Recreate the files with `python powerbi/build.py`. JSON schema checks and model-to-visual bindings were verified. Desktop refresh and rendering have not been tested here.
