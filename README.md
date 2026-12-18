# 100 hardened real-city instances (no team model above 0.5)

Date: 2026-12-18. 100 CLIPP instances, one per **real OpenStreetMap city**, none of them a city or street already sent.
Every team model was run on every instance: the best score on any instance is **0.490**, and every
instance has at least one valid solution from a team model.

## How they were made

1. **City pool.** A catalogue of all 11,221 real OSM cities known to the generator (Geofabrik extracts
   downloaded Sep–Oct 2026, 6 continents; every place has an OSM boundary and a wikidata id). `pool_catalogue.csv` lists them.
2. **Balanced shortlist.** The 10 cities already sent (Prishtina, Ulqini, Presheva, Shkupi, Tirana, Ljubljana, Vienna,
   New York, Sydney, Johannesburg) and the 25 places whose boundary overlaps them were removed. 596 cities were then picked,
   25 per continent × size band, spread by country, map distance and size, and built as whole-city instances with the
   same generator as before (seed 42).
3. **Hardening**, identical to the earlier hardened whole-city instances (`data/input/hardened_instances/` in the main repo) (the same code reproduces those headers exactly):
   75 % of street length mandatory (promoted by OSM class: motorway, trunk, primary, secondary, tertiary,
   unclassified, then residential in a fixed hashed order); T = ceil(2.995 × (N/1000)^0.685 h); C = max(2, ceil(√W));
   every vehicle a large truck (L); alpha 0.4.
4. **Score cap.** For each city, the highest score any valid solution could reach (all mandatory streets plus every
   street that raises the score). Only cities with a cap ≤ 0.49 were kept; caps here are 0.459–0.490.
5. **Draw of 100**, seeded and repeatable: 25 per size band, 16–17 per continent, 31 countries, no two cities
   overlapping. Cities that are provably impossible (a mandatory street whose depot round trip exceeds T) were excluded.
6. **Novelty.** For every city: its `instance.txt` hash and a numbering-free hash match none of the 40 sent instance files
   or the 145 earlier district instances, and **0 %** of its streets (as OSM node pairs) appear in any sent instance.
7. **Model runs.** All 11 solvers on `main` (greedy, preprocessing, recursive, recursive-enum, dp-simple, dp-memo,
   dp-memo-ls, greedy-lookahead, beam-search, divide-conquer, bidirectional), 15-minute cap each, checked with
   `clipp/validator.py` and scored with `clipp/scoring.py`. Raw results: `results_hardened_100.csv` (1,100 runs).
   18 cities from the first draw had no valid solution from any model (14 provably impossible) and were replaced by the
   next city of the same continent and size band; their runs are not in the CSV.

Size bands by junction count: small 150–1,000, medium 1,000–5,000, large 5,000–10,000, metropolis 10,000–150,000.

| Continent | Small | Medium | Large | Metropolis | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Europe | 5 | 4 | 4 | 4 | 17 |
| Asia | 4 | 5 | 4 | 4 | 17 |
| Africa | 4 | 4 | 5 | 4 | 17 |
| South America | 4 | 4 | 4 | 5 | 17 |
| North America | 4 | 4 | 4 | 4 | 16 |
| Oceania | 4 | 4 | 4 | 4 | 16 |

## Results per model

| Model | Valid | Failed | Timeout | Highest score |
| --- | ---: | ---: | ---: | ---: |
| greedy | 77 | 23 | 0 | 0.453 |
| preprocessing | 77 | 23 | 0 | 0.453 |
| recursive | 100 | 0 | 0 | 0.484 |
| recursive-enum | 100 | 0 | 0 | 0.485 |
| dp-simple | 98 | 2 | 0 | 0.490 |
| dp-memo | 100 | 0 | 0 | 0.490 |
| dp-memo-ls | 96 | 0 | 4 | 0.489 |
| greedy-lookahead | 73 | 19 | 8 | 0.490 |
| beam-search | 75 | 25 | 0 | 0.489 |
| divide-conquer | 88 | 11 | 1 | 0.490 |
| bidirectional | 0 | 100 | 0 | – |

