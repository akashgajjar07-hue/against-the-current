# Against the Current: operations, methods, experiment design, metrics and a worked case for a UAE importer facing a maritime corridor disruption

Scope note. Labels used throughout:
- **[DOC]** means documented practice or fact, with a source next to it.
- **[REC]** means my own recommendation as researcher. It is not industry-documented.
- **[ASSUMED]** / **[SIMULATED]** mark numbers I made up for the fictional worked case.

The worked case was actually run. Scripts are in `/home/claude/scratch_case/` (`case.py`, `stress.py`, `results.json`). Software: Python 3.13, PuLP 2.9.0 (PuLP 4.x changed its API, so the version is pinned) and the HiGHS 1.16 solver.

**Big context finding that changes the use case.** Sources dated March–September 2026 report that the Strait of Hormuz has been effectively closed to container shipping since 28 Feb 2026. Carriers are discharging UAE cargo at east-coast or outside-Gulf ports (Khor Fakkan, Fujairah, Sohar, Salalah, Jeddah) and moving it overland ([Tradlinx summary of Maersk advisories](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/); [Kuehne+Nagel, 19 Mar 2026](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure); [Drewry via Hellenic Shipping News, 17 Mar 2026](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)). The project's "proposed" Hormuz scenario is therefore a live, real event. That makes it more relevant than Red Sea for a UAE importer, but its facts are still moving (see Q1 inferences).

---

## Q1. Operational domain: end-to-end flow, who decides what, and what an importer's planner can actually control

### Takeaway
The importer's planner does not control vessels, port calls or routing at sea. Those belong to the carrier and, in 2026, carriers have been changing ports of discharge unilaterally. The planner's real levers are:
- requesting a change of destination (COD), which the carrier can refuse and which must be paid before it happens
- choosing inland mode and timing
- booking alternative services (air, sea-air, other carriers)
- deciding priority among containers
- reallocating or protecting stock

Incoterms decide whether the importer is the carrier's contracting party at all. Under FOB/FCA the buyer books main carriage. Under CFR/CIF/DAP the seller does, so the importer has to work through the seller.

