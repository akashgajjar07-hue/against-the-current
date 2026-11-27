# Public maritime & logistics datasets: feasibility for "maritime disruption → UAE port → inland transport → inventory exposure" (checked 2026-11-27)

How access was tested, and what the labels mean:
- **Sandbox `curl`**: every non-allowlisted host returned `403 Forbidden (agent proxy: no rule or network setting allows this host)`. That covered services9.arcgis.com (PortWatch), unctadstat-api.unctad.org, unctadstat.unctad.org, comtradeapi.un.org, marine-api.open-meteo.com, download.geofabrik.de, msi.nga.mil (WPI), stream.aisstream.io, web.ais.dk and gateway.api.globalfishingwatch.org. None of these were retried with other commands. PyPI was reachable, so `searoute` was installed and run for real.
- **WebFetch**: the PortWatch ArcGIS REST query endpoints worked through WebFetch, and the schema and rows below are real. Long query URLs were refused because of the WebFetch URL-length limit, so the queries were kept short.
- Labels used below: **TESTED-OK** means real data was retrieved. **DOC-ONLY** means documentation was read but no data was pulled. **PRIOR-KNOWLEDGE** means the item was not verified this session and must be re-checked before anyone relies on it.
- `/home/claude/data_probe/` was created and is still empty, because no bulk files could be downloaded.

---

## Q1. IMF PortWatch: is it accessible, what is the schema, and what does it show for the UAE and the key chokepoints?

### Takeaway
PortWatch is the strongest free core dataset, and access was really tested. The ArcGIS FeatureServer returns daily chokepoint transits and daily UAE port calls plus import/export tonnage estimates with no key. The data shows a collapse in Hormuz transits in 2026: 4 on 2026-10-10 against 69 on 2025-10-10. That matches press reports of a conflict that began around late February 2026, which is exactly the disruption signal this project needs. It also brings in the AIS-undercount caveat.