The cap is structural, so the best models sit just below it (0.46–0.49): the instances separate models mainly by
whether they find a valid solution and how fast, not by score.

## The 100 cities

| City | Country | Continent | Band | Junctions | Streets | Vehicles | T (s) | Cap | Best score | Valid models | Folder |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Ferrières | BE | Europe | small | 222 | 247 | 3 | 3,846 | 0.482 | 0.482 | 5/11 | instances/BE-Ferrieres/ |
| Tepelena | AL | Europe | small | 233 | 283 | 3 | 3,976 | 0.477 | 0.477 | 10/11 | instances/AL-Tepelena/ |
| Castletownbere | IE | Europe | small | 279 | 296 | 2 | 4,498 | 0.463 | 0.463 | 10/11 | instances/IE-Castletownbere/ |
| Bösingfeld | DE | Europe | small | 542 | 611 | 4 | 7,088 | 0.487 | 0.487 | 10/11 | instances/DE-Bosingfeld/ |
| Bačka Topola | RS | Europe | small | 999 | 1,267 | 6 | 10,775 | 0.472 | 0.472 | 7/11 | instances/RS-Backa-Topola/ |
| Strumica | MK | Europe | medium | 1,023 | 1,340 | 7 | 10,952 | 0.487 | 0.487 | 10/11 | instances/MK-Strumica/ |
| Harelbeke | BE | Europe | medium | 1,651 | 1,955 | 7 | 15,201 | 0.481 | 0.481 | 9/11 | instances/BE-Harelbeke/ |
| Tralee | IE | Europe | medium | 3,654 | 4,225 | 8 | 26,194 | 0.474 | 0.474 | 10/11 | instances/IE-Tralee/ |
| Wiener Neustadt | AT | Europe | medium | 4,817 | 6,053 | 12 | 31,653 | 0.483 | 0.483 | 10/11 | instances/AT-Wiener-Neustadt/ |
| Hohenems | AT | Europe | large | 5,867 | 6,163 | 8 | 36,230 | 0.487 | 0.487 | 10/11 | instances/AT-Hohenems/ |
| Drogheda | IE | Europe | large | 7,185 | 7,606 | 8 | 41,625 | 0.483 | 0.483 | 10/11 | instances/IE-Drogheda/ |
| Maastricht | NL | Europe | large | 8,340 | 10,653 | 23 | 46,100 | 0.481 | 0.481 | 10/11 | instances/NL-Maastricht/ |
| Novi Sad | RS | Europe | large | 8,954 | 10,971 | 20 | 48,399 | 0.483 | 0.483 | 10/11 | instances/RS-Novi-Sad/ |
| Leeuwarden | NL | Europe | metropolis | 12,401 | 14,620 | 18 | 60,495 | 0.484 | 0.484 | 10/11 | instances/NL-Leeuwarden/ |
| Belgrade | RS | Europe | metropolis | 38,864 | 46,464 | 56 | 132,294 | 0.483 | 0.483 | 9/11 | instances/RS-Belgrade/ |
| Dortmund | DE | Europe | metropolis | 54,353 | 60,904 | 44 | 166,467 | 0.484 | 0.484 | 10/11 | instances/DE-Dortmund/ |
| Cork | IE | Europe | metropolis | 73,691 | 76,813 | 30 | 205,059 | 0.482 | 0.482 | 10/11 | instances/IE-Cork/ |
| Dongyin Town | TW | Asia | small | 173 | 194 | 3 | 3,242 | 0.477 | 0.477 | 5/11 | instances/TW-Dongyin-Town/ |
| Sunhe | CN | Asia | small | 604 | 863 | 7 | 7,634 | 0.482 | 0.482 | 7/11 | instances/CN-Sunhe/ |
| Nagatoro | JP | Asia | small | 736 | 923 | 5 | 8,740 | 0.484 | 0.484 | 6/11 | instances/JP-Nagatoro/ |
| Kiryat Malachi | IL | Asia | small | 904 | 1,084 | 5 | 10,062 | 0.486 | 0.486 | 10/11 | instances/IL-Kiryat-Malachi/ |
| Luye | TW | Asia | medium | 1,026 | 1,358 | 9 | 10,974 | 0.481 | 0.481 | 5/11 | instances/TW-Luye/ |
| Changyang | CN | Asia | medium | 2,197 | 2,954 | 16 | 18,487 | 0.479 | 0.479 | 10/11 | instances/CN-Changyang/ |
| Galle | LK | Asia | medium | 2,610 | 3,015 | 9 | 20,802 | 0.481 | 0.481 | 10/11 | instances/LK-Galle/ |
| Ibaraki | JP | Asia | medium | 3,344 | 4,252 | 13 | 24,651 | 0.486 | 0.486 | 10/11 | instances/JP-Ibaraki/ |
| Ashdod | IL | Asia | medium | 4,895 | 6,367 | 17 | 32,003 | 0.487 | 0.487 | 10/11 | instances/IL-Ashdod/ |
| Netanya | IL | Asia | large | 5,077 | 6,827 | 20 | 32,813 | 0.482 | 0.482 | 10/11 | instances/IL-Netanya/ |
| Seocheon-eup | KR | Asia | large | 5,706 | 7,215 | 22 | 35,546 | 0.486 | 0.486 | 10/11 | instances/KR-Seocheon-eup/ |
| Katori | JP | Asia | large | 9,486 | 12,174 | 22 | 50,351 | 0.483 | 0.483 | 10/11 | instances/JP-Katori/ |
| Polonnaruwa | LK | Asia | large | 9,650 | 11,973 | 30 | 50,945 | 0.487 | 0.487 | 5/11 | instances/LK-Polonnaruwa/ |
| Beersheba | IL | Asia | metropolis | 10,918 | 13,978 | 25 | 55,441 | 0.480 | 0.480 | 10/11 | instances/IL-Beersheba/ |
| Gimhae | KR | Asia | metropolis | 14,628 | 19,161 | 40 | 67,741 | 0.481 | 0.481 | 10/11 | instances/KR-Gimhae/ |
| Gampaha | LK | Asia | metropolis | 64,164 | 72,594 | 60 | 186,507 | 0.484 | 0.484 | 10/11 | instances/LK-Gampaha/ |
| Yokohama | JP | Asia | metropolis | 142,690 | 185,923 | 101 | 322,448 | 0.485 | 0.485 | 9/11 | instances/JP-Yokohama/ |
| Borg El Arab Industrial Zone | EG | Africa | small | 311 | 413 | 5 | 4,845 | 0.464 | 0.464 | 6/11 | instances/EG-Borg-El-Arab-Industrial-Zone/ |
| Jamaat Shaim | MA | Africa | small | 385 | 541 | 4 | 5,608 | 0.464 | 0.464 | 4/11 | instances/MA-Jamaat-Shaim/ |
| Gansbaai | ZA | Africa | small | 667 | 915 | 5 | 8,171 | 0.483 | 0.483 | 9/11 | instances/ZA-Gansbaai/ |
| New Matmata | TN | Africa | small | 679 | 974 | 6 | 8,271 | 0.484 | 0.484 | 7/11 | instances/TN-New-Matmata/ |
| Despatch | ZA | Africa | medium | 1,033 | 1,402 | 7 | 11,025 | 0.476 | 0.476 | 10/11 | instances/ZA-Despatch/ |
| Guercif | MA | Africa | medium | 2,786 | 3,999 | 9 | 21,753 | 0.486 | 0.486 | 10/11 | instances/MA-Guercif/ |
| Denu | GH | Africa | medium | 2,787 | 3,436 | 13 | 21,758 | 0.485 | 0.485 | 6/11 | instances/GH-Denu/ |
| El Quseir | EG | Africa | medium | 3,968 | 6,095 | 14 | 27,716 | 0.483 | 0.483 | 10/11 | instances/EG-El-Quseir/ |
| Somerset West | ZA | Africa | large | 5,235 | 6,451 | 14 | 33,509 | 0.481 | 0.481 | 10/11 | instances/ZA-Somerset-West/ |
| Houmt Souk | TN | Africa | large | 6,027 | 7,602 | 18 | 36,904 | 0.486 | 0.486 | 10/11 | instances/TN-Houmt-Souk/ |
| Wa | GH | Africa | large | 7,464 | 10,211 | 19 | 42,726 | 0.481 | 0.481 | 10/11 | instances/GH-Wa/ |
| Safi | MA | Africa | large | 9,052 | 13,291 | 19 | 48,761 | 0.484 | 0.484 | 10/11 | instances/MA-Safi/ |
| El Arish | EG | Africa | large | 9,961 | 15,197 | 33 | 52,064 | 0.485 | 0.485 | 10/11 | instances/EG-El-Arish/ |
| Prampram | GH | Africa | metropolis | 12,103 | 15,912 | 24 | 59,496 | 0.482 | 0.482 | 10/11 | instances/GH-Prampram/ |
| Casablanca | MA | Africa | metropolis | 50,162 | 72,503 | 77 | 157,564 | 0.483 | 0.483 | 10/11 | instances/MA-Casablanca/ |
| Beni Suef | EG | Africa | metropolis | 59,953 | 80,862 | 86 | 178,033 | 0.486 | 0.486 | 9/11 | instances/EG-Beni-Suef/ |
| Pretoria | ZA | Africa | metropolis | 139,090 | 182,475 | 117 | 316,853 | 0.483 | 0.483 | 9/11 | instances/ZA-Pretoria/ |
| Cuchilla Alta | UY | South America | small | 163 | 247 | 3 | 3,113 | 0.459 | 0.459 | 9/11 | instances/UY-Cuchilla-Alta/ |
| Vallemí | PY | South America | small | 266 | 415 | 4 | 4,353 | 0.487 | 0.487 | 10/11 | instances/PY-Vallemi/ |
| Puerto Baquerizo Moreno | EC | South America | small | 400 | 591 | 4 | 5,756 | 0.475 | 0.475 | 10/11 | instances/EC-Puerto-Baquerizo-Moreno/ |
| Tupungato | AR | South America | small | 488 | 701 | 5 | 6,596 | 0.487 | 0.487 | 10/11 | instances/AR-Tupungato/ |
| Puerto San Julián | AR | South America | medium | 1,202 | 1,902 | 9 | 12,231 | 0.481 | 0.481 | 9/11 | instances/AR-Puerto-San-Julian/ |
| San Andrés | CO | South America | medium | 1,362 | 1,615 | 7 | 13,324 | 0.490 | 0.490 | 9/11 | instances/CO-San-Andres/ |
| Ciudad de la Costa | UY | South America | medium | 3,924 | 6,052 | 21 | 27,505 | 0.483 | 0.483 | 10/11 | instances/UY-Ciudad-de-la-Costa/ |
| Lima | PE | South America | medium | 4,925 | 6,461 | 19 | 32,137 | 0.484 | 0.484 | 10/11 | instances/PE-Lima/ |
| Rio Grande | AR | South America | large | 5,172 | 7,967 | 23 | 33,232 | 0.486 | 0.486 | 10/11 | instances/AR-Rio-Grande/ |
| Sogamoso | CO | South America | large | 5,441 | 6,947 | 17 | 34,407 | 0.487 | 0.487 | 10/11 | instances/CO-Sogamoso/ |
| Chosica | PE | South America | large | 6,895 | 9,183 | 19 | 40,467 | 0.484 | 0.484 | 10/11 | instances/PE-Chosica/ |
| Capiatá | PY | South America | large | 9,226 | 12,910 | 22 | 49,401 | 0.486 | 0.486 | 10/11 | instances/PY-Capiata/ |
| Comodoro Rivadavia | AR | South America | metropolis | 18,107 | 25,430 | 39 | 78,402 | 0.485 | 0.485 | 10/11 | instances/AR-Comodoro-Rivadavia/ |
| Cúcuta | CO | South America | metropolis | 19,123 | 26,478 | 39 | 81,389 | 0.482 | 0.482 | 10/11 | instances/CO-Cucuta/ |
| Coronel Oviedo | PY | South America | metropolis | 19,980 | 27,225 | 68 | 83,871 | 0.483 | 0.483 | 5/11 | instances/PY-Coronel-Oviedo/ |
| Montevideo | UY | South America | metropolis | 24,179 | 35,944 | 56 | 95,578 | 0.484 | 0.484 | 10/11 | instances/UY-Montevideo/ |
| Quito | EC | South America | metropolis | 92,540 | 114,725 | 105 | 239,682 | 0.484 | 0.484 | 9/11 | instances/EC-Quito/ |
| Boonville | US | North America | small | 188 | 218 | 3 | 3,432 | 0.466 | 0.466 | 5/11 | instances/US-Boonville/ |
| Kantunilkín | MX | North America | small | 355 | 573 | 4 | 5,305 | 0.486 | 0.486 | 6/11 | instances/MX-Kantunilkin/ |
| Maywood | US | North America | small | 652 | 862 | 5 | 8,044 | 0.489 | 0.489 | 10/11 | instances/US-Maywood/ |
| Medina | US | North America | small | 748 | 991 | 5 | 8,838 | 0.479 | 0.479 | 10/11 | instances/US-Medina/ |
| Long Beach | US | North America | medium | 1,087 | 1,687 | 8 | 11,417 | 0.479 | 0.479 | 10/11 | instances/US-Long-Beach/ |
| Signal Hill | US | North America | medium | 1,763 | 2,268 | 7 | 15,900 | 0.480 | 0.480 | 9/11 | instances/US-Signal-Hill/ |
| Mapastepec | MX | North America | medium | 3,164 | 4,145 | 17 | 23,734 | 0.482 | 0.482 | 5/11 | instances/MX-Mapastepec/ |
| Bedford | CA | North America | medium | 3,168 | 3,998 | 9 | 23,755 | 0.476 | 0.476 | 10/11 | instances/CA-Bedford/ |
| Chino Hills | US | North America | large | 5,208 | 6,715 | 15 | 33,391 | 0.484 | 0.484 | 10/11 | instances/US-Chino-Hills/ |
| Las Margaritas | MX | North America | large | 7,566 | 10,580 | 23 | 43,125 | 0.485 | 0.485 | 5/11 | instances/MX-Las-Margaritas/ |
| Vacaville | US | North America | large | 9,483 | 12,770 | 21 | 50,340 | 0.486 | 0.486 | 10/11 | instances/US-Vacaville/ |
| Dartmouth | CA | North America | large | 9,878 | 12,788 | 23 | 51,767 | 0.483 | 0.483 | 10/11 | instances/CA-Dartmouth/ |
| Southold | US | North America | metropolis | 10,390 | 12,379 | 18 | 53,590 | 0.484 | 0.484 | 10/11 | instances/US-Southold/ |
| Puerto Vallarta | MX | North America | metropolis | 13,714 | 19,350 | 29 | 64,813 | 0.483 | 0.483 | 10/11 | instances/MX-Puerto-Vallarta/ |
| Mérida | MX | North America | metropolis | 51,432 | 75,487 | 83 | 160,286 | 0.484 | 0.484 | 9/11 | instances/MX-Merida/ |
| San Diego | US | North America | metropolis | 99,394 | 129,191 | 108 | 251,705 | 0.484 | 0.484 | 9/11 | instances/US-San-Diego/ |
| Diamond Harbour | NZ | Oceania | small | 217 | 234 | 3 | 3,786 | 0.468 | 0.468 | 6/11 | instances/NZ-Diamond-Harbour/ |
| Gloucester | AU | Oceania | small | 596 | 714 | 5 | 7,564 | 0.472 | 0.472 | 6/11 | instances/AU-Gloucester/ |
| Flaxmere | NZ | Oceania | small | 671 | 832 | 5 | 8,204 | 0.486 | 0.486 | 10/11 | instances/NZ-Flaxmere/ |
| Lakes Entrance | AU | Oceania | small | 683 | 850 | 5 | 8,304 | 0.477 | 0.477 | 6/11 | instances/AU-Lakes-Entrance/ |
| Colac | AU | Oceania | medium | 1,044 | 1,382 | 6 | 11,105 | 0.483 | 0.483 | 10/11 | instances/AU-Colac/ |
| Mount Maunganui | NZ | Oceania | medium | 2,021 | 2,495 | 7 | 17,459 | 0.477 | 0.477 | 10/11 | instances/NZ-Mount-Maunganui/ |
| Armidale | AU | Oceania | medium | 3,610 | 4,290 | 11 | 25,978 | 0.479 | 0.479 | 10/11 | instances/AU-Armidale/ |
| Invercargill | NZ | Oceania | medium | 4,652 | 5,879 | 18 | 30,906 | 0.478 | 0.478 | 10/11 | instances/NZ-Invercargill/ |
| Porirua | NZ | Oceania | large | 5,912 | 6,747 | 12 | 36,420 | 0.480 | 0.480 | 10/11 | instances/NZ-Porirua/ |
| Wagga Wagga | AU | Oceania | large | 8,919 | 11,082 | 29 | 48,269 | 0.483 | 0.483 | 5/11 | instances/AU-Wagga-Wagga/ |
| Suva | FJ | Oceania | large | 9,564 | 10,567 | 25 | 50,634 | 0.483 | 0.483 | 5/11 | instances/FJ-Suva/ |
| Napier | NZ | Oceania | large | 9,783 | 10,999 | 16 | 51,425 | 0.487 | 0.487 | 10/11 | instances/NZ-Napier/ |
| Whangārei | NZ | Oceania | metropolis | 10,151 | 11,378 | 23 | 52,743 | 0.482 | 0.482 | 5/11 | instances/NZ-Whangarei/ |
| Ba | FJ | Oceania | metropolis | 11,740 | 13,236 | 28 | 58,267 | 0.485 | 0.485 | 5/11 | instances/FJ-Ba/ |
| Ballarat | AU | Oceania | metropolis | 14,536 | 19,008 | 33 | 67,449 | 0.481 | 0.481 | 10/11 | instances/AU-Ballarat/ |
| Christchurch | NZ | Oceania | metropolis | 47,395 | 54,426 | 42 | 151,558 | 0.484 | 0.484 | 10/11 | instances/NZ-Christchurch/ |

## Files

- `instances/<Country>-<City>/instance.txt`: the CLIPP instance.
- `instances/<Country>-<City>/instance.json`: OSM city and boundary ids, continent, band, hardening values, cap, hashes, OSM node id
  per junction, OSM way and highway class per street.
- `catalog.json`, `results_hardened_100.csv`, `pool_catalogue.csv`.

## Caveats

- 25 metropolises exceed the official validator limits (10,000 junctions, 100 vehicles), as the earlier whole-city
  instances did; the other 75 are within them. The official validator batch was not run.
- Alpha 0.4 and an all-L fleet are the same departure from the original instances as in the earlier hardened instances.
- `scripts/` holds the pipeline (pool_catalogue → preselect → build_city/harden → draw → export → run_models/run_one).
  They run against the OSM generator (`clipp_osm`) and the team solvers (`clipp`) of the main project, whose paths are
  set at the top of each script; the city pool itself (about 600 built cities) is not in this repo.

© OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright
