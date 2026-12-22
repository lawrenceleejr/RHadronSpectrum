# JLDG survey: CP-PACS+JLQCD and PACS-CS N_f=2+1 Iwasaki + NP-clover ensembles (2026-12-22)

Read-only survey from ap23. Sources: https://www.jldg.org/ildg-data/CPPACS+JLQCDconfig.html, `.../CPPACS+JLQCDlist.html`,
`.../PACSCSconfig.html`, `.../PACSCSlist.html`, `https://www.jldg.org/DOI/PACS-CS.00000N.html`, DataCite API (prefix 10.34845),
ILDG MDC `https://ildgmdc.jldg.org/ildg/mdc` and FC `https://ildgmdc.jldg.org/ildg/fc`, and the arXiv sources of 0704.1937 and hep-lat/0610050.
I downloaded no full configurations. The only file data fetched was a 20 MiB head and a 224-byte tail of one config, and both have been deleted.

## MDC API (OpenAPI document at `$MDC/api-docs`, apiVersion v2.1.0)
- `GET $MDC/ensemble?id=<urlenc mcu>` returns `{"result":{"aca":..,"xml":"<markovChain ...>"}}` (the full QCDml ensemble XML). `GET $MDC/config?id=<urlenc lfn>` returns the config XML plus a "quick-search" JSON (crc, plaquette, HMC parameters).
- `GET $MDC/config/query?mcu=..&limit=&offset=` returns the LFN list and total. `GET $MDC/{collection}/query?xpath=..` and `/{collection}/match` also exist. QuickSearch is disabled for the ensemble collection.
- `GET $FC/list?lfn=..` returns `surl` = `http://www2.jldg.org/Config/<coll>/RCNF2+1/RC<L>x<T>_B<beta>/Kud<..>Ks<..>/<basename>`. https works too.

## Naming convention
- CP-PACS+JLQCD: `mc://JLDG/CP-PACS+JLQCD/RCNF2+1/RC{L}x{T}_B{1000*beta}Kud{0+5-digit kappa}Ks{..}C{1000*cSW}`,
  e.g. `RC28x56_B2050Kud013560Ks013540C1628`. Kappa is written with 6 characters (0.13560 -> `013560`).
  The LFN is `lfn://JLDG/CP-PACS+JLQCD/RCNF2+1/<ens>-<series>-<traj 6 digits>`, and series are `1`..`4`.
- PACS-CS: kappa uses 8 characters (0.1377 -> `01377000`), e.g. `RC32x64_B1900Kud01377000Ks01364000C1715`. Series are `a,b,c,d,e,gM..kM`.

## Task 1: CP-PACS+JLQCD ensembles (30 in total, 21,260 configs)
All values come from the page. The MDC `config/query` total equals the page total and my LFN count from the list page for **all 30** ensembles.
The stored spacing is **10 trajectories** in every series. The one exception is β=1.90 (0.13580,0.13580) series 1, which has a single 20-gap because traj 002900 is missing.
Size per config: 72 MB (16³×32), 176 MB (20³×40), 675 MB (28³×56). These are MiB of 64-bit big-endian full SU(3) matrices: the measured 28³×56 file is 708,084,600 B.
MD: δτ and N_poly as on the page. Unit trajectory length. The paper's "traj." column is 10× the stored config count.

