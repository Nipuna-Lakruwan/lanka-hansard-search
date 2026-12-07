<!--
  File: EXAMPLES.md
  Author: Nipuna Lakruwan
  Date: 2026-12-08
  Description: Real example queries against the built index, showing cross-language
               retrieval (an English query surfaces Sinhala and Tamil records, and
               a Sinhala query surfaces English and Tamil ones).
-->

# Example searches

Run after building the index (`python src/build_index.py`). Each result line shows the
sitting date and where the passage ranked in the dense (semantic) and BM25 (keyword)
lists before fusion. These are trimmed from real output; your snippets will match.

## English query surfaces the Sinhala and Tamil record

```
$ python src/search.py "fuel price increase"

[2026-01-06]  (dense#1, bm25#10)
   ... Fuel Type Quantity of Fuel Price (Rs.) (per litre) Amount Paid (Rs.) ...

[2025-11-19]  (dense#2, bm25#9)
   ... the monthly fuel allowance had been paid based on the prevailing fuel price
   for the respective vehicles. ... ගරු සුජීව දිසානායක මහතා ...

[2024-12-17]  (dense#16, bm25#1)
   ... asked the Minister of Energy: ... the number of times the price of fuel was
   revised from 21.10.2024 to 30.11.2024 ...

[2026-11-12]  (dense#4, bm25#19)
   ... total fuel import expenditure increased to US Dollars 4,487 million by
   September, 2026 compared to US Dollars 4,042 million ...
```

## Sinhala query surfaces the English and Tamil record

```
$ python src/search.py "අධ්‍යාපනය"      # "education"

[2025-03-18]  (dense#1, bm25#-)
   ... Vocational Education [Col. 2843] ... அறிவிப்புகள்: பாராளுமன்றக் ...

[2024-07-09]  (dense#-, bm25#1)
   ... ප්‍රාථමික අධ්‍යාපනය ගැන කළා අධ්‍යාපන අමාත්‍යාංශය යටතේ ...

[2025-10-22]  (dense#2, bm25#-)
   ... Vocational Education) ... ක්‍රියාත්මක කිරීම සඳහා ...
```

The `dense#-` / `bm25#-` marks show the two retrievers disagreeing: the semantic model
and the keyword index each surface passages the other misses, and reciprocal rank fusion
keeps the best of both.
