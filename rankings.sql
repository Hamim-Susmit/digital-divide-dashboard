-- Each state has equal weight. Ties share a rank.
WITH ranked AS (
  SELECT state, broadband,
         RANK() OVER (ORDER BY broadband DESC) AS rank,
         ROW_NUMBER() OVER (ORDER BY broadband, state) AS position,
         COUNT(*) OVER () AS n
  FROM access
), benchmark AS (
  SELECT AVG(broadband) AS median FROM ranked
  WHERE position IN ((n+1)/2, (n+2)/2)
)
SELECT state, broadband, rank, ROUND(broadband - median, 3) AS gap_pp
FROM ranked CROSS JOIN benchmark ORDER BY rank, state;