### Cited Findings
- **Owner / product**: IMF PortWatch. It publishes "Daily Port Activity Data and Trade Estimates" for 2,065 ports, "Daily Chokepoint Transit Calls and Trade Volume Estimates" for 28 chokepoints, and a Ports & Chokepoints reference database. Both daily datasets update weekly ("Tuesdays 9 AM ET"). The estimates come from satellite AIS signals from about 90,000 ships, and trade volumes are labelled "preliminary". — [PortWatch Data & Methodology](https://portwatch.imf.org/pages/data-and-methodology)
- **Endpoint (TESTED-OK, via WebFetch, no key)**: `https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=...&outFields=*&f=json`. The response flagged `exceededTransferLimit: true`, which means paging (`resultOffset`) is needed. — [query, Hormuz latest](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=portname%3D%27Strait+of+Hormuz%27&outFields=*&orderByFields=date+DESC&resultRecordCount=3&f=json)
- **Daily_Chokepoints_Data schema (real)**: `date` (DateOnly), `year`, `month`, `day`, `portid` (e.g. `chokepoint6`), `portname`, `n_container`, `n_dry_bulk`, `n_general_cargo`, `n_roro`, `n_tanker`, `n_cargo`, `n_total`, `capacity_container`, `capacity_dry_bulk`, `capacity_general_cargo`, `capacity_roro`, `capacity_tanker`, `capacity_cargo`, `capacity`, `ObjectId`. — same source as above
- **Chokepoint IDs (real)**: chokepoint1 Suez Canal, chokepoint4 Bab el-Mandeb Strait, chokepoint5 Malacca, chokepoint6 Strait of Hormuz, chokepoint7 Cape of Good Hope, chokepoint8 Gibraltar, and 28 in total. — [query 2025-10-10](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2025+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json)
- **Sample rows, Hormuz (real)**:
  - 2026-10-11: n_total 2 (1 dry bulk, 1 tanker), capacity 77,388
  - 2026-10-10: n_total 4 (1 container), capacity 50,421
  - 2026-10-09: n_total 3, capacity 41,992
  - The newest record returned when sorted by date DESC was **2026-10-11**. That is about 6–7 weeks before today, even though the update is described as weekly. It needs explaining (possible lag or paused updates). — [query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=portname%3D%27Strait+of+Hormuz%27&outFields=*&orderByFields=date+DESC&resultRecordCount=3&f=json)
- **Same-day comparison of `n_total` (real)**:

  | Chokepoint | 2025-10-10 | 2026-10-10 |
  |---|---|---|
  | Hormuz | 69 | 4 |
  | Bab el-Mandeb | 34 | 22 |
  | Suez Canal | 36 | 41 |
  | Cape of Good Hope | 110 | 66 |

  — [2025 query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2025+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json); [2026 query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2026+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json)
- **Daily_Ports_Data schema (real, 30 fields)**: `date`, `year`, `month`, `day`, `portid`, `portname`, `country`, `ISO3`, `portcalls_{container,dry_bulk,general_cargo,roro,tanker,cargo}`, `portcalls`, `import_{container,dry_bulk,general_cargo,roro,tanker,cargo}`, `import`, `export_{...same...}`, `export`, `ObjectId`. `maxRecordCount` is 1000. The description and copyright text are empty, so the licence is not stated in the service metadata. — [Daily_Ports_Data layer](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0?f=json)
- **UAE port IDs (real; 15 UAE ports with ISO3='ARE')**: port744 Jebel Ali, port2025 Khalifa Port, port362 Fujairah, port561 Khor Fakkan, port5 Abu Dhabi, port306 Dubai, port72 Sharjah, port512 Jabal Az Zannah-Ruways, plus others. — [UAE 2026-10-10](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2026+AND+month=10+AND+day=10&outFields=*&f=json)
- **Sample UAE rows (real; import/export are estimated metric tonnes, unit inferred from PortWatch's trade-volume framing)**:

  | Port | Date | portcalls | container calls | import | import_container | export | export_container |
  |---|---|---|---|---|---|---|---|
  | Jebel Ali | 2025-10-10 | 26 | 16 | 420,705 | 311,291 | 231,629 | 195,715 |
  | Jebel Ali | 2026-10-10 | 9 | 4 | 151,131 | 75,604 | 67,970 | 65,169 |
  | Khalifa Port | 2025-10-10 | 13 | 7 | 78,915 | — | 35,170 | — |
  | Khalifa Port | 2026-10-10 | 1 | 0 | 0 | — | 10,002 | — |
  | Fujairah | 2025-10-10 | 13 | — | 93,180 | — | 186,275 | — |
  | Fujairah | 2026-10-10 | 9 | — | 154,826 | — | 138,968 | — |
  | Khor Fakkan | 2025-10-10 | 1 | — | 430 | — | — | — |
  | Khor Fakkan | 2026-10-10 | 2 | 2 | 61,044 | 61,044 | — | — |

  - Fujairah had 13 tanker calls on 2025-10-10 and 6 tanker calls plus 1 container call on 2026-10-10.
  - Fujairah and Khor Fakkan sit outside Hormuz, so a shift toward them is a plausible Hormuz-bypass signal. Single days are noisy, though, so treat this as a hypothesis to test with weekly aggregates.
  - Sources: [2025 UAE query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2025+AND+month=10+AND+day=10&outFields=*&f=json); [2026 UAE query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2026+AND+month=10+AND+day=10&outFields=*&f=json)
- **Context: 2026 Hormuz disruption**:
  - USNI News (1 May 2026) reports Hormuz transits "below 10% of pre-conflict traffic". It references a "U.S.-Israel offensive in Iran" that started the day after 27 Feb 2026.
  - Its transit data comes from **Lloyd's List**, not PortWatch. It notes that Lloyd's List can track some ships that passed "without their AIS transmitting", so AIS-only counts may undercount.
  - "Shadow fleet" ships using deceptive measures made up about 80% of transits.
  - — [USNI News, 2026-05-01](https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows)
- A GlobalMilitary.net headline (the page itself could not be fetched) reports Hormuz transits "average three a day in early September, 96% below the 2025 norm". Treat this as secondary. — [GlobalMilitary.net](https://www.globalmilitary.net/news/hormuz-transits-three-a-day-september-2026-gmn-data/)

### Inferences
- **Access**: open, no key, ArcGIS REST/JSON (GeoJSON and CSV are also available from ArcGIS Hub).
- **Coverage**: global, 28 chokepoints and 2,065 ports, daily, by vessel type. History starts around 2019 (PRIOR-KNOWLEDGE: chokepoints from 2019-01-01, ports similar; check with `min(date)` via outStatistics).
- **Size**: about 28 rows/day for chokepoints, roughly 70k rows from 2019. Ports are about 2,065 rows/day, millions of rows in total. Filter to the UAE (15 ports, about 40k rows) and to the 4–6 relevant chokepoints.
- **Proposed use**: the disruption signal (Hormuz, Bab el-Mandeb, Suez, Cape) and the UAE port activity response, including any Jebel Ali/Khalifa versus Fujairah/Khor Fakkan substitution.
- **Biases**:
  - AIS-based, so it undercounts dark or spoofed vessels. That matters most in a conflict zone, where shadow-fleet tankers dominate.
  - Trade volumes are modelled from vessel capacity and draught, not cargo manifests.
  - Data is preliminary and gets revised.
  - Small daily counts make the data noisy, so use 7-day rolling averages.
- **Licence**: not stated in the service metadata. PRIOR-KNOWLEDGE: IMF data is generally free to use with attribution under IMF terms. Cite "IMF PortWatch" and check the site's terms page before redistributing derived files.

### Gaps
- Exact licence or terms page text was not retrieved.
- The cause of the apparent ~7-week staleness (latest record 2026-10-11 on 2026-11-27) was not established. Only the top 3 Hormuz rows were checked; other chokepoints may be newer.
- The minimum date per series was not queried.
- I could not test directly whether PortWatch counts include dark transits. The methodology paper was not retrieved.

---

## Q2. UNCTAD LSCI / Port LSCI and the World Bank CPPI: access and relevance

### Takeaway
Both indices are free and both are slow-moving benchmarks: LSCI is quarterly and CPPI is annual. Neither is a real-time disruption signal. Use them only for structural context, e.g. "Jebel Ali is highly connected" or "Khalifa ranks highly on vessel time in port". A CPPI 2025 edition exists.

### Cited Findings
- **Port LSCI**: covers more than 900 ports with data back to 2006. It uses the same methodology as the country LSCI, which was produced with MDS Transmodal. — [UNCTAD news](https://unctad.org/news/shanghai-tops-ranking-worlds-best-connected-ports)
- **UNCTADstat** hosts maritime transport themes, including LSCI. — [UNCTADstat Maritime theme](https://unctadstat.unctad.org/insights/theme/45)
- The World Bank WDI mirrors the country LSCI as indicator IS.SHP.GCNW.XQ. — [World Bank Data](https://data.worldbank.org/indicator/IS.SHP.GCNW.XQ?page=11)
- **CPPI 2025**:
  - It is the sixth edition, by the World Bank with S&P Global Market Intelligence, and based on vessel time in port, including waiting time and time at berth.
  - An "Annex: CPPI 2020-2025" download is linked. Its format was not confirmed.
  - — [World Bank CPPI page](https://www.worldbank.org/en/topic/transport/publication/cppi)
  - S&P's CPPI 2025 press release is dated 2026-06-10. — [S&P press release](https://press.spglobal.com/2026-06-10-Container-Port-Performance-Index-2025-Reveals-Ports-Pivotal-Role-in-Supply-Chain-Stability)
  - A CPPI 2024 page exists, dated September 23, 2025. — [CPPI 2024](https://www.worldbank.org/en/topic/transport/publication/cppi-2024)
- **Khalifa Port**: AD Ports' news item of 2 July 2024 says it was ranked "No. 3 most efficient container port in the world" in the CPPI. The edition is not stated on the page; given the date it is likely CPPI 2023. — [AD Ports](https://www.adports.ae/?p=40375)
- Qatar's Hamad Port reportedly ranked 8th globally and 2nd in the Gulf in CPPI 2025, which implies a Gulf port ranked above it. I did not confirm which one. — [Zawya](https://www.zawya.com/en/business/transport-and-logistics/qatar-hamad-port-ranks-8th-globally-2nd-in-gulf-in-2025-container-port-performance-index-d0d3xesy)

### Inferences
- **LSCI**: DOC-ONLY. The UNCTADstat API host was refused by the sandbox proxy. PRIOR-KNOWLEDGE: UNCTADstat offers free CSV bulk download and an API (the new API needs registration for a client ID/secret). Country LSCI is quarterly from 2006; port LSCI is quarterly.
- **Port LSCI variables (PRIOR-KNOWLEDGE)**: the index plus components (scheduled ship calls per week, deployed annual capacity in TEU, number of services, number of companies, largest ship, number of directly connected ports).
- **LSCI proposed use**: one baseline connectivity feature per UAE port, and the change from Q4-2025 to Q3-2026 as a disruption indicator.
- **CPPI**: DOC-ONLY. Expect an Excel annex with about 400 ports, ranks and scores, annual 2020–2025. CPPI 2025 covers calendar 2024 data, so it predates the 2026 Hormuz shock.
- **CPPI proposed use**: a static port efficiency prior, e.g. a baseline berth productivity proxy.
- **Licence (PRIOR-KNOWLEDGE)**: the World Bank generally uses CC BY 4.0. UNCTADstat data is free with attribution.

### Gaps
- Actual CPPI 2025 ranks for Khalifa, Jebel Ali and Khor Fakkan were not retrieved.
- The annex file format was not confirmed.
- The latest LSCI quarter available was not verified.

---

## Q3. UN Comtrade: access and limits

### Takeaway
The free "Basic Individual" key gives 500 calls/day and up to 100k records per call. Bulk and async APIs are paid. The data is annual or monthly, reported by country at HS product level, and the UAE's reporting is patchy. It is useful only for country-level import exposure by product, never for shipment-level inventory.

### Cited Findings
- **Tiers**: Public (anonymous), Basic Individual (free, needs an API key from the My API Portal; keys may be regenerated), Premium Individual and Premium Institutional (both paid).
- **Free-tier limits**: 500 calls/day on the preview API and a cap of 100K records per call. Bulk files, the Bulk API and the Async API are not available on the free tier.
- — [Comtrade wiki: subscriptions](https://comtradewiki.azurewebsites.net/?p=78)
- A Python client is available: `comtradeapicall`. — [PyPI](https://pypi.org/project/comtradeapicall/1.2.1/)

### Inferences
- Access was NOT tested: comtradeapi.un.org was refused by the proxy.
- PRIOR-KNOWLEDGE: the UAE (reporter 784) has gaps and long lags in Comtrade reporting. Mirror data (partners reporting exports to the UAE) is the usual workaround but brings CIF/FOB and re-export distortions. Dubai's re-export hub role inflates bilateral flows.
- **Proposed use**: rank HS chapters by UAE import dependence on sea routes through Hormuz or the Red Sea. This is "exposure weights", not inventory.
- **Licence (PRIOR-KNOWLEDGE)**: free use with attribution. Redistributing raw extracts in bulk is restricted under the UN Comtrade terms, so check before publishing raw extracts.

### Gaps
- UAE reporting latency for 2025 and 2026 was not verified.

---

## Q4. Public AIS data and vessel positions

### Takeaway
Free, redistributable raw AIS for the Gulf essentially does not exist. MarineCadastre covers the US only and the Danish Maritime Authority covers Danish waters only. aisstream.io offers a free websocket, but it relies on volunteer terrestrial receivers and Gulf coverage is likely thin. Global Fishing Watch focuses on fishing and needs an API key with non-commercial terms. For this project, use PortWatch, which is already AIS-derived and aggregated, as the AIS layer instead of raw positions.

### Cited Findings
- All AIS hosts tested (stream.aisstream.io, web.ais.dk, gateway.api.globalfishingwatch.org) were refused by the sandbox proxy (403, host not allowlisted). No AIS access was tested.
- USNI/Lloyd's List note that in the Hormuz context some ships transit without AIS, and that shadow-fleet vessels use deceptive measures. — [USNI News](https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows)

### Inferences (all PRIOR-KNOWLEDGE, not verified this session)
- **MarineCadastre (NOAA/BOEM)**: US waters only, daily CSV/GeoParquet 2009–2024+, public domain. Useless for the UAE except as a pipeline test fixture.
- **Danish Maritime Authority AIS**: daily CSV of Danish waters, free under Danish open-data terms. Useless geographically.
- **aisstream.io**: free API key (GitHub login), websocket JSON stream, global but terrestrial-receiver-dependent, no history. Its terms restrict reuse; check before redistributing. Gulf coverage would need empirical testing.
- **AISHub**: data exchange; you must contribute your own receiver feed to get access. Not feasible.
- **Global Fishing Watch**: free API key for non-commercial use (CC BY-NC 4.0 for most data products). Strong on fishing vessels and has an AIS-gap/"dark" event dataset. It covers some carrier/transshipment encounters. Limited value for container shipping.

### Gaps
- Actual aisstream.io coverage density in the Gulf was not measured.

---

## Q5. Schedule data and freight-rate indices: licensing

### Takeaway
There is no open source of carrier schedules: DCSA defines API standards, but each carrier gates access. Freight indices publish headline values publicly, but the underlying series are commercially licensed (FBX through Freightos Terminal/Baltic Exchange, WCI through Drewry, SCFI through SSE). For a portfolio, quote a handful of publicly reported headline numbers with attribution, keep them as a manually entered weekly table, and never redistribute full series.

### Cited Findings
- FBX is a joint Freightos/Baltic Exchange benchmark, distributed through the Baltic Exchange data services and Freightos Terminal (a commercial product). — [Baltic Exchange FBX](https://www.balticexchange.com/en/data-services/market-information0/container-services.html); [Freightos Terminal](https://www.freightos.com/enterprise/terminal/); [FBX benchmark statement](https://www.balticexchange.com/content/dam/balticexchange/consumer/data-services-/index-governance/FBX%20Container%20Box%20Family%20of%20Benchmarks%20-%20benchmark%20statement%20-%20March%202022.pdf)

### Inferences (PRIOR-KNOWLEDGE)
- Drewry publishes the WCI composite and 8 lanes weekly (Thursdays) on a free web page. Historical data and redistribution need a licence.
- SCFI is published weekly (Fridays) by the Shanghai Shipping Exchange. Headline values appear free on its site and in press coverage.
- DCSA (Track & Trace, Commercial Schedules) is a standards body, not a data provider. Maersk, Hapag-Lloyd and CMA CGM have developer portals with free-tier schedule APIs that need registration, and their terms forbid redistribution.
- Freightos publishes some FBX headline values free on its website. Dated, attributed quotes are low risk; bulk scraping is not.

### Gaps
- Current Drewry/Freightos web terms text was not fetched.
- I did not confirm whether any free FBX historical CSV exists today.

---

## Q6. Port operator statistics (AD Ports, DP World)

### Takeaway
These are the only public source of actual container throughput (TEU). They are quarterly or annual, at group or regional level, in PDF or press-release form. Use them to anchor or calibrate the PortWatch-derived activity, not as a time series.

### Cited Findings
- AD Ports publishes news and investor material on its site; for example, it reported Khalifa's CPPI ranking. — [AD Ports](https://www.adports.ae/?p=40375)

### Inferences (PRIOR-KNOWLEDGE)
- DP World publishes quarterly or half-year gross TEU volumes by region. Jebel Ali is sometimes separated out (about 14–15M TEU/yr in 2023–2024).
- AD Ports publishes quarterly results with container volumes (TEU) across its port cluster.
- Both are free to cite. They are not machine-readable APIs, so values must be transcribed manually with source and date.

### Gaps
- 2026 Q1–Q3 operator volume releases, which would show the Hormuz impact on throughput, were not retrieved. This is a high-priority follow-up.

---

## Q7. Geospatial and routing: OSM/Geofabrik, Natural Earth, searoute, World Port Index

### Takeaway
`searoute` is TESTED-OK and works offline after pip install. It supports passage restrictions including `ormuz`, `suez`, `babalmandab`, `south_africa`, `malacca` and `panama`, which makes it the ideal tool for diversion-distance scenarios. The Shanghai→Jebel Ali route does NOT go via Suez (it goes via Malacca and Hormuz), so the "Suez vs Cape" comparison only applies to Europe/Med–UAE legs. Restricting `ormuz` makes Jebel Ali unreachable (0 length). That is the correct modelling insight: a Hormuz closure has no sea detour, so the bypass must be Fujairah or Khor Fakkan plus inland road/rail.

### Cited Findings (all from the actual run: searoute 1.6.0, installed via pip in a venv, distances in nautical miles, `return_passages=True`)

| Route | Restriction | Distance (nm) | Passages traversed |
|---|---|---|---|
| Shanghai (121.47E, 31.23N) → Jebel Ali (55.03E, 25.01N) | none | 5,710 (≈9.9 days at default 24 kn) | ormuz, malacca |
| Shanghai → Jebel Ali | `suez` | 5,710 (unchanged) | ormuz, malacca |
| Shanghai → Jebel Ali | `ormuz` | 0 (no route) | none |
| Rotterdam → Jebel Ali | none | 6,262 | suez, gibraltar, ormuz, babalmandab |
| Rotterdam → Jebel Ali | `suez` | 11,045 (+4,783 nm, +76%) | ormuz, south_africa |
| Rotterdam → Khalifa Port (54.65E, 24.80N) | none | 6,353 | via Suez |
| Rotterdam → Khalifa Port | `suez` | 11,136 | via Cape |
| Shanghai → Rotterdam | none | 10,572 | Malacca–Suez |
| Shanghai → Rotterdam | `suez`, `northwest` | 13,492 | **panama** (unrealistic) |
| Shanghai → Rotterdam | `suez`, `panama`, `northwest` | 13,892 (+3,320 nm) | sunda, south_africa |

- The package's `include_ports=True` snaps the route to UN/LOCODE ports, e.g. AEJEA Jebel Ali and NLHVH Hook of Holland.
- Signature: `searoute(origin, destination, units='km', speed_knot=24, append_orig_dest=False, restrictions=['northwest'], include_ports=False, port_params={}, M=None, P=None, return_passages=False, algorithm=None, backend='networkx')`.
- The network is based on the Eurostat marnet (per the task brief; the package's own licence was not checked this session).

### Inferences (PRIOR-KNOWLEDGE unless stated)
- **searoute caveats**:
  - Restricting Suez on an Asia–Europe leg falls back to Panama unless Panama is also restricted. Always set restrictions explicitly.
  - The marnet graph is coarse, and distances do not include port approaches or TSS routing.
  - Default speed is 24 kn, which is unrealistic. Set 14–18 kn for container slow-steaming.
- **OpenStreetMap / Geofabrik**: the GCC-states extract (download.geofabrik.de/asia/gcc-states, .osm.pbf, a few hundred MB) gives UAE roads (motorway E11/E311), Etihad Rail and port polygons. ODbL licence: attribute "© OpenStreetMap contributors", and derived databases must be share-alike. The host was refused by the proxy (not tested). Use it for inland distances and times between Jebel Ali, Khalifa, Fujairah, Khor Fakkan and inland DCs (with OSRM or networkx).
- **Natural Earth**: public domain. It has a `ne_10m_ports` layer and a `ne_10m_geographic_lines` layer. Shipping lanes are not a standard NE layer; do not claim them.
- **NGA World Port Index (Pub 150)**: about 3,700 ports, public domain (US Government), with attributes such as harbour size, depth and facilities. API at msi.nga.mil/api/publications/world-port-index (refused by the proxy, not tested). Use it as port reference metadata.

### Gaps
- OSM, NE and WPI downloads were not tested.
- Etihad Rail freight-service data (schedules, capacity) is likely not public.

---

## Q8. Weather and marine data

### Takeaway
Weather and marine data are secondary for this project: the disruption here is geopolitical, not meteorological. Open-Meteo Marine is the simplest option (no key, JSON, free for non-commercial use). Copernicus Marine needs a free account. None of the endpoints could be tested from the sandbox.

### Inferences (PRIOR-KNOWLEDGE; marine-api.open-meteo.com was refused by the proxy)
- **Open-Meteo Marine API**: wave height, swell and period, hourly and daily, global, forecast plus history. Data is CC BY 4.0, and the API is free for non-commercial use.
- **Copernicus Marine Service**: free registration, `copernicusmarine` Python toolbox, NetCDF/Zarr, global ocean physics and waves.
- **NOAA (WaveWatch III, GFS)**: public domain, GRIB.
- **Proposed use**: an optional berth or anchorage weather-delay feature (e.g. shamal wind events in the Gulf). Low priority.

### Gaps
- No access test was possible.

---

## Q9. Academic benchmarks and Kaggle/Hugging Face datasets

### Takeaway
Academic benchmarks (LINER-LIB, berth allocation instances) are open and well documented, but they are synthetic or stylised and not UAE-specific. Use them only if the project includes an optimisation module. Kaggle supply-chain datasets such as DataCo are synthetic or of unclear provenance and are weak evidence; avoid presenting them as real-world data.

### Inferences (PRIOR-KNOWLEDGE, not verified this session)
- **LINER-LIB (Brouer et al., 2014, Transportation Science)**: on GitHub. Liner shipping network design instances (e.g. Baltic, WAF, Mediterranean, Pacific, WorldSmall, AsiaEurope, WorldLarge), with ports, demand, distances and fleet data. Free for research. Its Gulf/UAE nodes are stylised.
- **Berth allocation**: instances such as Cordeau et al. (2005) and Lalla-Ruiz et al. are publicly downloadable. They are synthetic.
- **DataCo Smart Supply Chain (Kaggle)**: about 180k order rows, retail-style. Provenance is unclear and it has no maritime or port fields. Weak.
- Kaggle "port congestion" datasets are typically scraped MarineTraffic or other aggregates with unclear licences. Avoid them.

### Gaps
- No Kaggle or HF dataset was inspected this session.
- LINER-LIB's current repo URL and licence were not verified.

---

## Q10. Feasibility matrix, minimal dataset set, and misuse risks

### Takeaway
The smallest reliable set is:
1. **IMF PortWatch**, chokepoints plus UAE ports (tested, real disruption signal)
2. **searoute** (tested, diversion distances)
3. **OSM/Geofabrik GCC** (inland legs)
4. **AD Ports/DP World reported TEU** (throughput anchor)
5. Optionally **UN Comtrade** with a free key (product exposure weights)

The other sources add little or are restricted.

### Cited Findings
- PortWatch access and schema: see Q1 (TESTED-OK).
- searoute: see Q7 (TESTED-OK).
- Comtrade free-tier limits: see Q3 — [Comtrade wiki](https://comtradewiki.azurewebsites.net/?p=78)
- CPPI 2025 exists — [World Bank](https://www.worldbank.org/en/topic/transport/publication/cppi)

### Ranked feasibility matrix (5 = best)

| Rank | Dataset | Access | Tested? | Relevance to chain | Freshness | Licence risk | Overall |
|---|---|---|---|---|---|---|---|
| 1 | IMF PortWatch (chokepoints and ports) | Open REST, no key | YES, real rows | 5: disruption and UAE port response | Daily data, weekly update (latest seen 2026-10-11) | Low (attribute IMF; terms not confirmed) | **5** |
| 2 | searoute (Python) | pip, offline | YES, ran | 5: diversion distances and times | Static network | Low (check package licence) | **5** |
| 3 | OSM Geofabrik GCC | Open download | No (proxy) | 4: inland road/rail legs | Daily extracts | Medium (ODbL share-alike) | **4** |
| 4 | AD Ports / DP World reports | PDFs and press releases | No | 4: true TEU anchor | Quarterly | Low (cite) | **4** |
| 5 | UN Comtrade | Free key, 500 calls/day | No (proxy) | 3: product exposure weights | Annual/monthly, lagged | Low–medium | **3** |
| 6 | World Bank CPPI 2025 | Open annex | No | 2: static efficiency prior | Annual (2024 data) | Low (likely CC BY) | **3** |
| 7 | UNCTAD LSCI / Port LSCI | Open (API registration) | No (proxy) | 2: structural connectivity | Quarterly | Low | **3** |
| 8 | NGA World Port Index | Open, public domain | No (proxy) | 2: port metadata | Irregular | None | **3** |
| 9 | Open-Meteo Marine / Copernicus | Open / free account | No (proxy) | 1: weather delay | Hourly | Low | **2** |
| 10 | Freight indices (WCI, FBX, SCFI) | Headlines public; series licensed | No | 3: cost shock | Weekly | **High** for series | **2** (headline quotes only) |
| 11 | aisstream.io | Free key, websocket | No (proxy) | 2: thin Gulf coverage, no history | Live | Medium | **2** |
| 12 | Carrier schedule APIs (DCSA) | Per-carrier registration | No | 3 | Live | High (no redistribution) | **1** |
| 13 | GFW / MarineCadastre / DMA AIS | Key / open | No | 1: wrong geography or vessel focus | n/a | Low–medium | **1** |
| 14 | LINER-LIB / berth instances | Open | No | 1: synthetic | Static | Low | **1** |
| 15 | Kaggle DataCo etc. | Open | No | 1: synthetic or unclear provenance | Static | Unclear | **1** |

### Misuse risks to state explicitly in the project
1. **Port-call counts ≠ container throughput.** PortWatch `portcalls_container` counts vessel calls, not TEU moved. One ULCV call can equal many feeder calls. Calibrate against AD Ports/DP World TEU.
2. **AIS estimates ≠ cargo records.** PortWatch `import`/`export` are modelled tonnage from vessel capacity and draught, labelled "preliminary" ([PortWatch](https://portwatch.imf.org/pages/data-and-methodology)). They are not manifests or customs data.
3. **Vessel time in port ≠ container dwell.** CPPI measures ship hours in port ([World Bank CPPI](https://www.worldbank.org/en/topic/transport/publication/cppi)). Box dwell in the yard and gate-out to the inland DC are not observed in any public dataset here.
4. **LSCI ≠ capacity.** LSCI is a relative connectivity index, not available TEU slots or berth capacity.
5. **Freight indices ≠ contract quotes.** WCI, FBX and SCFI are spot benchmarks. Shipper contract rates differ and lag.
6. **National trade values ≠ shipment inventory.** Comtrade annual USD by HS code cannot tell you what is in transit or on hand. UAE re-exports distort it further.
7. **Missing AIS ≠ no activity.** In the 2026 Hormuz context, dark or spoofed transits are explicitly reported. Lloyd's List tracks ships passing without AIS, and shadow-fleet ships make up about 80% of transits ([USNI](https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows)). PortWatch's 4/day Hormuz count is therefore a lower bound.
8. **Additional risk found in this session**: searoute silently reroutes via Panama if only Suez is restricted. Its default speed of 24 kn overstates speed for container ships.
9. **Additional risk found in this session**: Shanghai→UAE traffic does not use Suez. A "Suez vs Cape" framing only applies to Europe/Med/US-East-Coast→UAE flows. For Asia→UAE flows, the relevant shock is Hormuz itself, and the only alternative is east-coast ports (Fujairah, Khor Fakkan) plus overland transport.

### Gaps
- PortWatch licence text, the cause of its data staleness, and history start dates still need to be verified, ideally by running the endpoint from an unrestricted machine.
- 2026 TEU figures from AD Ports and DP World are needed to quantify the real throughput impact.
- None of the hosts refused by the proxy could be tested. Re-test them from a local machine before committing to a design.