| β | lattice | c_SW | a[fm] K-in / φ-in (page) | La [fm] |
|---|---|---|---|---|
| 1.83 | 16³×32 | 1.7610 | 0.1209(16) / 0.1219(19) | 1.934(26) |
| 1.90 | 20³×40 | 1.7150 | 0.0982(19) / 0.0983(19) | 1.964(38) |
| 2.05 | 28³×56 | 1.6280 | 0.0685(26) / 0.0687(25) | 1.918(73) |
The paper PRD 78 011502 (Table "lattice spacings") gives different values: K-input 0.1174(23), 0.0970(26), 0.0701(29); φ-input 0.1184(26), 0.0971(25), 0.0702(28); [π,K,φ] 0.1095(25), 0.0936(33), 0.0684(41).
The page's a values match the LAT2006 proceedings era. Quote the paper values when citing.
Columns: ensemble #, κ_ud, κ_s, m_PS/m_V(LL), m_PS/m_V(SS), N_cfg on JLDG, series (number of configs). Each ensemble's MCU suffix is `Kud0<κ_ud*1e5>Ks0<κ_s*1e5>`.
β=1.83 (MCU prefix `RC16x32_B1830`, suffix `C1761`):
| # | κ_ud | κ_s | PS/V LL | PS/V SS | N | series |
|---|---|---|---|---|---|---|
| 1 | 0.13655 | 0.13710 | 0.7772(13) | 0.7522(15) | 700 | 400+100+200 |
| 2 | 0.13710 | 0.13710 | 0.7524(21) | 0.7524(21) | 700 | 140+420+140 |
| 3 | 0.13760 | 0.13710 | 0.7076(18) | 0.7414(17) | 700 | 500+100+100 |
| 4 | 0.13800 | 0.13710 | 0.6629(22) | 0.7365(16) | 800 | 550+250 |
| 5 | 0.13825 | 0.13710 | 0.6213(24) | 0.7343(15) | 800 | 610+190 |
| 6 | 0.13655 | 0.13760 | 0.7769(14) | 0.7235(19) | 700 | 200+500 |
| 7 | 0.13710 | 0.13760 | 0.7448(14) | 0.7128(16) | 860 | 100+200+560 |
| 8 | 0.13760 | 0.13760 | 0.7033(18) | 0.7033(18) | 800 | 100+100+600 |
| 9 | 0.13800 | 0.13760 | 0.6525(23) | 0.6941(20) | 810 | 100+230+480 |
| 10 | 0.13825 | 0.13760 | 0.6083(32) | 0.6884(21) | 810 | 690+120 |
β=1.90 (`RC20x40_B1900`, `C1715`):
| # | κ_ud | κ_s | PS/V LL | PS/V SS | N | series |
|---|---|---|---|---|---|---|
| 11 | 0.13580 | 0.13580 | 0.7673(15) | 0.7673(15) | 500 | 299+201 |
| 12 | 0.13610 | 0.13580 | 0.7435(18) | 0.7647(17) | 600 | 600 |
| 13 | 0.13640 | 0.13580 | 0.7204(19) | 0.7687(15) | 760 | 526+117+117 |
| 14 | 0.13680 | 0.13580 | 0.6701(27) | 0.7673(17) | 800 | 630+95+75 |
| 15 | 0.13700 | 0.13580 | 0.6394(21) | 0.7695(15) | 790 | 400+390 |
| 16 | 0.13580 | 0.13640 | 0.7667(16) | 0.7211(21) | 520 | 270+250 |
| 17 | 0.13610 | 0.13640 | 0.7444(15) | 0.7182(17) | 800 | 600+200 |
| 18 | 0.13640 | 0.13640 | 0.7145(16) | 0.7145(16) | 900 | 640+60+80+120 |
| 19 | 0.13680 | 0.13640 | 0.6630(21) | 0.7127(17) | 920 | 737+96+87 |
| 20 | 0.13700 | 0.13640 | 0.6243(28) | 0.7102(20) | 790 | 271+329+100+90 |
β=2.05 (`RC28x56_B2050`, `C1628`). Series 1 runs from 000510, series 2 from 000110 or 000510:
| # | κ_ud | κ_s | PS/V LL | PS/V SS | N | series |
|---|---|---|---|---|---|---|
| 21 | 0.13470 | 0.13510 | 0.7757(26) | 0.7273(29) | 600 | 80+520 |
| 22 | 0.13510 | 0.13510 | 0.7316(24) | 0.7316(24) | 600 | 440+160 |
| 23 | 0.13540 | 0.13510 | 0.6874(30) | 0.7395(23) | 600 | 430+170 |
| 24 | 0.13550 | 0.13510 | 0.6611(34) | 0.7361(25) | 650 | 450+200 |
| 25 | 0.13560 | 0.13510 | 0.6337(38) | 0.7377(28) | 650 | 440+210 |
| 26 | 0.13470 | 0.13540 | 0.7790(23) | 0.6821(32) | 600 | 110+490 |
| 27 | 0.13510 | 0.13540 | 0.7341(29) | 0.6820(39) | 600 | 440+160 |
| 28 | 0.13540 | 0.13540 | 0.6899(34) | 0.6899(34) | 600 | 430+170 |
| 29 | 0.13550 | 0.13540 | 0.6679(45) | 0.6899(43) | 650 | 450+200 |
| 30 | 0.13560 | 0.13540 | 0.6361(47) | 0.6852(46) | 650 | 440+210 |
**Licence and citation (CP-PACS+JLQCD):** all 30 ensemble XMLs in the MDC carry `licenseURI https://creativecommons.org/licenses/by/4.0/` and the citation `DOI:10.1103/PhysRevD.78.011502`.
There are **no dataset DOIs**: DataCite prefix 10.34845 has only the 6 PACS-CS DOIs. The page also asks users to cite PRD 65 094507 (PHMC), PRD 73 034501 (c_SW) and PoS LAT2006 181 (doi 10.22323/1.032.0181).

## Task 2: action check
The ensemble XMLs of all 36 ensembles have identical action blocks:
- gauge: `iwasakiRGGluonAction`, c0=3.648, c1=−0.331;
- quarks: `npCloverQuarkAction` (2+1 flavours), `sqrt2kappa` normalisation, all boundary conditions periodic.