### Cited Findings
**Change of destination (COD) mechanics**
- [DOC] Maersk says operational procedures may make a COD impossible. If a COD is possible, Maersk confirms all associated costs, and the COD goes ahead only after those charges are paid. Maersk must also confirm the original Bill of Lading has been cancelled, destroyed or made void. — [Maersk FAQ](https://maersk.com/support/faqs/destination-change-after-bill-of-lading)
- [DOC] Carriers publish dedicated COD request processes and COD surcharges, including region-specific ones. Examples: Hapag-Lloyd "Arabian Gulf, Middle East – Revision of Change of Destination Surcharge" (2020) and ONE "COD surcharge update". I saw these titles in search results only; the amounts were not fetched. — [Hapag-Lloyd](https://www.hapag-lloyd.com/de/services-information/news/2020/09/arabian-gulf--middle-east---revision-of-change-of-destination-su.html); [ONE](https://us.one-line.com/news/notice-surcharge-update-change-destination-cod-surcharge)

**Carrier-imposed rerouting in 2026 (Hormuz)**
- [DOC] Maersk Middle East Operational Update 46 (11 Sep 2026): selected Khor Fakkan-bound shipments are discharged at Fujairah, then moved by bonded landside transport to Jebel Ali. The final port of discharge is changed to "Jebel Ali (via Fujairah)", and affected customers are contacted shipment by shipment. Cargo for Kuwait, Iraq, Qatar, Bahrain and the UAE transships via Salalah and Khor Fakkan, then goes by landbridge to Sharjah and an intra-Gulf feeder. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- [DOC] Maersk Strait of Hormuz Emergency Freight rate: USD 1,800 per 20′ dry, USD 3,000 per 40′ dry, USD 3,800 per reefer/special/DG container. A further USD 1,000 per container applies if the vessel does transit the strait. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- [DOC] Storage in transit beyond the 14 days covered by the rate is USD 25 per TEU per day, starting on day 15 after discharge and invoiced fortnightly. It continues until the box is loaded onward, returned to origin, sent to a new port of discharge, or gated out. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- [DOC] Empty returns: Maersk names designated return depots (Salalah, Jeddah) and per-box return fees by location. Examples: UAE (Abu Dhabi) USD 600 per 20′ and USD 1,200 per 40′; Jebel Ali USD 1,000 per 20′ and USD 1,200 per 40′. Detention and demurrage (D&D) follow the local tariff at the designated return location, not the originally booked destination. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- [DOC] Who pays routing-driven charges is described as an open billing issue, governed by the carrier's terms of carriage. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- [DOC] Carriers used an "end of voyage" approach, transferring responsibility to cargo owners at offload. Options offered included temporary storage, return to origin, or redirection. — [Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)

**East-coast and bypass port conditions (2026)**
- [DOC] Ships calling at Khor Fakkan face delays of more than 10 days. Corridors linking Oman, Fujairah and Saudi Arabia are short of trucks; one operator planned to raise daily truck moves from 60 to 500. Customs backlogs and limited trucking are lengthening clearance times. — [Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)
- [DOC] Documents can block a reroute: about 5,000 t of Dubai-bound fruit faced diversion problems because its phytosanitary documents were tied to the original destination. — [Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)
- [DOC] Drewry figures:
  - Khorfakkan is the only bypass port with genuinely high bypass utility. Khorfakkan–Dubai is 130 km of dual carriageway; Sohar–Abu Dhabi is about 280 km; Sohar–Jebel Ali is about 230 km.
  - Salalah–Dubai is 1,700 km by road at an estimated USD 3,000–5,000 per 40′, versus USD 200–400 drayage from Jebel Ali.
  - Etihad Rail (Khalifa Port–Fujairah) gives "at best 50,000 TEU per year" of relief.
  - Jebel Ali (about 15.5 mTEU a year) and Khalifa Port both sit behind Hormuz.
  - Khorfakkan's road absorption capacity is uncertain and likely only a fraction of its port headroom.

  — [Drewry via Hellenic Shipping News](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)
- [DOC] Jebel Ali handled 374,000 TEU in Q2 2026, about 90% below Q2 2025. This is secondhand: a Semafor figure quoted in the Tradlinx article. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)

**Red Sea anchors**
- [DOC] Going around Africa adds about 12 days to an Asia–Europe voyage, roughly a 30% increase in transit time (J.P. Morgan). Shanghai–Rotterdam adds about 12 sailing days. Global effective container capacity falls by about 9%. An India–Europe loop needs one extra ship if the round trip goes from 56 to 63 days. — [UNCTAD](https://unctad.org/news/red-sea-crisis-and-implications-trade-facilitation-africa)
- [DOC] Suez transits fell 42% versus the 2023 peak. Gulf of Aden tonnage fell by more than 70% between the first half of December 2023 and the first half of February 2024. Shanghai–Rotterdam rates roughly doubled between 1 Dec and 1 Feb. — [UNCTAD](https://unctad.org/news/red-sea-crisis-and-implications-trade-facilitation-africa)

**Regulatory and Incoterms background**
- [DOC] US FMC D&D billing rule (most of it effective 28 May 2024):
  - Invoices must be issued within 30 days of when charges were last incurred.
  - Billed parties have at least 30 days to request mitigation, refund or waiver.
  - Only the contracting party or the consignee can be billed.

  This is US-specific; it shows that D&D is a contested and regulated cost, not a UAE rule. — [FMC](https://www.fmc.gov/fmc-publishes-final-rule-on-detention-and-demurrage-billing-practices/)
- [DOC] Incoterms 2020: FOB, CFR and CIF are sea and inland-waterway rules; FCA, DAP and DDP work for any mode. — [trade.gov](https://trade.gov/know-your-Incoterms)

### Inferences
**End-to-end flow, with who decides and what the importer's planner sees**

| Step | Decision owner (typical) | Information the importer's planner realistically has |
|---|---|---|
| PO placed | Procurement and inventory planner (importer) | Demand forecast, stock on hand, supplier lead time |
| Origin prep / cargo ready | Supplier; forwarder chases | Cargo-ready date (often slips) |
| Booking | Party contracting main carriage (buyer under FOB/FCA, seller under CFR/CIF/DAP) and its forwarder; the carrier accepts or rolls | Booking confirmation and vessel/voyage, if the importer is in the loop |
| Stuffing, gate-in, origin terminal | Shipper/forwarder; terminal sets cut-offs | Gate-in event (carrier tracking) |
| Loading, roll-over | Carrier/terminal planner (stowage, rolls) | Loaded-on-board event or roll notice |
| Ocean leg, routing, blank sailings | Carrier, alone | Carrier ETA (often revised), advisories, AIS if the importer pays for visibility |
| Transshipment | Carrier/terminal | Transshipment events, connection missed or made |
| Discharge port (incl. carrier-imposed changes) | Carrier; COD at the cargo interest's request if the carrier agrees and charges are paid | Carrier advisories, arrival notice |
| Customs clearance, bonded transit | Importer's customs broker/forwarder; customs authority | Document status, inspection holds |
| Storage / release, free time, D&D clock | Terminal and carrier tariffs; importer's timing | Free-time end dates, D&D tariff |
| Road or rail on-carriage | Importer (merchant haulage) or carrier (carrier haulage) | Truck availability, quotes, slot bookings |
| Receiving, put-away, availability | Warehouse manager | Dock capacity, labour |
| Fulfilment | Inventory planner and sales | Backorders, customer priorities |

[REC] Levers the importer's planner actually has, mapped to model decision variables:
1. **Accept carrier-imposed routing and wait** (the default).
2. **Request a COD** to an east-coast or alternative port. The carrier can refuse it, it costs a fee, and the importer must control the original B/L.
3. **Choose inland mode and priority** after discharge: truck vs rail, merchant vs carrier haulage, which containers get scarce truck slots first.
4. **Expedite partial quantity**: new air or sea-air buys, or split shipments.
5. **Consolidate or delay** POs not yet shipped. This is changing the PO, not the vessel.
6. **Protect with inventory**: reallocate stock between warehouses or customers, raise safety stock or reorder points for future POs, qualify alternative or regional sources.

**Incoterms effect on routing control** (from standard ICC rule structure; the ICC text itself was not fetched — see Gaps):
- **FOB / FCA:** the buyer (importer) contracts and pays main carriage, so the importer can deal directly with the carrier on COD and re-booking. Risk passes at origin, so carrier disruption risk is the importer's.
- **CFR / CIF:** the seller contracts carriage to the named destination port, while risk passes to the buyer at loading at origin. The importer carries delay risk but is not the carrier's contracting party, so a COD has to go through the seller or B/L holder. This is a classic trap worth explaining in interview.
- **DAP:** the seller arranges carriage to the named place and bears risk until delivery there. The importer has the least routing control but is also exposed less to transit cost. Shortages still hurt.

**The use case holds, with three refinements [REC]:**
- (a) Use the 2026 Hormuz closure as the primary scenario: it is UAE-centric and real. Use Red Sea 2023–24 as the clean detection holdout (see Q5).
- (b) Model "reroute discharge" as a COD request with acceptance risk, a fee and truck-slot capacity. Model carrier-imposed POD changes as exogenous, not as an importer decision.
- (c) Because 2026 facts are moving, freeze a dated snapshot of the sources (e.g. "as of 11 Sep 2026 advisories") and say so.

### Gaps
- I did not fetch the official ICC Incoterms 2020 text, so the per-rule carriage/risk split above is standard knowledge, not verified from a source this session. ICC guidance that FCA is preferable to FOB for containerised cargo is also unverified here.
- Actual COD fee amounts for UAE ports were not found. The Hapag-Lloyd/ONE surcharge pages were seen as search titles only.
- No source found for UAE-specific D&D free-time norms (e.g. typical import free days at Khalifa or Jebel Ali), nor for UAE customs clearance times.
- No authoritative date found for any Hormuz reopening; the status after Sep 2026 was not checked.
- The Jebel Ali −90% Q2 2026 figure is secondhand (Semafor via Tradlinx).

---

## Q2. Glossary in simple English

### Takeaway
Below are plain-English definitions of the terms the project needs. They are standard industry usage written by me [REC/standard usage]. Where a source above gives the operational detail, it is linked.

### Cited Findings
- Change of destination (COD): asking the carrier to deliver to a different port or place than on the B/L. The carrier may refuse; the costs must be paid first; the original B/L must be cancelled or voided. — [Maersk](https://maersk.com/support/faqs/destination-change-after-bill-of-lading)
- Storage in transit and free time are illustrated by Maersk's 14 days included and USD 25/TEU/day after. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- An emergency surcharge example is Maersk's Hormuz Emergency Freight rate (USD 3,000 per 40′ dry). — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)

### Inferences
Plain-English definitions (author-written, not individually sourced):

**Containers and vessels**
- **TEU / FEU**: a twenty-foot / forty-foot equivalent unit. One 40′ box = 1 FEU = 2 TEU. TEU is the counting unit for port and ship capacity.
- **ETA / ETD**: estimated time of arrival / departure. Carrier ETAs get revised, so record each revision.
- **Port call**: one visit of a ship to a port. A **blank sailing** is a scheduled voyage the carrier cancels.
- **Roll-over (rolled cargo)**: your container is left behind for a later ship (because of overbooking or a late gate-in).
- **Transshipment**: unloading a box at a hub and loading it onto another ship (often a feeder) to finish the trip.

**Ports and terminals**
- **Berth occupancy**: the share of time berths have a ship alongside. High occupancy means ships wait at anchor.
- **Turnaround time**: how long a ship spends in port, from arrival to departure.
- **Dwell time**: how long a container sits in the terminal before leaving (import) or being loaded (export).
- **Yard utilisation**: the share of terminal stacking capacity in use. Above roughly 80% productivity usually falls (rule of thumb, not sourced).
- **Crane productivity (moves per hour)**: containers lifted per crane per hour. It drives how fast a ship is worked.

**Charges and documents**
- **Demurrage**: a fee for leaving a full import box in the terminal past free time.
- **Detention**: a fee for keeping the carrier's box outside the terminal (full or empty) past free time until it is returned.
- **D&D**: demurrage and detention together.
- **Free time**: the days before D&D starts.
- **Bill of lading (B/L)**: the carrier's receipt, contract evidence and (if negotiable) document of title. Whoever holds the original can take delivery or request changes.
- **Freight rate**: the price to move one box (e.g. USD per FEU), plus surcharges.
- **War-risk / emergency surcharge**: an extra charge per box (or extra insurance premium) when a route is dangerous or disrupted.

**Flow, customs and inland**
- **Freight lead time**: the time from cargo ready (or PO) to goods available in the warehouse. Ocean transit is only part of it.
- **Incoterms**: ICC rules that say who books and pays transport, and where risk passes from seller to buyer (FOB, CIF, DAP, etc.).
- **Customs clearance**: getting authorities to release goods for import (documents, duties, inspections).
- **Bonded transit**: moving goods under customs control, duty not yet paid, from the port of entry to another customs point (e.g. Fujairah port to a free zone or inland clearance point).
- **Intermodal**: one journey using several modes (ship to rail to truck), usually in the same box.

**Inventory**
- **Safety stock**: extra inventory held to absorb demand and lead-time surprises.
- **Days of cover**: on-hand (or available) stock divided by average daily demand.
- **Inventory in transit (pipeline stock)**: goods already bought and shipped but not yet received. It is cash spent but not yet usable.
- **Fill rate**: the share of demand served immediately from stock.
- **OTD**: on-time delivery.

### Gaps
- No single authoritative glossary was fetched. Definitions are standard usage and should be checked against a carrier glossary (e.g. Maersk's glossary pages) before publishing.

---

## Q3. Methods: which to use, which to skip

### Takeaway
[REC] Minimal set:
1. **Detection:** seasonal baseline plus robust (median/MAD) z-score on daily chokepoint transits from IMF PortWatch. Optionally add PELT change-point detection to date the regime shift.
2. **Decision:** a small capacitated MIP (PuLP + HiGHS) over containers, response options and weekly inventory balance.
3. **Uncertainty:** Monte Carlo evaluation with fixed, separate seeds for optimisation and evaluation.
4. **Risk:** one CVaR variant (Rockafellar–Uryasev linearisation).
5. **Policy:** the safety-stock formula for forward-looking policy.

Distances from `searoute`/graph models are optional context, not decision drivers. Skip discrete-event simulation, deep-learning forecasting and full multi-objective machinery.

### Cited Findings
- [DOC] The World Bank "Chokepoints Monitor" uses IMF PortWatch daily chokepoint data (AIS transit calls by vessel type plus estimated capacity) from 2019. It applies a centred 7-day rolling mean and compares each day with a same-month-day baseline (2022–6 Oct 2023) as percent change. The data is pulled from the PortWatch ArcGIS FeatureServer `Daily_Chokepoints_Data`, max 1,000 records per call. — [World Bank notebook](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html)
- [DOC] Using that method, Suez Canal total transits fell about 45% in the Red Sea Crisis period (from 17 Nov 2023), and Cape of Good Hope transits rose about 67%. The notebook's period end date is inconsistent (31 Jan vs 19 Feb 2024). — [World Bank notebook](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html)
- [DOC] `ruptures` is a Python library for offline change-point detection (PELT among its methods); the paper is Truong, Oudre and Vayatis. — [GitHub](https://github.com/deepcharles/ruptures); [arXiv 1801.00826](https://export.arxiv.org/pdf/1801.00826)
- [DOC] The combined safety-stock formula uses mean and standard deviation of both demand and lead time, assuming i.i.d. normal demand. Wikipedia warns "No universal formula exists for safety stock, and application of the one above can cause serious damage", and notes the formula fails for seasonal or trending demand. — [Wikipedia: Safety stock](https://en.wikipedia.org/wiki/Safety_stock)
- [DOC] Eppen & Martin (1988), "Determining Safety Stock in the Presence of Stochastic Lead Time and Demand", *Management Science* 34(11):1380, is the standard reference on this question. — [INFORMS](https://pubsonline.informs.org/doi/fpi/10.1287/mnsc.34.11.1380). Its finding (from my training knowledge, not re-read this session) is that the normal approximation can badly misstate safety stock when lead time is not normal. That matters here because disrupted lead times are discrete and bimodal (wait vs reroute).

### Inferences
[REC] Method cards. Each "tiny example" was computed in `case.py` unless marked otherwise.

**1. Seasonal baseline + robust z-score (detection)**
- *Business problem:* is traffic through Bab el-Mandeb or Hormuz abnormally low today, early enough to act on POs and containers?
- *Formula:* robust z = 0.6745·(x_t − median_base)/MAD_base, where MAD = median|x − median|. The baseline uses the same calendar window in prior years (seasonality) on 7-day smoothed counts.
- *Inputs / outputs:* PortWatch daily `n_container` or `n_total` by chokepoint in; a daily z and an alert flag when z < −k for m consecutive days out.
- *Assumptions:* the baseline period is "normal"; AIS coverage is stable.
- *Limitations:* AIS gaps and spoofing (vessels switching off AIS in conflict zones); slow-burn declines; the threshold k needs pre-registration.
- *Tiny example (SYNTHETIC counts):* baseline 14 days = [72, 68, 75, 70, 71, 66, 74, 69, 73, 70, 67, 72, 71, 70] gives median 70.5 and MAD 1.5. A day of 64 scores z = −2.92, 52 scores −8.32, 38 scores −14.61. (The plain mean/sd is 70.57/2.56.)
- *Why better than a plain z:* one outlier day (a holiday, a data gap) inflates the sd and hides the next shock. Median/MAD resists that.
- *Interview line:* "I flag a corridor when today's traffic is many 'typical deviations' below what that week normally looks like, using medians so one odd day can't fool it."

**2. PELT change-point (ruptures) (detection, optional)**
- *Purpose:* dates when the regime changed (the onset, and any recovery). It works retrospectively, so use it to evaluate and label onsets, not as the live alarm.
- *Formula:* minimise Σ segment costs + β·(number of change points); here β is the penalty.
- *Libraries:* `ruptures.Pelt(model="l2"/"rbf").fit(x).predict(pen=β)`.
- *Limitation:* sensitive to β; offline, so it sees the future if used naively. That is leakage (see Q5).

**3. Capacitated MIP for response allocation (core)**
- *Business problem:* which containers to COD to Khor Fakkan given scarce truck slots, how much to air-freight, all against shortage and holding costs.
- *Formulation:*
  - Binary y[k,o]: container k gets option o ∈ {WAIT, KF}, with Σ_o y = 1.
  - Capacity: Σ_k y[k,KF] ≤ truck slots.
  - Continuous air[s] with Σ kg_s·air_s ≤ air allotment.
  - Inventory balance per SKU and week: I⁺ − I⁻ = I_{t−1} + arrivals − demand.
  - Objective: min option costs + air freight + Σ(h·I⁺ + p·I⁻).
- *Libraries:* PuLP + HiGHS (OR-Tools also fine).
- *Why better than a rule:* it sees interactions. In the worked case the rule protected two SKUs twice and starved the third (Q4).
- *Interview line:* "It's a scarce-slot allocation: each diverted box should buy the most shortage relief per dirham, and the solver checks every combination, not one greedy pass."

**4. Stochastic lead time + Monte Carlo (core)**
- *What it does:* draws arrival week per option and demand per week, then evaluates each fixed policy on the same draws.
- *Outputs:* the distribution of cost and shortage; P(any stockout); fill rate.
- *Requirement:* use separate seeds for choosing a plan and judging it. Optimising and evaluating on the same samples is in-sample optimism.

**5. SAA / CVaR (core, one variant)**
- *SAA:* optimise average cost over S sampled scenarios.
- *CVaR_α linearisation (Rockafellar–Uryasev):* min η + (1/((1−α)S))·Σ u_i, with u_i ≥ cost_i − η and u_i ≥ 0.
- *Tiny example:* costs [10, 12, 11, 13, 10, 14, 12, 11, 40, 60] have mean 19.3. CVaR at 80% is the mean of the worst 20% = (40+60)/2 = 50.
- *Interview line:* "CVaR is the average of the bad cases; I use it so a plan that's cheap on average but terrible one time in ten doesn't win."

**6. Safety stock with lead-time variance (policy, forward-looking)**
- *Formula:* SS = z·√(L·σd² + d²·σL²).
- *Normal example:* z = 1.645, L = 6 wk, σd = 50/wk, d = 200/wk, σL = 1 wk gives SS = 385.8 units.
- *Disrupted example:* L = 8, σL = 2.5 gives SS = 854.8 units. Lead-time variance dominates.
- *Limitation:* assumes normal lead time. Disrupted lead time is bimodal, so use the Monte Carlo to check the service level the formula promises.

**7. Days of cover (diagnostic):** DoC = available stock / average daily demand. It is the planner's triage view, and the rule-based baseline uses it.

**8. searoute / NetworkX shortest path (context only):** use it to show Asia→Khalifa vs Asia→Khor Fakkan sea distances and the Cape detour in a map figure. The decision does not need it, because the planner doesn't choose sea legs. Cite UNCTAD's ~12 days instead of deriving speeds.

**Not needed [REC]:**
- *Discrete-event simulation:* port and queue internals are outside the importer's control. Represent congestion as a delay distribution plus a capacity cap.
- *Deep-learning forecasting:* demand isn't the uncertainty that matters, and there is too little data.
- *Full Pareto/multi-objective:* a two-point trade-off (mean vs CVaR) plus a cost-per-protected-service metric is enough.
- *Graph-based network optimisation across many ports:* overreach for one importer.

### Gaps
- PortWatch AIS processing details (how a "transit" is defined) were not documented on the page I read.
- I did not verify current PortWatch coverage of Hormuz for 2026.
- I did not fetch the `searoute` package page, so its coverage and accuracy claims are unverified.

---

## Q4. Worked case: computed numbers, hand-verifiable

### Takeaway
On a fictional KEZAD distributor (3 SKUs, 5 FEUs, options WAIT / COD-to-Khor-Fakkan-plus-truck / air), all evaluated on the same 10,000 simulated scenarios:
- Fixed routing has mean modelled cost AED 232,144.
- A competent rule-based planner gets AED 95,055.
- The risk-neutral stochastic MIP gets AED 79,654, about 16% better than the rule. The paired difference is −15,401 ± 220 (95% CI).

The optimiser's main edge is not over-protecting already-covered SKUs. Two honesty findings:
- The deterministic MIP's planning objective (AED 50,644) understates its own simulated mean (AED 82,102) by 38%.
- Under stress, the rule-based policy's tail risk is about as good as the CVaR policy's.

### Cited Findings (anchors for assumed inputs)
- Storage after free time of USD 25/TEU/day (14 free days) drives the WAIT cost. — [Tradlinx/Maersk](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- The Emergency Freight rate (USD 3,000 per 40′) and Abu Dhabi empty-return fee (USD 1,200 per 40′) are common to all options, so they are excluded from the comparison and noted as cash. — [Tradlinx/Maersk](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- Khor Fakkan delays of more than 10 days and truck shortages anchor the KF delay distribution and the truck-slot cap. — [Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)
- Khorfakkan–Dubai is 130 km, which anchors a ~250 km assumed haul to KEZAD. — [Drewry/HSN](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)

### Inferences
**Inputs (all ASSUMED unless cited). Weekly buckets, horizon T = 8 weeks, AED (peg 3.6725 AED/USD).**

| SKU | Demand/wk | On hand | Unit value | Shortage penalty (AED/unit-week) | Holding (0.4% of value/wk) | Air kg/unit |
|---|---|---|---|---|---|---|
| A cordless drill kit | 200 | 300 | 250 | 60 | 1.00 | 3 |
| B tile adhesive 25 kg | 1,000 | 2,500 | 20 | 4 | 0.08 | not air-able |
| C LED panel | 400 | 600 | 60 | 15 | 0.24 | 2 |

Containers (FEU): K1 = A 800; K2 = B 2,000; K3 = B 2,000; K4 = C 1,600; K5 = A 400 + C 800.

Options and planning arrival week at KEZAD:
- **WAIT (contracted routing):** arrival week 6. Cost AED 4,456 = 21 chargeable days × 2 TEU × USD 25 × 3.6725 (= 3,856) + AED 600 normal drayage.
- **KF (COD + bonded truck):** arrival week 3. Cost AED 5,800 = COD fee 1,800 + truck 2,800 + extra handling/customs/docs 1,200. Capacity: 3 containers (truck slots).
- **AIR (new buy):** arrival week 2. Freight AED 18/kg, so A costs AED 54/unit and C AED 36/unit. Allotment 1,200 kg.
- **Excluded common cash:** AED 15,424 per container (Emergency Freight + return fee). Counting it inside the option comparison would double-count, because it is paid whatever is chosen.

Stochastic model [SIMULATED]. One common shock per scenario, so all WAIT boxes share a fate (correlated):
- WAIT arrival week: {4: .15, 5: .20, 6: .30, 7: .20, 8: .10, 9 = beyond horizon: .05}
- KF arrival week: {3: .6, 4: .3, 5: .1}
- AIR arrival week: {2: .85, 3: .15}
- Demand: Normal(mean, CV 0.25), clipped at 0.
- Seeds: optimisation seed 7 (S = 300); evaluation seed 2026 (N = 10,000), the same draws for every policy.

**Hand check, P0 fixed routing (deterministic):**
End-of-week net inventory:
- A: 100, −100, −300, −500, −700, 300, 100, −100. Unit-weeks short = 1,700, × 60 = 102,000.
- B: 1,500, 500, −500, −1,500, −2,500, 500, −500, −1,500. Short 6,500, × 4 = 26,000.
- C: 200, −200, −600, −1,000, −1,400, 600, 200, −200. Short 3,400, × 15 = 51,000.

Penalty = 179,000. Holding = 500 + 200 + 240 = 940. Spend = 5 × 4,456 = 22,280. **Total = 202,220.** This matches the script.

**Hand check, P4 deterministic MIP:**
Decision: KF for K1, K3, K4; WAIT for K2, K5; air 100 units of A.
- Spend = 3 × 5,800 + 2 × 4,456 + 100 × 54 = 31,712.
- Inventory:
  - A: 100, 0, 600, 400, 200, 400, 200, 0.
  - B: 1,500, 500, 1,500, 500, −500, 500, −500, −1,500. Short 2,500.
  - C: 200, −200, 1,000, 600, 200, 600, 200, −200. Short 400.
- Penalty = 2,500 × 4 + 400 × 15 = 16,000.
- Holding = 1,900 × 1 + 4,500 × 0.08 + 2,800 × 0.24 = 2,932.

**Total = 50,644.** This matches the solver.

**Results** (cost and spend in AED; MC = 10,000 evaluation scenarios; the MC standard error of the mean is 220–1,243):

| Policy | Decision | Spend | Deterministic total | MC mean | MC SD | VaR95 | CVaR95 | MC unit-weeks short | MC fill rate | P(A short) |
|---|---|---|---|---|---|---|---|---|---|---|
| P0 fixed routing | all WAIT | 22,280 | 202,220 | 232,144 | 124,272 | 488,717 | 544,151 | 13,640 | 0.502 | 1.00 |
| P1 cost-min (spend only) | same as P0 | 22,280 | 202,220 | 232,144 | — | — | 544,151 | 13,640 | 0.502 | 1.00 |
| P2 rule-based (lowest days-of-cover first, tie-break cargo value; air 1 week of demand for air-able SKUs with cover < 2 wk, capped) | KF: K1, K4, K5; air A 200, C 300 | 47,912 | 79,568 | 95,055 | 23,684 | 138,599 | 153,922 | 8,134 | 0.667 | 0.58 |
| P3 service-protect (min unweighted unit-weeks short, then cost) | KF: K2, K3, K5; air A 100, C 450 | 47,912 | 72,654 | 110,254 | 50,351 | 220,521 | 255,263 | 3,919 | 0.789 | 0.94 |
| P4 deterministic MIP | KF: K1, K3, K4; air A 100 | 31,712 | 50,644 | 82,102 | 33,691 | 151,612 | 177,499 | 5,161 | 0.723 | 0.85 |
| P5 SAA mean-MIP | KF: K1, K3, K4; air A 202.3, C 62.9 | 39,500 | 57,337 | **79,654** | 26,925 | 135,113 | 157,294 | 4,855 | 0.741 | 0.63 |
| P6 SAA CVaR90-MIP | KF: K1, K3, K4; air A 280.5, C 179.2 | 47,912 | 62,946 | 81,196 | **21,954** | **126,057** | **145,293** | 4,535 | 0.759 | 0.48 |

Paired differences vs P2 (same 10,000 scenarios; mean, 95% CI, and share of scenarios where the policy beats P2):

| Policy | Mean difference vs P2 | 95% CI | Beats P2 in |
|---|---|---|---|
| P0 | +137,089 | ±2,101 | 4.0% |
| P3 | +15,199 | ±635 | 38.6% |
| P4 | −12,953 | ±324 | 81.7% |
| P5 | −15,401 | ±220 | 93.1% |
| P6 | −13,859 | ±186 | 93.5% |

**Interpretation [REC]:**
1. **Weak baselines exaggerate.** Against fixed routing, every response looks like a saving of about AED 137k–152k. Against a competent rule, the optimiser saves about AED 13k–15k per event (~14–16%). Report the latter.
2. **Why the optimiser wins.** The rule diverted K5 (A + C), whose SKUs were already covered by K1 and K4 plus air. Meanwhile B (low value, high volume) ran 6,500 unit-weeks short. The MIP diverts K3 (B) instead.
3. **The metric choice drives the decision.** "Service-protect" on unweighted unit-weeks diverts the bulky, cheap B containers and worsens both mean and tail cost. Weight shortages by business impact, or report per-SKU service.
4. **Flaw of averages.** P4 planned on quoted lead times shows 50,644, but its simulated mean is 82,102 (+62%; the plan understates by 38%). SAA in-sample is 77,747 vs out-of-sample 79,654 (+2.5%), which shows why optimisation and evaluation seeds must be separate.
5. **Risk trade.** P6 lowers CVaR95 by 12,001 vs P5 (145,293 vs 157,294) for +1,542 in mean cost, mainly by buying more air units (spend +8,411).
6. **Sensitivity to KF truck slots** (deterministic MIP re-solved):

| KF truck slots | MIP objective (AED) |
|---|---|
| 1 | 81,756 |
| 2 | 65,140 |
| 3 | 50,644 |
| 4 | 50,428 |
| 5 | 50,428 |

   Value flattens after 3 slots, so the third slot is worth about AED 14.5k and the fourth only about AED 216. This is a clean "what is one more truck slot worth" talking point.
7. **Stress tests** (`stress.py`): policies are fixed at base assumptions and re-evaluated on new draws. Values are MC mean / CVaR95 in AED.

| Policy | KF congestion (KF arrival {3:.2, 4:.4, 5:.3, 6:.1}) | Longer closure (WAIT arrival {6:.2, 7:.3, 8:.3, 9+:.2}) | Demand CV 0.5 |
|---|---|---|---|
| P2 rule | 111,410 / 197,742 | 113,467 / 168,512 | 108,480 / 198,250 |
| P4 deterministic MIP | 107,636 / 235,281 | 104,437 / 209,074 | 101,130 / 239,246 |
| P5 SAA | 99,761 / 207,850 | 97,842 / 184,701 | 96,551 / 213,062 |
| P6 CVaR | 96,825 / 189,078 | 96,160 / 168,695 | 96,072 / 195,622 |

   The deterministic MIP's tail is worse than the simple rule in every stress. CVaR roughly ties the rule on tail and beats it on mean. The headline should be "the optimised plan is cheaper on average and no worse in the tail than a good rule", not "the optimiser is safer".

**Known simplifications** (to state in the project):
- Backlog, not lost sales.
- No further POs arrive within 8 weeks, so end-of-horizon backlog for B is an artefact.
- WAIT and KF delays are perfectly correlated across containers.
- COD acceptance is assumed certain.
- Air units are treated as incremental buys whose purchase price isn't counted as cost (it is cash; see Q6).
- Penalties are invented.

### Gaps
- No public source found for a UAE COD fee, the Khor Fakkan→KEZAD truck rate during the crisis, or air rates in 2026. All are ASSUMED.
- The shortage penalties are not empirically grounded. A real version would derive them from gross margin plus a customer-loss probability.

---

## Q5. Fair experimental design

### Takeaway
[REC] Pre-register everything:
- detection thresholds and calibration windows
- policy rules
- penalty weights and seeds
- acceptance criteria

Do this before looking at holdout periods. Compare against a competent rule-based planner, not fixed routing. Evaluate all policies on the same out-of-sample scenarios with paired CIs. Treat system-wide effects as explicit capacity caps and stress scenarios rather than ignoring them.

### Cited Findings
- [DOC] A clean, documented onset date and magnitude for the Red Sea holdout: Red Sea Crisis period from 17 Nov 2023; Suez −45% and Cape +67% vs the 2022–Oct 2023 baseline. — [World Bank notebook](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html)
- [DOC] Hormuz effectively closed to containers since 28 Feb 2026, a second, UAE-relevant event. — [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)
- [DOC] Evidence of system-wide effects: congestion transfer to Khor Fakkan (delays of more than 10 days), truck shortages, customs backlogs, and price rises from strong demand for alternative routes. — [Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)
- [DOC] Limited bypass relief: Etihad Rail at best 50,000 TEU a year; Khorfakkan road capacity likely a fraction of port headroom. — [Drewry/HSN](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)

### Inferences
**Detection split [REC]**
- *Calibrate:* 2019–2022 PortWatch, excluding 2020 Q2 or flagging it as COVID.
- *Validate:* Jan–Oct 2023.
- *Holdout 1:* Red Sea, Nov 2023–2024. Score detection lead time vs the 17 Nov 2023 onset, false alarms per year in the 2019–2023 non-event period, and days to detect.
- *Holdout 2:* Hormuz 2026. A live test; freeze the data snapshot date.
- Fix k (e.g. robust z < −3 for 3 consecutive days) and the baseline window in a committed file before running the holdouts. If thresholds are changed after viewing the holdout, report both the original and the revised results.

**Leakage prevention**
- Baselines use only past data (trailing windows; same-season prior years).
- The centred 7-day mean in the World Bank notebook uses future days. For live detection use a trailing mean.
- PELT is retrospective: use it for labelling or evaluation only.
- Optimisation scenarios (seed 7) are separate from evaluation scenarios (seed 2026).
- Lead-time distributions are calibrated on information available at decision time (advisories up to date D).

**Baseline ladder**

| Policy | Status in worked case |
|---|---|
| P0 fixed contracted routing | Computed |
| P1 cost-min on spend only (shows it collapses to P0) | Computed |
| P2 competent rule-based planner, rule written down before seeing results | Computed |
| P3 service-protect | Computed |
| P4 deterministic MIP | Computed |
| P5 stochastic MIP | Computed |
| P6 CVaR MIP | Computed |
| P7 AI-assisted (an LLM proposes the plan from the same information set; scored by the same simulator and seeds) | Not computed. Also record the prompt and model version. An AI's review of the plan is not expert validation. |

**Acceptance criteria, written before running [REC example]:**
- (i) The chosen policy beats P2 on paired mean cost with a 95% CI excluding 0.
- (ii) CVaR95 is no worse than P2 by more than 5%.
- (iii) Per-SKU fill rate does not fall below P2 for any SKU by more than 5 points.
- (iv) The result holds in at least 3 of 4 stress scenarios.

In the worked case P5 passes (i). For (ii), under base assumptions P5's CVaR95 of 157,294 is 2.2% worse than P2's 153,922, which is within 5%, so it passes. Criteria (iii) and (iv) still need per-SKU fill output and should be checked.

**Sensitivity and structural uncertainty**
- One-at-a-time: truck slots, COD fee, air rate, penalties.
- Distribution shifts: as in the stress tests.
- Structural alternatives: correlated vs independent delays; backlog vs lost sales; COD acceptance probability below 1; a COD fee that rises with demand (competition for capacity).

**System-wide effects**
- *Represent:*
  - congestion transfer as a shifted KF delay distribution, or a KF delay that grows with the number of boxes diverted market-wide (an exogenous scenario parameter)
  - inland truck capacity as a hard cap
  - extra handling as a cost line
  - customs or document restrictions as option-infeasibility flags (e.g. the phytosanitary example)
  - increased variability as wider distributions
- *Exclude (say so):* the importer's own effect on port congestion, which is negligible for one small importer; carrier network re-optimisation.

**Reproducibility:** pinned package versions (PuLP 2.9.0, HiGHS 1.16, numpy 2.5.3), seeds, a single `python -I case.py` entry point, results written to JSON, and a hand-check sheet reproducing P0 and P4 in Excel.

### Gaps
- I did not verify whether PortWatch's Hormuz series is affected by AIS spoofing or jamming in 2026; this should be checked before using it as a holdout.

---

## Q6. Metrics, with formulas and a value taxonomy that prevents double counting

### Takeaway
[REC] Every metric should be one of four kinds, and the kinds should never be added together:
- cash outflow
- operating cost
- expected (modelled) shortage cost
- stock/value measure

"Total modelled logistics cost" in the case = incremental option spend + air freight + holding cost + shortage penalty. It excludes cargo value, the purchase price and common surcharges.

### Cited Findings
- [DOC] D&D, storage and return fees are real cash lines that depend on location and tariff, and can be disputed or waived. — [Tradlinx/Maersk](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/); [FMC](https://www.fmc.gov/fmc-publishes-final-rule-on-detention-and-demurrage-billing-practices/)
- [DOC] Safety stock service level is defined as the probability of meeting demand during lead time without a stockout. That is cycle service level, which is distinct from fill rate. — [Wikipedia](https://en.wikipedia.org/wiki/Safety_stock)

### Inferences
**Metric definitions [REC]**

*Time and delivery*
- **Delay (days)** = actual availability date − planned availability date, per container. Report the mean, P90 and max.
- **OTD** = containers available on or before the promised date ÷ all containers.
- **Variability** = SD (or P90 − P50) of door-to-door lead time.
- **Recovery time:**
  - TTR (time to recover) = days from disruption onset until the SKU returns to target cover or zero backlog.
  - TTS (time to survive) = days of cover at onset before a stockout with no response. In the case, A = 1.5 weeks, B = 2.5 weeks, C = 1.5 weeks.

*Spend*
- **Transport cost** = Σ freight + COD fee + inland haul (cash).
- **Handling** = Σ extra lifts, storage and documentation fees (cash).
- **D&D exposure** = Σ_k max(0, days_k − free_k) × tariff rate (cash, expected or actual). E.g. WAIT: 21 days × 2 TEU × USD 25 = USD 1,050.
- **Emergency spend** = air/sea-air freight + emergency surcharges attributable to the response (cash). Common surcharges are reported separately.

*Shortage and service*
- **Shortage exposure (unit-days or unit-weeks short)** = Σ_t Σ_s max(0, −I_{s,t}). In the case P0 = 11,600 unit-weeks (deterministic).
- **Fill rate** = Σ served immediately from stock ÷ Σ demand.
- **Cycle service level** = P(no stockout in cycle). Do not mix it with fill rate.

*Inventory*
- **Carrying cost** = Σ h_s × I⁺_{s,t}, where h = annual rate × unit value ÷ periods. It is operating (opportunity) cost, not cash.

*Capacity and totals*
- **Utilisation** = slots used ÷ slots available (truck slots, air kg).
- **Total modelled logistics cost** = incremental spend + carrying cost + expected shortage penalty, in the same currency and horizon.
- **Cost per unit of protected service** = (cost of policy − cost of P2) ÷ (unit-weeks short avoided vs P2). Example: P6 vs P2 = −13,859 ÷ 3,599 is negative, i.e. both cheaper and better. P3 vs P2 = +15,199 ÷ 4,215 = AED 3.6 per unit-week protected, which is below A's or C's penalty but close to B's. So it is a judgment call that depends on which SKU is protected.

**Value taxonomy and double-counting rules [REC]**

| Concept | What it is | In "total modelled cost"? |
|---|---|---|
| Cargo value | Invoice value of goods in the box; the exposure base for insurance | No. Never add it to costs. |
| Inventory value | Book value of stock on hand or in transit | No. Only its carrying charge is counted. |
| Cash expenditure | Actual payments (freight, fees, air, extra purchases) | Report separately. Includes the purchase price of air units, which is not a cost if those units would have been bought anyway. |
| Operating cost | Spend + carrying cost attributable to the decision | Yes |
| Expected shortage cost | Modelled penalty × unit-weeks short (a proxy for lost margin and goodwill) | Yes, but label it modelled, not lost money |
| Actual loss | Realised lost margin or customer penalties after the event | Only in ex-post review, never mixed with simulated cost |
| Opportunity cost | Capital tied up (already inside carrying cost) | Don't add separately if it's already in h |

Rules:
1. Common costs (Emergency Freight, return fees) are excluded from the option comparison but shown in the cash report.
2. Don't count both lost margin and a penalty that already includes margin.
3. Holding cost on in-transit stock counts once, at whoever owns the goods; FOB means the importer owns them from loading.
4. Simulated savings vs a baseline are "modelled cost differences", not "savings".

### Gaps
- No source fetched for industry-standard definitions of TTR/TTS. These definitions follow common supply-chain resilience usage (Simchi-Levi), not verified this session.
- No UAE-specific carrying-cost rate was found; the 20% a year is ASSUMED.