PACS-CS β=1.90 uses c_SW=1.715, the same as CP-PACS+JLQCD β=1.90 (1.7150). So the action is the same, but the volume, algorithm and a determination differ. The PACS-CS page gives a=0.0907(13) fm; CP-PACS+JLQCD gives 0.0982 (page) or 0.0970 (paper).
β=1.83 uses c_SW=1.7610 and β=2.05 uses 1.6280. Both are NP Schrödinger-functional values from CP-PACS/JLQCD PRD 73 034501 (2006), as stated on the page, in the paper's intro and in Table I headers.
I did not re-evaluate the interpolation formula of PRD 73.
Algorithm: CP-PACS+JLQCD used HMC (ud) + PHMC (s) with BiCGStab. PACS-CS used (MP)DDHMC + UVPHMC.

## Task 3: PACS-CS (6 ensembles, 2,647 configs, 32³×64, β=1.90, c_SW=1.715, 1.125 GB/config)
The MDC totals equal the page totals and the LFN list for all 6. The spacing is 10 trajectories, except ensemble 6, which has 20 (as the page says). Ensemble 1 has one 20-gap because traj 004300 is missing.

| # | MCU suffix | N | series | DOI |
|---|---|---|---|---|
| 1 | Kud01370000Ks01364000 | 399 | b | 10.34845/PACS-CS.000001 |
| 2 | Kud01372700Ks01364000 | 400 | b | 10.34845/PACS-CS.000002 |
| 3 | Kud01375400Ks01364000 | 450 | a200+b250 | 10.34845/PACS-CS.000003 |
| 4 | Kud01375400Ks01366000 | 400 | b,c,d,e 100 each | 10.34845/PACS-CS.000004 |
| 5 | Kud01377000Ks01364000 | 800 | a400+b400 | 10.34845/PACS-CS.000005 |
| 6 | Kud01378100Ks01364000 | 198 | gM44 hM22 iM44 jM44 kM44 | 10.34845/PACS-CS.000006 |
**Licence conflict:** all 6 MDC ensemble XMLs say CC BY 4.0, with the citation DOI:10.1103/PhysRevD.79.034503.
All 6 DOI landing pages (jldg.org/DOI/...) and all 6 DataCite records say **CC BY-NC-ND**.
Treat PACS-CS as CC BY-NC-ND until JLDG clarifies; contact H. Ohno or the JLDG admins. I found no conflicting statement for CP-PACS+JLQCD, which is CC BY 4.0 in the XML and has no DOI page.
Cite PRD 79 034503 (arXiv:0807.1661) and the dataset DOI.

## Task 4: pion masses (target ensembles)
Neither source (PRD 78 011502 / arXiv:0704.1937 Table I, or hep-lat/0610050) gives a·m_PS or a^-1 per ensemble. Both give only m_PS/m_V (values above).
The paper says the "lightest pion mass in this simulation ~620 MeV".
- β=2.05 (0.13540,0.13510): m_PS/m_V(LL)=0.6874(30), m_PS/m_V(SS)=0.7395(23) [source].
- β=2.05 (0.13560,0.13510): m_PS/m_V(LL)=0.6337(38), m_PS/m_V(SS)=0.7377(28) [source].
- β=1.83: LL ratios 0.6083–0.7772, listed in the table above [source].
- UNVERIFIED estimates (my own, assuming m_V≈0.98–1.05 GeV): for β=2.05, m_π≈0.70 GeV for κ=0.13540 and ≈0.62 GeV for κ=0.13560.
  With a^-1≈2.88 GeV (a=0.0685 fm), that gives a·m_π≈0.24 and ≈0.215. For β=1.83 (a^-1≈1.63 GeV), m_π≈0.62–1.1 GeV, so a·m_π≈0.38–0.65.
  Measure these yourself before relying on them.

## Task 5: file format and download test
- Test file: `RC28x56_B2050Kud013560Ks013510C1628-1-000510`. HEAD gives Content-Length 708,084,600, Accept-Ranges bytes.
- A `curl -r 0-20971519` request got HTTP 206 with 20,971,520 B in 2.33 s, which is **9.0 MB/s** (TTFB 0.47 s, one stream, from ap23). That would mean about 80 s per β=2.05 config and roughly 9 h for 400 configs (extrapolation).
- LIME records:
  1. offset 0: `ildg-format`, len 371, MB=1. Content: su3gauge, precision 64, lx=ly=lz=28, lt=56.
  2. offset 520: `ildg-binary-data`, len 708,083,712 (=28³·56·4·18·8), ME=1.
  3. offset 708,084,376 (from a 224-byte tail range request): `ildg-data-lfn`, len 78, MB=ME=1, the LFN string.
- There is no SciDAC checksum record. A crc (1411924876) and the plaquette (0.60397919) are only in the MDC config metadata.
- The first link values are big-endian doubles that form a unit-norm row, so the data are full 3×3 complex matrices.
