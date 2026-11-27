---
title: "Against the Current — Research, Strategy and Methodology Report"
subtitle: "Project 04 of The Intelligent Chain · prepared for Akash Gajjar · research date 27 November 2026"
---

# Rerouting a UAE importer through Hormuz

**Bottom line.** *Against the Current* is worth building, on a **CONDITIONAL GO**, if you change what it is about. Since **28 February 2026** the Strait of Hormuz has been effectively closed or severely restricted, and it was still not normalised in late November 2026. That makes the strongest version of the project a **planning tool for an importer at a fictional KEZAD distributor whose containers are stuck behind a closed strait**. It should not be a general maritime observatory, and it should not be a terminal-operations optimiser. The real UAE response gives the project a live, defensible anchor: bonded trucking and rail from Khor Fakkan and Fujairah into the Gulf-side markets, carrier-imposed changes of discharge port, and emergency surcharges. Abu Dhabi job advertisements reward **importer-side planning and analytics** (Excel, Power BI, forecasting, inventory, freight operations). They do not reward berth-allocation solvers. Two data sources were actually tested in this research: **IMF PortWatch** and the **`searoute`** package. Both work and both show the Hormuz collapse: 4 transits on 10 October 2026 against 69 a year earlier. PortWatch's newest record was about seven weeks old and its licence is still unconfirmed. Every other public source was **not tested from this environment**. The brief contains one important factual error: **Shanghai→Jebel Ali traffic does not use Suez.** It goes via Malacca and Hormuz, and there is no sea detour around a closed Hormuz. A hand-checkable worked case was actually run, with every number **SIMULATED/ASSUMED**. It shows that a competent rule-based planner already captures most of the available benefit. The stochastic optimiser's edge over that rule is **about 16% of mean modelled cost**, and in the tail it does not beat the rule. That is an honest, interview-worthy finding. It is not evidence of real savings. Coding should wait until six conditions are met (listed at the end): dataset access re-tested from your own Mac, a frozen and dated source snapshot, pre-registered thresholds and policies, a decision on the typography overlap, questions put to real practitioners, and a narrowed scope.

> **How to read this report.** Every factual claim carries an inline source link and date. The following labels are used throughout:
> **[FACT]** documented and sourced · **[ASSUMED]** an explicit modelling assumption · **[HYPOTHESIS]** a testable claim not yet tested · **[REC]** a recommendation by the research team (not industry-documented) · **[UNVERIFIED]** seen only as a headline, a secondary source or prior knowledge, and must be checked before publication · **[SIMULATED]** an output of the worked-case model.
> Section numbering follows Section 26 of the brief. The decision register and the GO / CONDITIONAL GO / NO-GO verdict required by Section 28 come after Section 27.

---

## 1. Executive summary

### 1.1 The problem has changed since the brief was written

The brief frames maritime disruption around Suez, the Red Sea and Panama, with Hormuz as one item on a list. Research conducted on 27 November 2026 shows Hormuz is no longer one item. It is **the defining event for every UAE logistics employer this year**. US and Israeli strikes on Iran on 28 February 2026 were followed by Iran closing the strait to foreign shipping. UNCTAD reports that daily crossings fell about **95%** in early March from roughly 120 ships per day, and remained "significantly below normal through September" ([UNCTAD Review of Maritime Transport 2026 overview, 26 Nov 2026](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)). In the week ending 18 November 2026, UKMTO still recorded transits about **65% below pre-war levels**, with the threat rated "severe" ([Iran International, 21 Nov 2026](https://www.iranintl.com/en/202611215184)). Jebel Ali's Q2 2026 container volume reportedly fell **90.1%** year on year. Cargo shifted to Khor Fakkan, Fujairah, Jeddah and overland road and rail ([Seatrade Maritime, c. Nov 2026](https://www.seatrade-maritime.com/ports-logistics/dp-world-shifts-1m-teu-through-alternative-corridors-amid-hormuz-closure)). AD Ports Group reported UAE container throughput **down 57%** year on year in Q3 2026, while group revenue rose 48% on shipping, logistics and feeder services ([The National, 11 Nov 2026](https://thenationalnews.com/business/economy/2026/11/11/ad-ports-profit-jumps-73-due-to-efforts-to-mitigate-effect-of-hormuz-closure)).

The proposed "reroute via east-coast port plus road or rail" policy is therefore not hypothetical. It is how UAE trade has actually been moving since March. Dubai Customs Notice 03/2026 (8 March 2026) set up bonded trucking from Khor Fakkan and Fujairah to Jebel Ali ([Al Tamimi, 18 Mar 2026](https://www.tamimi.com/news/uae-bonded-trucking-to-jebel-ali-via-khorfakkan-fujairah/)). AD Ports ran 800 trucks plus four daily Etihad Rail trips through bonded corridors by mid-April ([AD Ports Group, 16 Apr 2026](https://www.adportsgroup.com/en/news-and-media/2026/04/16/ad-ports-group-leverages-integrated-logistics-network-to-ensure-trade-resilience)). A direct Fujairah Terminals → ICAD rail service launched on 20 September 2026 ([The National, 20 Sep 2026](https://www.thenationalnews.com/news/uae/2026/09/20/etihad-rail-launches-direct-cargo-service-between-fujairah-and-abu-dhabi-under-port-partnership/)).

### 1.2 Recommendation in one paragraph

**[REC]** Build a **tightly scoped version of focal area C**. Frame it from the point of view of an **inbound supply planner at a fictional KEZAD-based distributor**. Use **real public data for the upstream signal**: IMF PortWatch chokepoint transits and UAE port calls, plus `searoute` geometry. Use **transparently simulated data for everything the planner owns**: purchase orders, containers, stock, demand, truck slots and costs. The central decision is which inbound containers to leave on the carrier's routing, which to put through a change of destination to an east-coast port with bonded inland haul, how much to air-freight, and which SKUs to protect from stock, all under scarce truck and air capacity. Use the **Red Sea 2023–24** episode as a clean, out-of-sample holdout for the detection layer. Use **Hormuz 2026** as the live, UAE-centric case, with all sources frozen at a dated snapshot. Reject focal area B, terminal operations planning, as the primary use case. Its data is proprietary, its decisions sit with terminal planners who have 5+ years' experience, and it does not match the roles you can realistically win.

### 1.3 What the evidence says about feasibility

| Question | Short answer | Confidence |
|---|---|---|
| Is there real, free, current data for the disruption signal? | Yes. IMF PortWatch returned real rows via its ArcGIS REST endpoint without a key ([PortWatch methodology](https://portwatch.imf.org/pages/data-and-methodology)) | High on access; medium on freshness (~7-week lag observed) and licence (unconfirmed) |
| Is there public shipment-level, inventory or cost data for a UAE importer? | No. It must be simulated and labelled | High |
| Does an optimiser beat a competent planner? | In the toy case, by about 16% of mean modelled cost, with no tail advantage | Medium (toy case, invented penalties) |
| Do employers want this? | They want Excel, Power BI, forecasting, inventory and freight skills. An importer-decision framing fits; terminal optimisation does not | Medium (23 fully read adverts, non-random sample) |
| Is it distinct from *Grounded No More*? | Yes, if it leads with real recurring public data, LP/MIP rather than greedy heuristics, change-point detection, and an evaluated LLM layer. The typography overlap (IBM Plex Mono) needs a decision | High |
| Is it buildable on a MacBook Air M4? | Yes, as a static site with precomputed outputs. Estimated 110–210 hours for the full scope, 60–110 for a minimum viable version (high uncertainty) | Medium |

### 1.4 Five findings that should shape the project

1. **The brief's Suez premise is wrong for Asia→UAE.** A real `searoute` 1.6.0 run gives Shanghai→Jebel Ali as 5,710 nautical miles via Malacca and Hormuz. Restricting Suez changes nothing. Restricting Hormuz makes Jebel Ali unreachable by sea, with a route length of zero. Suez versus the Cape matters only for Europe/Mediterranean→UAE legs: Rotterdam→Jebel Ali is 6,262 nm via Suez and 11,045 nm via the Cape, +76%. **[FACT, computed this session]**
2. **The binding constraint in 2026 was on land, not at the berth.** Khor Fakkan's trucks went from about 100 to about 7,000 per day ([Al-Monitor/Reuters, 6 May 2026](https://www.al-monitor.com/originals/2026/05/gulfs-fragile-trade-lifeline-hangs-two-eastern-uae-ports)). Drewry puts Khor Fakkan's practical gateway capacity at only about 3–3.5M TEU ([Enterprise AM, 9 Nov 2026](https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/)), and Etihad Rail at "at best 50,000 TEU per year" of relief ([Drewry via Hellenic Shipping News, 17 Mar 2026](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)). Truck slots are therefore the right scarce resource to optimise.
3. **The importer's planner does not route ships.** Carriers changed ports of discharge unilaterally, for example Maersk's "Jebel Ali (via Fujairah)" advisory of 11 September 2026 ([Tradlinx summary of Maersk advisories](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)). The application must recommend only what an importer can do: request a change of destination, choose the inland mode and container priority, expedite, delay or consolidate open purchase orders, and protect or reallocate stock.
4. **A good baseline removes most of the "wow".** Against fixed routing, every response policy looks like it saves AED 137,000–152,000 per event. Against a competent rule-based planner, the best optimiser saves AED 15,401 ± 220 (95% CI) on mean modelled cost. Under stress, its tail risk is roughly the same as the rule's. **[SIMULATED]**
5. **AI should be tested, not assumed.** The existing portfolio contains no LLM work, so a grounded LLM brief is new capability. It must be evaluated against a deterministic template using the same evidence. "Templates are sufficient" is an acceptable result, and it feeds directly into *The Decision Gap*.

---

## 2. Project recommendation and final proposed scope

### 2.1 Comparing the three focal areas

The brief asks for a comparison of three focal areas against nine criteria. The scores below are **[REC] analyst judgement** on a 1–5 scale. Each score rests on evidence in this report: employer relevance on Section 5, data on Section 7, and differentiation on Section 19's audit of your existing repositories. Weights are not applied, because the decisive criteria (employer relevance, data availability and validation) all point the same way.

| Criterion | A. Disruption monitoring + downstream resilience | B. Port/terminal operations planning | C. Integrated case: corridor → port → inland → inventory |
|---|---|---|---|
| Employer relevance (entry level) | 3: analytics roles value KPI monitoring | 1: berth/yard planning is done in a terminal operating system (TOS) by planners with 5+ years ([Gulftainer advert](https://www.jobsaisle.com/job/terminal-planning-superintendent-urgent-hiring-gulftainer-a0383483)) | 5: inventory, landed cost, freight ops and Excel/Power BI map directly to planner and analyst adverts |
| Public data quality | 4: PortWatch tested | 1: berth, yard and crane data are proprietary; academic instances are synthetic | 3: real upstream, simulated downstream (unavoidable) |
| Operational realism | 3: monitoring alone stops short of a decision | 2: without TOS data, realism is illustrative | 4: grounded in documented 2026 UAE practice |
| Analytical depth | 3: detection statistics | 4: MIP-heavy, but off-target | 5: detection + MIP + Monte Carlo + CVaR + metrics |
| Visual storytelling | 4: maps, small multiples | 3: isometric yards | 5: the physical chain *is* the story |
| Ability to validate | 4: Red Sea holdout possible | 1: no ground truth | 3: detection validated on history; decisions validated only against baselines and stress tests |
| Feasibility | 5 | 2 | 3: needs strict scope control |
| Personal learning value | 3 | 3 | 5: closes your maritime knowledge gap where it meets your inventory strength |
| Differentiation from *Grounded No More* | 4: real recurring data, change points | 3 | 4: LP/MIP, real data, evaluated AI; must avoid re-running the GNM simulation pattern as the headline |

**Verdict [REC]:** choose **C, narrowed to one decision-maker**, the importer's inbound planner. Keep a slim version of **A** as the evidence layer that triggers the decision. **Drop B** as a workspace and keep only the port KPIs (port calls, waiting) as context. This follows the brief's instruction not to "combine every maritime problem into an unnecessarily large application".

### 2.2 Revised central research question

The brief's question (route, expedite, consolidate, delay or protect) is broadly right but assumes the planner controls routing. **[REC]** Re-word it:

> **When a maritime chokepoint serving the UAE is disrupted, how should an importer's inbound planner decide which in-transit containers to leave on the carrier's routing, which to divert through an east-coast port with bonded inland haul, how much to expedite by air, and which SKUs to protect from stock, given scarce truck and air capacity, uncertain arrival times and finite budget, and how much better is an optimised plan than a competent planner's rule of thumb?**

Two supporting questions keep the project honest:

- **Detection:** can a transparent statistical rule on public AIS-derived transit counts flag a chokepoint disruption early enough to matter, without too many false alarms? Tested on Red Sea 2023–24 as a holdout.
- **Communication:** does a grounded LLM brief explain the recommendation better than a deterministic template, without unsupported claims? Tested with a three-arm evaluation (Section 15).

### 2.3 Primary use case and fictional entity

**[REC]** Model a **fictional mid-sized distributor in KEZAD (Abu Dhabi)** that imports hardware, building materials and electrical goods from Asia, with some lines from Europe. The worked case uses a drill kit, tile adhesive and LED panels. The company name, logo and brand must be invented. Check that the chosen name does not match a real KEZAD tenant. Real port names (Khalifa Port, Jebel Ali, Khor Fakkan, Fujairah) may appear as **geography only**, with a persistent statement that the application has no access to any operator's data (brief Section 10). The planner's authority is limited to the levers in Section 6.3.

### 2.4 Scope: what is in and what is out

| In scope (v1) | Out of scope (v1) |
|---|---|
| Chokepoint observatory: 4–6 chokepoints, weekly, PortWatch (REAL) | Real-time AIS streams, vessel tracking |
| UAE port-activity context: Jebel Ali/Khalifa vs Fujairah/Khor Fakkan port calls (REAL, labelled as calls, not TEU) | Terminal berth/yard/crane optimisation |
| Detection rule (robust z-score) with Red Sea holdout; change points for labelling | Deep-learning ETA or congestion forecasting |
| Domino ledger / "Follow one box" from strait to shelf | Carrier network design, liner service optimisation |
| Response Lab: rule vs MIP vs stochastic/CVaR policies on matched scenarios | Agentic AI, chatbots, live LLM calls from the browser |
| Grounded LLM brief vs template evaluation (offline, precomputed) | Emissions calculations (insufficient methodology for an importer view) |
| Excel workbook replicating the worked case; SQL layer; Power BI dashboard | Supplier re-sourcing optimisation (mentioned as a lever only) |

### 2.5 Corrections to the brief's premises

| Brief premise | Evidence | Consequence |
|---|---|---|
| Suez/Cape is a key UAE route choice | Shanghai→Jebel Ali goes via Malacca + Hormuz (searoute run, Section 7.4) | Suez/Cape belongs only to Europe→UAE legs; Hormuz has **no sea detour** |
| The planner chooses reroutes | Carriers imposed port-of-discharge changes ([Tradlinx/Maersk](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)); a change of destination needs carrier approval and prepayment ([Maersk FAQ](https://maersk.com/support/faqs/destination-change-after-bill-of-lading)) | Model the reroute as a **change-of-destination request with acceptance risk**; carrier-imposed changes are exogenous |
| Red Sea is the headline case | Hormuz 2026 is live and UAE-centric | Hormuz = primary narrative; Red Sea = clean detection holdout |
| "Port intelligence" compares port performance | PortWatch counts calls and models tonnage; CPPI measures vessel time in port, not container dwell | Port panels must be labelled carefully (Section 7.6) |
| The design draft's hero line "6,000 extra nautical miles" | Not true for Asia→UAE; Rotterdam→Jebel Ali via the Cape adds 4,783 nm | Re-write the hero statement around Hormuz (Section 16) |

### 2.6 Recommended product structure

```
AGAINST THE CURRENT  (static site, five chapters)
 00 Story ........ 60-second editorial landing: what happened, what it did to one importer
 01 Observatory .. REAL: chokepoint transits, UAE port calls, detection, holdout score
 02 Domino ....... REAL -> DERIVED -> ASSUMED -> SIMULATED ledger; "Follow one box" mode
 03 Response Lab . SIMULATED: rule vs optimiser vs risk-aware plans, frontier, stress
 04 Method ....... sources, provenance legend, limitations, AI evaluation, Excel/SQL links
```

---

## 3. Global maritime industry research

This section separates **CURRENT** conditions (2026, as of 27 November) from **HISTORICAL** ones (before 2026). Figures from aggregators, vendor blogs or Wikipedia are flagged **[SECONDARY]**. Before any of them appear on the public site, check them against the primary source. The backbone source is UNCTAD's ***Review of Maritime Transport 2026: "Shipping at a crossroads: Navigating risks, sustainability and resilience"***. This edition was **verified as published on 26 November 2026**, the day before this research ([UNCTAD publication page](https://unctad.org/publication/review-maritime-transport-2026); [overview PDF](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf); [UN Geneva press conference](https://www.unognewsroom.org/story/en/3335/unctad-press-conference-review-of-maritime-transport-2026)). The brief asked whether a November 2026 edition existed. It does, and its headline is that global maritime trade is "set to stall in 2026".

### 3.1 Strait of Hormuz (CURRENT; the headline issue)

**What happened and when.** On 28 February 2026 the US and Israel struck Iranian targets. Iran closed Hormuz to foreign shipping, and on 2 March the IRGC confirmed closure to "unfriendly nations" ([Wikipedia: 2026 Strait of Hormuz campaign, citing The Independent and others](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_campaign) [SECONDARY]). On 5 March P&I cover was withdrawn, leaving the strait "legally open but effectively closed" ([Wikipedia: 2026 Strait of Hormuz crisis](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_crisis) [SECONDARY]). The rest of the year was volatile:

- a US air campaign (from 19 March);
- a declared ceasefire (8 April) that the IMO says did not stop attacks;
- a US naval blockade of Iranian ports (12–15 April);
- a US–Iran memorandum (17 June);
- collapse of the truce (8 July) and reinstatement of the blockade (14–15 July);
- US confirmation (25 August) that mines had been cleared from the Traffic Separation Scheme, with more than 100 suspected mines identified.

Source for this chronology: [Wikipedia campaign page](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_campaign) [SECONDARY; individual events cite Reuters, AP, NYT].

**Evidence and magnitude.** UNCTAD gives ~120 ships per day before 28 February, a ~95% fall in early March, and traffic still "significantly below normal through September". About 3,200 ships (~4% of global gross tonnage) were inside the Gulf in early March. War-risk premiums rose from ~0.2% to ~1% of hull value within days ([UNCTAD RMT 2026 overview](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)). In the week to 18 November, UKMTO recorded **263 transits**: 115 outbound and 148 inbound, about half of them energy carriers, ~65% below pre-war. It also recorded six tanker attacks that week and 106 incidents since 28 February ([Iran International, 21 Nov 2026](https://www.iranintl.com/en/202611215184)). The IMO counted 138 confirmed incidents and 25 seafarer deaths as of 17 November ([Green Worldwide Shipping, Wk 47, 18 Nov 2026](https://www.greenworldwide.com/freight-market-update-week-47-2026/)).

**Conflicting figures you must not blend.** Sources differ in method, date and definitions. Show them side by side with their dates. Do not average them.

| Measure | Figure | Source and date |
|---|---|---|
| Transit decline, early March | ~95% from ~120/day | [UNCTAD, 26 Nov 2026](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf) |
| Transits, late April | "below 10% of pre-conflict traffic" (Lloyd's List data, includes some non-AIS ships) | [USNI News, 1 May 2026](https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows) |
| Transits, early September | "three a day … 96% below the 2025 norm" | [GlobalMilitary.net](https://www.globalmilitary.net/news/hormuz-transits-three-a-day-september-2026-gmn-data/) [SECONDARY, headline only] |
| PortWatch `n_total`, 10 Oct | 4 (vs 69 on 10 Oct 2025) | [IMF PortWatch query, tested](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2026+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json) |
| UKMTO, week to 18 Nov | 263/week, ~65% below pre-war | [Iran International, 21 Nov 2026](https://www.iranintl.com/en/202611215184) |
| Incidents since 28 Feb | 106 (UKMTO) vs 138 (IMO) | as above; differing definitions |
| Ships stranded inside the Gulf | ~3,200 (UNCTAD, early Mar); ~2,000 (IMO, 21 Apr); 600+ stuck plus 240 waiting (Aramco CEO, 11 May) | [UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf); [Wikipedia crisis page](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_crisis) [SECONDARY] |
| "Closed, Day 271" | Tracker headline; an overstatement given ~260 transits/week | [straits.live](https://straits.live/) [UNVERIFIED] |

**[HYPOTHESIS]** The gap between PortWatch's ~4/day in October and UKMTO's ~37/day (263/7) in November could mean three things: partial recovery between the two dates, PortWatch's AIS-only method undercounting dark transits, or different transit definitions. USNI reports that about 80% of transits used "shadow fleet" deceptive measures, and Lloyd's List tracks some ships passing without AIS ([USNI, 1 May 2026](https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows)). **PortWatch counts are therefore a lower bound.** This needs testing, not assuming.

**Affected trade and business responses.** Hormuz normally carries ~20% of global oil supply ([UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)). Brent passed $100 on 8 March and peaked at $126. QatarEnergy declared force majeure on 4 March, and Kuwait, Bahrain and Iraq followed. Urea prices were up ~50% by late March ([Wikipedia crisis page](https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_crisis) [SECONDARY]). Maersk, CMA CGM and Hapag-Lloyd suspended Hormuz transits (same source). COSCO resumed UAE and Gulf bookings on 25 March by discharging at Fujairah and moving cargo overland, mirroring an earlier CMA CGM arrangement. "Most other leading container lines have suspended Gulf bookings" ([Maritime Executive](https://maritime-executive.com/article/ocean-carriers-adapt-to-hormuz-shutdown-with-overland-routes)). China–Dubai freight rose from about $2,000 to $10,000–12,000 per container ([Seatrade Maritime](https://www.seatrade-maritime.com/ports-logistics/dp-world-shifts-1m-teu-through-alternative-corridors-amid-hormuz-closure)). Maersk set a Hormuz Emergency Freight rate of USD 3,000 per 40′ dry container ([Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)).

**Effect on inventory, reliability and cost; decisions made harder.** Importers faced several changes at once:

- an uncertain discharge port;
- new inland legs;
- storage-in-transit charges after 14 free days (USD 25/TEU/day, Maersk);
- empty-return fees at designated depots;
- a billing dispute over who pays routing-driven charges ([Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)).

The decisions that became harder were discharge-port choice, landed-cost quoting, buffer stock for GCC imports, and container prioritisation for scarce trucks. **Still relevant today: yes, and live.** UNCTAD's 2026 recommendations include "avoid[ing] charges for transiting the Strait of Hormuz", which implies tolls have been proposed or levied ([UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)).

### 3.2 Red Sea, Bab el-Mandeb and Suez (HISTORICAL crisis; CURRENT partial return)

**What happened.** From November 2023 (World Bank dates the crisis period from 17 November 2023), Houthi attacks pushed most container shipping around the Cape. Using PortWatch data, the World Bank's Chokepoints Monitor measured **Suez transits −45% and Cape +67%** against a 2022–October 2023 baseline ([World Bank Chokepoints Monitor notebook](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html)). UNCTAD's contemporaneous note records Suez transits −42% against the 2023 peak and Gulf of Aden tonnage −70%+ between early December 2023 and early February 2024. It also reports about +12 days on Asia–Europe (~30% longer), ~9% of global effective container capacity absorbed, and Shanghai–Rotterdam rates roughly doubling between 1 December and 1 February ([UNCTAD, Red Sea crisis note](https://unctad.org/news/red-sea-crisis-and-implications-trade-facilitation-africa)). The 2023 first-attack chronology (*Galaxy Leader*, 19 November 2023) and the late-2025 stand-down were **not verified** this session.

**2026 status.** A tentative Suez return in early 2026 was shelved after the Iran strikes. CMA CGM reversed its February return of FAL1, FAL3 and MEX, and Xeneta said hopes of a 2026 return were "shattered" ([Air Cargo News, 2 Mar 2026](https://www.aircargonews.net/supply-chains/2026/03/box-lines-unlikely-to-return-to-suez-canal-in-2026-following-middle-east-strikes/)). In September the Houthis seized a strategic port and island on Bab el-Mandeb, yet carriers restored services ([FreightWaves, 15 Sep 2026](https://www.freightwaves.com/news/houthi-gains-deepen-risk-as-carriers-restore-red-sea-services)). In the week to 15 November there were **57 containership Suez transits** (+73% YoY), with ~60% of Asia–Europe capacity routed via Suez. Drewry doubts the pace will hold into December and January because security is worsening ([Green Worldwide Wk 47, citing Drewry](https://www.greenworldwide.com/freight-market-update-week-47-2026/)). The Suez Canal Authority reported July 2026 revenue of $505m (+42% YoY), helped by Saudi crude rerouted to the Red Sea because of Hormuz ([Bloomberg via TT News, 8 Sep 2026](https://www.ttnews.com/articles/suez-canal-revenue-rises)). This is a paradox worth explaining: **Suez benefited from Hormuz.**

**Why it matters for the project.** The Red Sea episode is the ideal **holdout** for detection. It has a documented onset date, a documented magnitude, and a pre-crisis baseline in PortWatch. For a UAE importer, its operational relevance is limited to **Europe/Mediterranean-origin** lines, which go via Suez or the Cape.

### 3.3 Panama Canal (HISTORICAL drought; CURRENT recurring constraint)

The 2023–24 drought figures (a low of ~22 transits/day and a 44 ft draft) are **[UNVERIFIED]** this session. In 2026, a dry May–August led to pre-emptive restrictions: 32 vessels/day and a 48 ft Neopanamax draft in mid-September, and a record **$5.3m** transit-slot auction for an LPG carrier. After a wet October, capacity returned to 34 daily slots and a 50 ft draft from 9 November ([Latin Post, 13 Nov 2026](https://www.latinpost.com/articles/167725/20261113/panama-canal-hits-maximum-draft-34-daily-transits-what-agricultural-energy-exporters-need-know.htm)). UNCTAD notes draught restrictions and higher US energy exports raised waiting times and slot costs ([UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)). **Relevance to a UAE importer: low.** It is useful as climate context only.

### 3.4 Black Sea (CURRENT)

Since June 2026, escalating security risk has interrupted Black Sea grain trade ([UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)). Insurance rose from 0.1% to 0.5% of vessel value in two weeks, confirmed 6 October, and ~90% of transiting ships now hug Romanian and Bulgarian territorial waters ([UkrAgroConsult, 8 Oct 2026](https://ukragroconsult.com/en/news/black-sea-vessel-insurance-costs-rise-fivefold-after-attacks-in-romania-and-bulgarias-exclusive-economic-zones/)). A report of a sunken Turkish grain ship comes from lower-tier sources ([CMB News](https://commodity-board.com/black-sea-strikes-jolt-wheat-trade-and-freight-risk)) **[UNVERIFIED]**. **Relevance: indirect** (UAE food-import prices). It is out of scope for v1.

### 3.5 Schedule reliability, freight rates, congestion, blank sailings

| Indicator | Latest value | Source and date |
|---|---|---|
| Global schedule reliability (Sea-Intelligence GLP) | 50.6% in Sep 2026, after a 14.8 pp three-month fall from the 64.5% May peak; average delay of late vessels 6.65 days | [Global Maritime Hub, 29 Oct 2026](https://globalmaritimehub.com/global-schedule-reliability-edges-higher-in-september-2026/); [FreshPlaza, 29 Oct 2026](https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/) |
| Historical comparison | Oct 2024: 51.5%, 5.72-day delay; Oct 2025: 61.4% | [India Seatrade News, Nov 2024](https://indiaseatradenews.com/global-schedule-reliability-increases-modestly-in-october/); [Sea-Intelligence #360](https://www.sea-intelligence.com/press-room/360-global-schedule-reliability-drops-to-61-4-in-october-2025) (snippet) |
| SCFI | ~1,500 (Jan 2026) → ~3,400 (Aug 2026), then eased; 2025 average 1,581 | [UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf) |
| Drewry WCI lanes, early Nov 2026 | Shanghai–Rotterdam $3,615/FEU; Shanghai–Genoa $4,166; Shanghai–LA $7,539 | [The Loadstar](https://theloadstar.com/calmer-waters-for-container-spot-rates-but-fragile-middle-east-a-t) (page undated) |
| Blank sailings | 52 of 716 sailings (7%) cancelled in weeks 47–51 | [Green Worldwide Wk 47](https://www.greenworldwide.com/freight-market-update-week-47-2026/) |
| Port waiting | Global average ship waiting time nearly doubled between 2019 and H1 2026 | [UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf) |

**What this means for the model.** Inbound lead times were already heavy-tailed before any local disruption: half of vessels were late, and late ones averaged ~6.65 days. A baseline lead-time distribution with zero variance would be unrealistic. These indices are **spot benchmarks, not contract quotes** (Section 7.6). The October 2026 GLP figure and November FBX/SCFI prints were not found.

### 3.6 Climate, fragmentation, diversification and digitalisation

UNCTAD projects **0% seaborne trade growth in 2026** (+3.3% containerised), after +1.9% in 2025 (12.3bn tons). South–South container trade grew 12.1% in 2025, and ton-miles have grown faster than tons over 2015–25 ([UNCTAD](https://unctad.org/system/files/official-document/rmt2026overview_en.pdf)). Its recommendations map closely onto this project: corridor-based continuity plans, shared regional stocks of essentials, route-level freight and surcharge monitoring, and investment in port–hinterland connectivity, digitalisation and cybersecurity (same source). The non-mandatory IMO MASS Code took effect on 1 July 2026 (same source). Research gaps: no 2026 US tariff source and no port-automation case data were retrieved. Climate risk is best represented by Panama and by the academic estimate of ~USD 81bn of trade at risk per year from climate-related port disruption ([Verschuur, Koks & Hall, *Nature Climate Change* 2023](https://doi.org/10.1038/s41558-023-01754-w)).

### 3.7 Decarbonisation

The IMO Net-Zero Framework was approved at MEPC 83 (April 2025). Adoption was adjourned by a 57–49 vote on 17 October 2025, the expected October 2026 vote did not happen, and a resumed session is reportedly set for **4 December 2026**, needing a two-thirds majority ([AIFiltech, 30 Oct 2026](https://www.aifiltech.com/en/imo-net-zero-framework-vote-december-2026/) [SECONDARY]; [Hill Dickinson](https://www.hilldickinson.com/our-view/articles/imo-s-net-zero-framework-adoption-adjourned-and-consensus-building-continues/)). EU ETS covers 100% of in-scope shipping emissions from 2026, and FuelEU requires a 2% GHG-intensity cut from 2025 (AIFiltech [SECONDARY]). **[REC]** Leave emissions out of v1. An importer cannot attribute voyage emissions credibly without vessel-level fuel data, and the brief permits emissions only "if suitable data and methodology exist".

### 3.8 Summary: what matters for a UAE importer in late 2026

| Issue | Status (Nov 2026) | Routes affected | Relevance to project |
|---|---|---|---|
| Hormuz closure | Live, not normalised | All Asia/Europe→Jebel Ali/Khalifa sea legs | **Primary case** |
| Red Sea / Suez | Partial, fragile return | Europe/Med→UAE; Asia–Europe | **Detection holdout**; Europe-origin lines |
| Schedule unreliability | ~50% on time | All | Baseline lead-time variance |
| Freight-rate spikes | Elevated, easing | Asia/Europe lanes | Cost shock (headline quotes only) |
| Panama | Restored 9 Nov | Americas | Context only |
| Black Sea | Escalating | Grain | Out of scope |
| Decarbonisation | Vote pending 4 Dec | All | Out of scope v1 |

---

## 4. Abu Dhabi and UAE industry research

### 4.1 The physical network in 2026

The UAE's container geography split in two in 2026. **Jebel Ali** (DP World, capacity above 20M TEU) and **Khalifa Port** (AD Ports, "almost 10 million TEUs" after the CMA Terminals expansion; [AD Ports Group, 12 Dec 2024](https://www.adportsgroup.com/en/news-and-media/2024/12/12/khaled-bin-mohamed-bin-zayed-inaugurates-cma-terminals-khalifa-port)) both sit **inside the Gulf**. **Khor Fakkan** (Gulftainer, Sharjah) and **Fujairah Terminals** (AD Ports-operated) sit on the **Gulf of Oman**, outside Hormuz.

| Asset | Operator | 2026 role and evidence |
|---|---|---|
| Jebel Ali | DP World | Q2 2026 volume −90.1%. The port stayed operational, closed only six hours, and suffered no infrastructure damage. JAFZA has more than 12,000 companies ([Seatrade Maritime](https://www.seatrade-maritime.com/ports-logistics/dp-world-shifts-1m-teu-through-alternative-corridors-amid-hormuz-closure)). H1 3.1m TEU (−59.5%) per a vendor blog ([Cargo Solutions Network](https://cargosolutionsnetwork.com/insights/jebel-ali-collapse-cuts-dp-world-h1-2026-profit-39) [VENDOR BLOG; verify against DP World]) |
| Khalifa Port / KEZAD | AD Ports Group | UAE throughput −57% YoY in Q3 2026, +30% on Q2 ([The National, 11 Nov 2026](https://thenationalnews.com/business/economy/2026/11/11/ad-ports-profit-jumps-73-due-to-efforts-to-mitigate-effect-of-hormuz-closure)). Absolute Khalifa TEU for 2025–26 not found |
| Khor Fakkan | Gulftainer | Weekly containers ~2,000 → ~50,000; trucks ~100 → ~7,000/day; 900 staff hired in two weeks; 6 ships at berth and 10 waiting on 5 May ([Al-Monitor/Reuters, 6 May 2026](https://www.al-monitor.com/originals/2026/05/gulfs-fragile-trade-lifeline-hangs-two-eastern-uae-ports)). Weekly throughput ~8k → 65k TEU after a new gate complex; $2bn plan to double capacity to 10M TEU; Drewry gateway ceiling ~3–3.5M TEU ([Enterprise AM, 9 Nov 2026](https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/)) |
| Fujairah Terminals | AD Ports | Began *regularly* accepting container vessels for the first time; smaller berth capacity than Khor Fakkan. Drone strikes on the Fujairah oil zone on 14 March and 4 May ([Al-Monitor/Reuters](https://www.al-monitor.com/originals/2026/05/gulfs-fragile-trade-lifeline-hangs-two-eastern-uae-ports)) |
| Etihad Rail freight | Etihad Rail | Fujairah Terminals → ICAD direct service launched 20 Sep 2026; ICAD has its own UN/LOCODE for inland clearance. Frequency, TEU per train and transit time **not stated** ([The National, 20 Sep 2026](https://www.thenationalnews.com/news/uae/2026/09/20/etihad-rail-launches-direct-cargo-service-between-fujairah-and-abu-dhabi-under-port-partnership/)) |
| Hafeet Rail (UAE–Oman) | Oman Rail/Etihad Rail/Mubadala JV | 238 km Sohar–Abu Dhabi; 40% complete (Apr 2026); **trials Q4 2027; not available** ([Gulf News, 16 Sep 2026](https://gulfnews.com/world/gulf/oman/oman-uae-rail-link-to-begin-trial-operations-in-late-2027-1.500676388)) |
| Al Dhaid / Sajaa dry ports | Gulftainer / Sharjah | Sajaa: 90 km from Khor Fakkan, record 150k TEU in a month, **no rail link yet**. Al Dhaid multimodal hub planned to "eventually" connect to Etihad Rail ([Enterprise AM](https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/)) |

**Conflicting figures to flag.** Khor Fakkan's surge is reported as "2,000 → 50,000 containers a week" (Reuters, May) and as "8k → 65k TEU a week" (Enterprise AM, November). The units and dates differ, so do not merge them. Al Dhaid is "~50 km, 100+ ha" (Reuters) against "150 ha" (Enterprise AM). AD Ports' Q3 net profit is reported as AED 767M attributable to owners (+73%) by [The National](https://thenationalnews.com/business/economy/2026/11/11/ad-ports-profit-jumps-73-due-to-efforts-to-mitigate-effect-of-hormuz-closure) and as AED 975M (+64%) by [Gulf News](https://gulfnews.com/business/markets/ad-ports-posts-record-q3-net-profit-of-dh975-million-up-64-1.500743617). The second is probably total rather than owners' profit. Drewry's March estimate that Etihad Rail offers "at best 50,000 TEU per year" ([Drewry/HSN, 17 Mar 2026](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)) predates the four daily trips (April) and the ICAD service (September). It may now be outdated.

### 4.2 Corridor status classification

The brief requires each route to be classified as operational, announced, proposed or unavailable. Do not let the application present an announced project as a working service.

| Route | Status | Evidence |
|---|---|---|
| Khor Fakkan / Fujairah → Jebel Ali + Dubai free zones, bonded road | **Operational** (temporary regime; "may be amended, suspended or withdrawn at any time") | Dubai Customs Notice 03/2026, 8 Mar 2026 ([Al Tamimi, 18 Mar 2026](https://www.tamimi.com/news/uae-bonded-trucking-to-jebel-ali-via-khorfakkan-fujairah/)) |
| Fujairah / Khor Fakkan → Khalifa Port, Jebel Ali, Sharjah (AD Ports land bridge) | **Operational** | 800 trucks + 4 daily Etihad Rail trips, 16 Apr 2026 ([AD Ports Group](https://www.adportsgroup.com/en/news-and-media/2026/04/16/ad-ports-group-leverages-integrated-logistics-network-to-ensure-trade-resilience)) |
| Khalifa Port ↔ Fujairah Terminals bonded rail corridor | **Launched Oct 2025**; operational use evidenced in Apr 2026; no service specification | [Khaleej Times, 1 Oct 2025](https://www.khaleejtimes.com/business/infrastructure/etihad-rail-customs-corridor-project-khalifa-port-fujairah-terminals) |
| Fujairah Terminals → ICAD direct rail | **Operational** since 20 Sep 2026 | [The National](https://www.thenationalnews.com/news/uae/2026/09/20/etihad-rail-launches-direct-cargo-service-between-fujairah-and-abu-dhabi-under-port-partnership/) |
| Khor Fakkan → Jebel Ali inter-port transfer; Khor Fakkan → KSA/Oman/Kuwait/Bahrain/Qatar under TIR | **Operational** (forwarder offering) | [GAC, 25 Mar 2026](https://www.gac.com/hot-port-news/united-arab-emirates-customs-clearance-inter-port-transfers-bonded-transit-solutions) |
| Rail into Khor Fakkan / Al Dhaid hub | **Proposed** ("eventually") | [Enterprise AM](https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/) |
| DP World 2.5M TEU Fujairah terminal; Dibba general cargo terminal | **Announced** (18–24-month phased start) | [Seatrade Maritime](https://www.seatrade-maritime.com/ports-logistics/dp-world-shifts-1m-teu-through-alternative-corridors-amid-hormuz-closure) |
| Processing UAE cargo via Sohar and Duqm (Oman) | **Government policy**, described as "permanent shifts" | [Khaleej Times, 8 Sep 2026](https://www.khaleejtimes.com/uae-activates-alternative-trade-corridors-hormuz-supply-chains) |
| Hafeet Rail | **Unavailable** until trials in Q4 2027 | [Gulf News](https://gulfnews.com/world/gulf/oman/oman-uae-rail-link-to-begin-trial-operations-in-late-2027-1.500676388) |

**Distances.** The only sourced road figures are from Drewry:

- Khorfakkan–Dubai: 130 km of dual carriageway;
- Sohar–Abu Dhabi: ~280 km;
- Sohar–Jebel Ali: ~230 km;
- Salalah–Dubai: 1,700 km at USD 3,000–5,000 per 40′, against USD 200–400 drayage from Jebel Ali ([Drewry/HSN](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)).

Sajaa is 90 km from Khor Fakkan ([Enterprise AM](https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/)), and the Abu Dhabi–Fujairah passenger rail journey takes 1 h 45 min ([Gulf News, 23 Jun 2026](https://gulfnews.com/uae/transport/etihad-rail-to-begin-introductory-phase-of-passenger-train-services-on-june-30-1.500583696)). Other distances are rough geographic estimates, all **[UNVERIFIED]**: Khor Fakkan–Jebel Ali ~150–170 km; Fujairah–Khalifa Port ~250–290 km; Khalifa–Jebel Ali ~50–70 km. Compute them from OpenStreetMap before use.

### 4.3 Customs and bonded arrangements

Under the Dubai regime, shipping lines request the movement from DP World Logistics. Manifests are integrated with Dubai Customs, and delivery orders go through Dubai Trade. Consignees declare and book gates via CargoWaves or Dubai Trade. The B/L must still name Jebel Ali, and free time starts on arrival at Jebel Ali ([Al Tamimi](https://www.tamimi.com/news/uae-bonded-trucking-to-jebel-ali-via-khorfakkan-fujairah/)). The Abu Dhabi–Fujairah bonded rail corridor offers coordinated pre-arrival procedures, with final formalities at destination ([Khaleej Times](https://www.khaleejtimes.com/business/infrastructure/etihad-rail-customs-corridor-project-khalifa-port-fujairah-terminals)). Onward GCC transit uses TIR carnets ([GAC](https://www.gac.com/hot-port-news/united-arab-emirates-customs-clearance-inter-port-transfers-bonded-transit-solutions)). Abu Dhabi's single window is **Maqta Gateway's ATLP**. Over 70% of Abu Dhabi customs clearances go through its module, and no public data or API is mentioned ([Abu Dhabi Media Office, 14 Jun 2023](https://mediaoffice.abudhabi/en/technology/maqta-gateway-to-further-simplify-digital-trade-via-advanced-trade-and-logistics-platform)). ATLP's specific role in the 2026 corridors was not verified.

**Modelling implication [REC].** Treat **regulatory continuity as a risk variable**: the Dubai notice is explicitly temporary. Treat **documentation as a feasibility constraint**. About 5,000 t of Dubai-bound fruit faced diversion problems because its phytosanitary papers named the original destination ([Kuehne+Nagel, 19 Mar 2026](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)).

### 4.4 Documented UAE disruption responses

| Organisation | Response | Source |
|---|---|---|
| AD Ports Group (to 16 Apr 2026) | 54,000+ TEU via Fujairah/Khor Fakkan; 22,000+ containers by land; 18,000 TEU on 24 vessels across 8 rerouted feeder services (SAFEEN, GFS); air bridge of 8,000+ t on 100+ charter flights; warehousing 76,000 → 188,000 sqm; empty import boxes repurposed for exports | [AD Ports Group](https://www.adportsgroup.com/en/news-and-media/2026/04/16/ad-ports-group-leverages-integrated-logistics-network-to-ensure-trade-resilience) |
| DP World | >1M TEU through alternative corridors since March; managed trucks 0 → 3,000; Sohar/Duqm routes; Jeddah South records in July and October; "Even if the Strait opens up tomorrow, our contingency planning has to be all ready" | [Seatrade Maritime](https://www.seatrade-maritime.com/ports-logistics/dp-world-shifts-1m-teu-through-alternative-corridors-amid-hormuz-closure) |
| Gulftainer | 1,000 trucks (450 by end-Nov 2026, 550 in Q1 2027); new gate complex | [Enterprise AM](https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/) |
| Carriers (Maersk) | Port-of-discharge changes, Emergency Freight rate, storage-in-transit, designated empty-return depots | [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/) |
| UAE government | "These are not short-term fixes. These are now permanent shifts." H1 2026 non-oil trade a record AED 1.94tn | [Khaleej Times, 8 Sep 2026](https://www.khaleejtimes.com/uae-activates-alternative-trade-corridors-hormuz-supply-chains) |

**[REC] Interpretation.** AD Ports' revenue rose 48% while UAE TEU fell 57%. **Disruption moved value from terminal handling to whoever controls ships, trucks, rail slots and warehousing.** That supports building the project around inland capacity and importer decisions rather than berth productivity. UAE-specific responses to the 2024 Red Sea crisis, such as sea-air via Dubai, were not researched. Etihad Cargo's role in the air bridge is unconfirmed.

### 4.5 AD Ports Group × NYU Abu Dhabi

**[FACT]** AD Ports Group and NYU Abu Dhabi have a multi-year collaboration to build and pilot a "high-fidelity intelligence engine". It uses stochastic AI models and spatial analytics to predict vessel arrival times, improve berth allocation, and give insight into fuel use and emissions. AD Ports supplies operational data under its governance framework. The academic lead is Prof. Ali Diabat. Pilots will run at unnamed terminals and trade lanes ([Gulf News, updated 29 May 2026](https://gulfnews.com/business/ad-ports-nyu-abu-dhabi-to-develop-ai-system-for-smarter-port-operations-1.500557231); [Zawya](https://www.zawya.com/en/business/transport-and-logistics/ad-ports-group-nyu-abu-dhabi-to-build-pilot-high-fidelity-intelligence-engine-for-smarter-port-operations-tx2r1mgo)). The NYUAD release itself was not fetched.

**What this reveals about skills [REC].** Stochastic and probabilistic modelling, ETA prediction, allocation optimisation, spatial and AIS analytics, and data governance are rising in importance. So are the practical 2026 skills of bonded customs, multimodal planning and truck/rail slot management. This project can **legitimately demonstrate stochastic modelling, allocation optimisation and spatial analytics from the importer's side**. It must not imply that it reproduces AD Ports' engine, which runs on proprietary operational data.

---

## 5. Employer and job-market analysis

### 5.1 Method and sample

We collected **32 UAE postings** dated mid-2025 to November 2026. Of these, 23 were read in full and 9 were seen as snippets only (the page would not load, so only the search result was available). Six further postings were found and excluded because they were outside the UAE or outside the date window. Many postings had already closed when we looked at them. They still show what employers ask for. The sample is **non-random, because a search engine surfaced it**, so treat the frequencies as indicative only. We could not fetch LinkedIn or Indeed. We found no KEZAD-specific or Etihad Rail freight analyst posting from within the window.

### 5.2 Representative postings

| Role (employer, location) | Date | Experience | Notable requirements |
|---|---|---|---|
| Supply Chain Analytics Officer (Etihad Airways, Abu Dhabi) | 26 Jan 2026 | 1.5 yrs | Power BI, SQL, Excel, predictive modelling, KPI scorecards, root-cause analysis ([Etihad careers](https://careers.etihad.com/job/Abu-Dhabi-Supply-Chain-Analytics-Officer/732872622)) |
| **Analyst – Report (Fujairah Terminals / AD Ports, Fujairah)** | **14 Nov 2026** | 2–4 yrs, "preferably in ports, terminals, shipping, or logistics" | Advanced Excel, Power BI/Tableau; SQL an advantage; Navis N4/TOPS preferred; SAP/Oracle; Arabic an added advantage ([Talentmate](https://www.talentmate.com/jobs/uae/fujairah/analyst-report/2611-4856-717)) |
| Supply Planner (Agthia, Al Ain) | 15 Jul 2026 | 2–3 yrs | Statistical modelling, MRP, forecast validation, slow-moving/obsolete stock reporting ([Agthia](https://careers.agthia.com/job/Supply-Planner/1415098633/)) |
| Planner – HomeBox (Landmark, Dubai) | Jan 2026 (ambiguous) | 0–1 yrs | Excel, stock management, Open-to-Buy, ageing stock ([Foundit](https://www.founditgulf.com/job/planner-homebox-landmark-group-dubai-landmark-group-united-arab-emirates-39545668)) |
| Analyst – Planning (Transguard, Dubai) | 15 Jul 2026 | Associate | TMS, GPS tracking, Power BI, Excel, route planning, KPI reporting ([Talentmate](https://www.talentmate.com/jobs/uae/dubai/analyst-planning/2607-2679-45)) |
| Demand Planner ME (Pierre Fabre, UAE) | 2 Aug 2025 | "Proven" | Statistical forecasting, variance root cause, Excel, Power BI/Tableau ([Bayt](https://bayt.com/en/uae/jobs/demand-planner-middle-east-based-in-uae-72618828)) |
| Coordinator – Land Freight (Noatum, Abu Dhabi) | 16 Oct 2026 (reposted Aug 2025, Jun, Aug 2026) | 3–4 yrs | TMS, route planning, mode selection, shipment tracking ([Talentmate](https://www.talentmate.com/jobs/uae/abu-dhabi/coordinator-land-freight/2610-4856-609)) |
| Logistics Planner (Noatum, Abu Dhabi) | 11 Jun 2026 | 4–5 yrs | Import/export scheduling, container flow, documentation ([Talentmate](https://www.talentmate.com/jobs/uae/abu-dhabi/Logistics_Planner/2606-4856-337)) |
| Demand & Supply Planner (Al-Futtaim Retail, Dubai) | n/d | 3+ yrs | SAP, JDA, forecasting "including AI and machine learning techniques", S&OP ([GulfTalent](https://www.gulftalent.com/uae/jobs/demand-supply-planner-retail-657358)) |
| Analyst Logistics Performance (talabat, Dubai) | n/d | 3–5 yrs | SQL, Tableau, geographic analysis ([Delivery Hero](https://careers.deliveryhero.com/job/analyst-logistics-performance-in-dubai-uae-jid-7170)) |
| Terminal Planning Superintendent (Gulftainer, Khor Fakkan) | n/d | 5+ yrs | Navis N4/Tideworks, berth, stowage and yard planning; **AED 8,000–20,000/month** ([JobsAisle](https://www.jobsaisle.com/job/terminal-planning-superintendent-urgent-hiring-gulftainer-a0383483)) |
| Manager Cargo Analytics (Etihad, Abu Dhabi) | 16 Feb 2026 | 5+ yrs | Predictive modelling, forecasting and optimisation ([Etihad](https://careers.etihad.com/job/Abu-Dhabi-Manager-Cargo-Analytics/732930422)) |
| Supply Chain Analyst (Jobgether aggregator, remote UAE) | 9 Sep 2026 | 1–3 yrs | The only posting naming Python, TensorFlow/PyTorch and cloud ([Foundit](https://www.founditgulf.com/job/supply-chain-analyst-jobgether-united-arab-emirates-65760485)) |

Experience bands across all 32 postings: about 7 are 0–3 years (including borderline 2–4), the modal band is 3–5 years, and about 10 ask for 5+ years. **Entry-level analytical roles exist, but they are a minority.**

### 5.3 Requirement frequency (23 fully read postings)

| Requirement | Count | Comment |
|---|---|---|
| Excel (explicit) | 9 | Most frequently named tool |
| Power BI / Tableau | 8 | Plus ~8 asking for KPI dashboards/reporting |
| Forecasting / statistical or predictive modelling | 8 | Planner and analyst roles |
| Inventory / replenishment / slow-moving and obsolete stock / Open-to-Buy | 6 | Retail and FMCG |
| Freight ops / documentation / customs | 5 | Forwarders, Etihad |
| SQL | 4 | Differentiator |
| ERP (SAP/Oracle) | 4 | Do not claim experience you lack |
| Transport planning / routing | 4 | Transguard, Noatum, K+N, Veolia |
| TMS/WMS (incl. CargoWise) | 3 | |
| Commercial / pricing analysis | 3 | |
| AI / ML / digital integration | 3 | One aggregator, one 3+ yr retail role, one EDI/API |
| Optimisation (explicit) | 2–3 | Senior cargo roles |
| TOS (Navis N4 etc.) | 2 | Preferred (Fujairah), required (Gulftainer superintendent) |
| **Python** | **1** | Aggregator remote role only |
| Certifications (CSCP/CIPS/APICS) | 0 | |
| Arabic | 0 required; 3 "advantage" | |

Source for all counts: the postings in Section 5.2 and the full inventory behind them.

### 5.4 Nationality and salary constraints

The AD Ports Group careers page lists Planner and Analyst – Report vacancies. Its graduate programme, *Voyage of Discovery*, is **for Emirati graduates aged 21–26 only, with a minimum GPA of 3.0** ([AD Ports careers](https://www.adportsgroup.com/en/careers)), so you are not eligible. Amazon's "Data Analyst, UAE National, Supply Chain Planning" ([Foundit](https://www.founditgulf.com/job/data-analyst-uae-national-supply-chain-planning-amazon-dubai-67743136)) and EDGE's "(Emirati Talent)" role ([EDGE](https://careers.edgegroup.ae/job/Abu-Dhabi-Senior-Supply-Chain-Planning-Engineer/733085222/)) are also restricted.

The 2026 Emiratisation rules require firms with 50+ employees to raise Emirati skilled headcount by 2% a year, with a fine of AED 108,000 per unfilled position ([Mondaq](https://www.mondaq.com/contracts-and-commercial-law/1779100/uae-emiratization-key-changes-update-note-2026)). Many postings nonetheless state "any nationality" or give no restriction (Al-Futtaim, Veolia, Pierre Fabre).

**No reliable entry-level salary band was found.** PayScale's UAE page is dated 2018 ([PayScale](https://www.payscale.com/research/AE/Job=Supply_Chain_Analyst/Salary/dc149a24/Entry-Level)), and the USD 45–60k figure on one site is the site's own estimate ([ZeroTaxJobs](https://zerotaxjobs.com/jobs/supply-chain-analyst-b9t4ib00)).

### 5.5 Job-requirement to project-feature matrix

| Employer requirement (frequency) | Project capability that demonstrates it | Priority |
|---|---|---|
| Advanced Excel (9/23) | **Excel workbook** replicating the worked case: inventory balance, option costs, what-if table, Solver version of the allocation | **High** |
| Power BI / KPI reporting (8/23; ~8) | **Power BI dashboard** over the exported tables: chokepoint z-score, days of cover, policy comparison, fill rate by SKU | **High** |
| Forecasting / statistical modelling (8/23) | Seasonal baseline + robust z-score detection; stochastic lead-time distributions; forecast-error style scoring of detection (lead time, false alarms) | **High** |
| Inventory / replenishment (6/23) | Days of cover, time-to-survive, safety stock under disrupted lead times, backlog by SKU | **High** |
| SQL (4/23) | DuckDB SQL layer: PortWatch cleaning, weekly aggregation, policy results views; published `.sql` files | **High** |
| Freight ops / landed cost (5/23) | Option cost build-up: change-of-destination fee, bonded truck, storage-in-transit after free time, emergency surcharge treated as common cost | **Medium-High** |
| Transport planning (4/23) | Truck-slot allocation; inland mode choice (truck vs rail) as an option set | **Medium** |
| ERP/SAP (4/23) | SAP-like table design (material, PO, goods receipt) in the data dictionary; **do not claim SAP experience** | **Medium** |
| TMS milestones (3/23) | ETD/ETA/ATA milestone fields in the simulated container table | **Low-Medium** |
| Commercial analysis (3/23) | Cost-per-protected-service metric; cash vs operating-cost report | **Medium** |
| Stakeholder communication (majority) | Two-page decision memo; 3-minute walkthrough video; grounded brief evaluation | **High** |
| TOS / Navis (2/23) | Correct port-KPI vocabulary (berth, dwell, waiting) in the Observatory; no TOS simulation | **Low** |
| Python (1/23) | Pipeline language, but **not the headline**; outputs (Excel, Power BI, memo) lead | Enabler |

### 5.6 Impressive but irrelevant for your realistic targets

- **Berth allocation, quay-crane or yard-stacking optimisation.** This work happens inside a terminal operating system and is done by superintendents with 5+ years. The port analyst role at Fujairah asks for TOS *data familiarity*, not solvers.
- **Deep reinforcement learning or deep-learning ETA models.** No posting in the sample asks for either.
- **RAG chatbots or LLM fine-tuning.** Not requested anywhere. The LLM layer is justified only as an **evaluation study** (Section 15).
- **Real-time AIS streaming, cloud MLOps, Kubernetes.** One aggregator posting mentions cloud. None asks for AIS streaming.
- **Global network-design MILP.** Only senior cargo and commercial roles mention optimisation.

**[REC] Implication.** The project should finish on **importer decisions**: inventory cover, landed cost, which container goes where, and what to tell the operations manager. It should not finish on terminal optimisation. The Python/MIP work is still worth doing, because it is what lets you explain *why* the Excel answer is right. But the portfolio page should open with the decision and the Excel/Power BI artefacts.

---

## 6. Operational workflow and decision responsibilities

### 6.1 From purchase order to customer

```
PO --> cargo ready --> booking --> stuffing/gate-in --> load --> OCEAN LEG --> transship
 |        (supplier)    (FOB/FCA: buyer;   (shipper/   (carrier/   (carrier     (carrier/
 |                       CFR/CIF/DAP:       forwarder)  terminal)   alone)       terminal)
 |                       seller)
 v
discharge port --> customs / bonded transit --> storage, free time, D&D --> road/rail
(carrier; COD if      (broker/forwarder;          (terminal & carrier     (importer or
 carrier agrees)       customs authority)          tariffs)                carrier haulage)
 --> warehouse receiving --> available stock --> customer fulfilment
     (warehouse manager)     (inventory planner)  (planner + sales)
```

| Step | Typical decision owner | Information the importer's planner realistically has |
|---|---|---|
| PO placed | Procurement and inventory planner (importer) | Demand forecast, stock on hand, supplier lead time |
| Cargo ready | Supplier; forwarder chases | Cargo-ready date (often slips) |
| Booking | Party contracting main carriage and its forwarder; carrier accepts or rolls | Booking confirmation, vessel/voyage, if in the loop |
| Stuffing, gate-in | Shipper/forwarder; terminal sets cut-offs | Gate-in event |
| Loading, roll-over | Carrier/terminal planner | Loaded-on-board event or roll notice |
| Ocean routing, blank sailings | **Carrier, alone** | Carrier ETA (revised), advisories, paid visibility |
| Transshipment | Carrier/terminal | Connection made or missed |
| Discharge port | **Carrier**; change of destination only if the carrier agrees and charges are paid | Advisories, arrival notice |
| Customs, bonded transit | Customs broker/forwarder; customs authority | Document status, holds |
| Storage and release | Terminal and carrier tariffs; importer's timing | Free-time end dates, tariff |
| Inland haul | Importer (merchant haulage) or carrier (carrier haulage) | Truck availability, quotes, slots |
| Receiving | Warehouse manager | Dock capacity, labour |
| Fulfilment | Inventory planner and sales | Backorders, customer priorities |

This table is the research team's synthesis **[REC]**. It is anchored in the carrier procedures cited below.

### 6.2 Who decides what among the participants

| Participant | Decisions they own | Not theirs |
|---|---|---|
| Shipping line | Network, port rotation, port of discharge, surcharges, change-of-destination acceptance, empty-return depots | Importer's inventory |
| Port/terminal operator | Berth windows, yard, gate capacity, crane allocation | Cargo routing |
| Terminal planner | Stowage, yard blocks, berth plan (in the TOS) | Commercial terms |
| Freight forwarder | Booking on behalf of the shipper, consolidation, customs brokerage, inland arrangement | Carrier network |
| Importer (inbound planner) | Change-of-destination requests, container priority, inland mode, expediting, PO changes, stock protection | Ship routing, berth allocation |
| Transport provider | Truck/rail slot acceptance, pricing | Customs release |
| Inventory planner | Safety stock, allocation across customers and warehouses | Carrier decisions |
| Procurement | Supplier choice, Incoterms, contract terms, alternative sourcing | Daily routing |
| Warehouse manager | Receiving schedule, put-away, labour | Purchase quantities |

### 6.3 What the application may recommend

**[FACT]** Maersk states that a change of destination may be operationally impossible. If it is possible, all associated costs are confirmed and must be paid before the change happens, and the original B/L must be cancelled, destroyed or voided ([Maersk FAQ](https://maersk.com/support/faqs/destination-change-after-bill-of-lading)). Carriers in 2026 also used an "end of voyage" approach, handing responsibility to cargo owners at the point of offload ([Kuehne+Nagel, 19 Mar 2026](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)).

**[REC]** The application may recommend only the following six levers, which map directly to model decision variables:

1. **Accept carrier routing and wait.** This is the default option.
2. **Request a change of destination** to an east-coast port. It carries a fee and a risk of refusal, and needs control of the original B/L.
3. **Choose inland mode and container priority** for scarce truck or rail slots.
4. **Expedite a partial quantity** through new air or sea-air buys.
5. **Delay or consolidate POs not yet shipped.** This changes the PO, not the vessel.
6. **Protect with stock.** Reallocate between customers or warehouses, raise the reorder point for future POs, or flag alternative sourcing for procurement.

The application must **never** recommend berth slots, vessel routing, carrier network changes or customs decisions. Carrier-imposed port-of-discharge changes enter the model as **exogenous events**.

### 6.4 Incoterms and routing control

The split below is **[UNVERIFIED]**. It reflects standard ICC rule structure, but the ICC text was not fetched in this research. trade.gov confirms only that FOB, CFR and CIF are sea and inland-waterway rules, and that FCA, DAP and DDP apply to any mode ([trade.gov](https://trade.gov/know-your-Incoterms)).

| Incoterm | Who books main carriage | Who can request a change of destination | Importer's delay exposure |
|---|---|---|---|
| FOB / FCA | Buyer (importer) | Importer directly | High; risk passes at origin |
| CFR / CIF | Seller | Through the seller/B/L holder | High; risk passes at loading, but the importer is not the contracting party (a classic interview trap) |
| DAP | Seller to named place | Seller | Lower transit-cost exposure; shortages still hurt |

**[REC]** The worked case assumes **FOB**, so the importer can request changes of destination directly. Record this as a scenario parameter.

### 6.5 Glossary in simple English

These definitions are written by the research team in standard usage **[REC]**. Check them against a carrier glossary before publishing.

| Term | Plain-English meaning |
|---|---|
| TEU / FEU | Twenty-foot / forty-foot equivalent unit. A 40′ box = 1 FEU = 2 TEU. TEU is how ports and ships count capacity |
| ETA / ETD | Estimated time of arrival / departure. Carrier ETAs are revised often, so keep each revision |
| Port call | One visit by one ship to one port. Not the same as containers handled |
| Berth occupancy | Share of time berths have a ship alongside. High occupancy means ships wait at anchor |
| Vessel turnaround | Time a ship spends in port, from arrival to departure |
| Container dwell time | How long a container sits in the terminal before leaving. Not observed in any public dataset used here |
| Yard utilisation | Share of the terminal's stacking space in use |
| Crane productivity | Containers lifted per crane per hour |
| Transshipment | Unloading at a hub and reloading onto another ship to finish the trip |
| Blank sailing | A scheduled voyage the carrier cancels |
| Roll-over | Your container is left behind for a later ship |
| Demurrage | Fee for leaving a full import box in the terminal past free time |
| Detention | Fee for keeping the carrier's box outside the terminal past free time |
| Free time | Days before demurrage and detention start. Maersk's 2026 Hormuz rate included 14 days, then charged USD 25/TEU/day ([Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)) |
| Bill of lading (B/L) | Carrier's receipt, contract evidence and, if negotiable, document of title. Whoever holds the original can take delivery or ask for changes |
| Change of destination (COD) | Asking the carrier to deliver to a different port than on the B/L. Can be refused; costs paid first ([Maersk](https://maersk.com/support/faqs/destination-change-after-bill-of-lading)) |
| Freight lead time | Time from cargo ready (or PO) to goods available in the warehouse. The ocean leg is only part of it |
| Freight rate / surcharge | Price to move a box, plus extras such as war-risk or emergency surcharges |
| Incoterms | ICC rules on who books and pays transport and where risk passes |
| Customs clearance | Getting authorities to release goods (documents, duties, inspections) |
| Bonded transit | Moving goods under customs seal, duty unpaid, from port of entry to another customs point |
| Intermodal | One journey using several modes (ship, rail, truck) in the same box |
| Safety stock | Extra stock held to absorb demand and lead-time surprises |
| Days of cover | Stock on hand ÷ average daily demand |
| Inventory in transit | Goods bought and shipped but not yet received: cash spent, not yet usable |
| Fill rate | Share of demand served immediately from stock |
| Cycle service level | Probability of no stockout in a replenishment cycle. Not the same as fill rate |
| Time to survive (TTS) | How long you can keep serving customers with no response |
| Time to recover (TTR) | How long until supply returns to normal |
| Shipment prioritisation | Deciding which containers get scarce capacity first |

---

## 7. Verified dataset feasibility matrix

### 7.1 What "tested" means in this report

All access tests were run from a restricted research sandbox.

- Direct `curl` to every non-allowlisted host returned **HTTP 403 from the sandbox's agent proxy** ("no rule or network setting allows this host"). This happened for the PortWatch ArcGIS host, UNCTADstat, Comtrade, Open-Meteo Marine, Geofabrik, NGA (WPI), aisstream.io, the Danish AIS portal and Global Fishing Watch.
- **These sources are therefore "not tested from this environment". That does not mean they are inaccessible.**
- The PortWatch ArcGIS REST endpoints did work through a web-fetch tool, so the schema and rows reported below are real.
- PyPI was reachable, so `searoute` was installed and actually run.
- **Labels:** **TESTED-OK** means real data was retrieved. **DOC-ONLY** means documentation was read but no data was pulled. **PRIOR-KNOWLEDGE** means the claim was not verified this session and must be re-checked.

### 7.2 Ranked feasibility summary

| Rank | Dataset | Tested? | Role in project | Main risk | Overall (1–5) |
|---|---|---|---|---|---|
| 1 | IMF PortWatch: chokepoints + ports | **TESTED-OK** | Disruption signal; UAE port-call response | Licence unconfirmed; ~7-week lag; AIS undercount | **5** |
| 2 | `searoute` (Python) | **TESTED-OK** | Route geometry, diversion distances (visualisation) | "Not for routing purposes"; coarse network | **5** |
| 3 | OpenStreetMap (Geofabrik GCC) | Not tested from this environment | Inland distances/times | ODbL share-alike | **4** |
| 4 | AD Ports / DP World reported TEU | DOC-ONLY (press) | Throughput anchor/calibration | Manual transcription; quarterly | **4** |
| 5 | UN Comtrade | Not tested from this environment | Product exposure weights (optional) | UAE reporting gaps; re-exports | **3** |
| 6 | World Bank CPPI 2025 | DOC-ONLY | Static port-efficiency context | Measures vessel time, 2024 data | **3** |
| 7 | UNCTAD LSCI / Port LSCI | DOC-ONLY | Structural connectivity context | Index, not capacity | **3** |
| 8 | NGA World Port Index | Not tested from this environment | Port metadata | Irregular updates | **3** |
| 9 | Open-Meteo Marine / Copernicus | Not tested from this environment | Weather delay (optional) | Low relevance to a geopolitical shock | **2** |
| 10 | Freight indices (WCI, FBX, SCFI) | DOC-ONLY | Cost-shock context (headline quotes only) | Series are licensed | **2** |
| 11 | aisstream.io | Not tested from this environment | — | Thin Gulf coverage, no history | **2** |
| 12 | Carrier schedule APIs | Not tested | — | No redistribution | **1** |
| 13 | GFW / MarineCadastre / Danish AIS | Not tested | — | Wrong geography or vessel type | **1** |
| 14 | LINER-LIB / berth instances | Not tested | — | Synthetic | **1** |
| 15 | Kaggle (e.g. DataCo) | Not tested | — | Synthetic or unclear provenance | **1** |

### 7.3 IMF PortWatch: full dataset card (TESTED-OK)

| Attribute | Finding |
|---|---|
| 1. Source URL | [portwatch.imf.org data & methodology](https://portwatch.imf.org/pages/data-and-methodology) |
| 2. Owner | IMF PortWatch |
| 3. Endpoint | `https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query` and `.../Daily_Ports_Data/FeatureServer/0/query` (ArcGIS REST, JSON) |
| 4. Access | Open, no key. `maxRecordCount` 1,000; responses flag `exceededTransferLimit`, so page with `resultOffset` |
| 5. Geography | 28 chokepoints; 2,065 ports (15 in the UAE, ISO3 = ARE) |
| 6. Time coverage | History from ~2019 (**PRIOR-KNOWLEDGE**; confirm with `min(date)`). Newest Hormuz record seen: **2026-10-11** |
| 7. Update frequency | Stated weekly ("Tuesdays 9 AM ET"), but the newest record was **~6–7 weeks old** on 27 Nov 2026. Cause unknown; other chokepoints not checked |
| 8. Granularity | Daily, by vessel type |
| 9. Variables (chokepoints) | `date, year, month, day, portid, portname, n_container, n_dry_bulk, n_general_cargo, n_roro, n_tanker, n_cargo, n_total, capacity_*` (by type), `capacity, ObjectId` |
| 9. Variables (ports, 30 fields) | `date … portid, portname, country, ISO3, portcalls_{container, dry_bulk, general_cargo, roro, tanker, cargo}, portcalls, import_{…}, import, export_{…}, export, ObjectId` |
| 10. Size | ~28 rows/day for chokepoints (~70k rows since 2019); ports ~2,065 rows/day (millions). UAE-only ≈ 40k rows |
| 11. Format | JSON via REST; GeoJSON/CSV via ArcGIS Hub (**PRIOR-KNOWLEDGE**) |
| 12. Licence | **Not stated in service metadata.** Attribute "IMF PortWatch"; read the site's terms before redistributing derived files |
| 13. Redistribution | Unknown until terms are read. **[REC]** Ship aggregated weekly series only, with attribution |
| 14. Missing data | Dark/spoofed transits; preliminary values revised; small daily counts are noisy |
| 15. Biases | AIS-based (satellite signals from ~90,000 ships); trade volumes are **modelled** from vessel capacity and draught, labelled "preliminary" |
| 16. Operational relevance | High for the upstream signal; none for container-level decisions |
| 17. Proposed use | Weekly chokepoint z-scores (Hormuz, Bab el-Mandeb, Suez, Cape, Malacca); UAE port-call substitution panel |
| 18. Tested? | **Yes.** Real schema, IDs and rows retrieved on 27 Nov 2026 |

**Real chokepoint IDs:** chokepoint1 Suez Canal, chokepoint4 Bab el-Mandeb, chokepoint5 Malacca, chokepoint6 Strait of Hormuz, chokepoint7 Cape of Good Hope, chokepoint8 Gibraltar.
**Real UAE port IDs:** port744 Jebel Ali, port2025 Khalifa Port, port362 Fujairah, port561 Khor Fakkan, port5 Abu Dhabi, port306 Dubai, port72 Sharjah, port512 Jabal Az Zannah-Ruways.

**Same-day comparison of real `n_total` values** ([2025 query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2025+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json); [2026 query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2026+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json)):

| Chokepoint | 2025-10-10 | 2026-10-10 |
|---|---|---|
| Hormuz | 69 | 4 |
| Bab el-Mandeb | 34 | 22 |
| Suez Canal | 36 | 41 |
| Cape of Good Hope | 110 | 66 |

**Sample UAE port rows (real).** Import and export values are estimated metric tonnes; the unit is inferred ([2025 UAE query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2025+AND+month=10+AND+day=10&outFields=*&f=json); [2026 UAE query](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2026+AND+month=10+AND+day=10&outFields=*&f=json)):

| Port | Date | Port calls | Container calls | Import (t, est.) | Export (t, est.) |
|---|---|---|---|---|---|
| Jebel Ali | 2025-10-10 | 26 | 16 | 420,705 | 231,629 |
| Jebel Ali | 2026-10-10 | 9 | 4 | 151,131 | 67,970 |
| Khalifa Port | 2025-10-10 | 13 | 7 | 78,915 | 35,170 |
| Khalifa Port | 2026-10-10 | 1 | 0 | 0 | 10,002 |
| Fujairah | 2025-10-10 | 13 | — | 93,180 | 186,275 |
| Fujairah | 2026-10-10 | 9 | — | 154,826 | 138,968 |
| Khor Fakkan | 2025-10-10 | 1 | — | 430 | — |
| Khor Fakkan | 2026-10-10 | 2 | 2 | 61,044 | — |

**[HYPOTHESIS]** These single days point to substitution from Gulf-side ports towards Fujairah and Khor Fakkan. Single days are noisy, so test this with weekly aggregates before claiming it. One community analysis of UAE port substitution using PortWatch exists ([GitHub: hormuz-port-substitution](https://github.com/alioramuss/hormuz-port-substitution) [UNVERIFIED]). It is a useful cross-check, but it is not a source.

### 7.4 `searoute`: dataset card (TESTED-OK)

`searoute` 1.6.0 (PyPI release of 17 May 2026) is Apache-2.0 licensed. It returns a GeoJSON LineString with `length` and `duration_hours` (default 24 kn), and supports restrictions including `babalmandab, suez, panama, ormuz, malacca, sunda, south_africa, northwest`. It is explicitly **"Not for routing purposes!"** ([PyPI: searoute](https://pypi.org/project/searoute)). The underlying Eurostat network is based on the ORNL CTA Global Shipping Lane Network (2000), enriched with AIS-based European lines ([eurostat/searoute](https://github.com/eurostat/searoute)).

**Results from the actual run (nautical miles, `return_passages=True`):**

| Route | Restriction | Distance (nm) | Passages |
|---|---|---|---|
| Shanghai → Jebel Ali | none | 5,710 (≈9.9 days at 24 kn) | ormuz, malacca |
| Shanghai → Jebel Ali | `suez` | 5,710 (unchanged) | ormuz, malacca |
| Shanghai → Jebel Ali | `ormuz` | **0 (no route)** | — |
| Rotterdam → Jebel Ali | none | 6,262 | suez, gibraltar, ormuz, babalmandab |
| Rotterdam → Jebel Ali | `suez` | 11,045 (+4,783, +76%) | ormuz, south_africa |
| Rotterdam → Khalifa Port | none / `suez` | 6,353 / 11,136 | Suez / Cape |
| Shanghai → Rotterdam | none | 10,572 | Malacca–Suez |
| Shanghai → Rotterdam | `suez`, `northwest` | 13,492 | **panama (unrealistic)** |
| Shanghai → Rotterdam | `suez`, `panama`, `northwest` | 13,892 (+3,320) | sunda, south_africa |

**Pitfalls found in testing.** First, restricting only Suez on Asia–Europe silently reroutes via Panama, so always set restrictions explicitly. Second, the default 24 kn overstates container speeds; **[ASSUMED]** use 14–18 kn for slow-steaming. Third, distances exclude port approaches and TSS routing.

### 7.5 Other candidates (condensed cards)

| Dataset | Owner / URL | Access and format | Coverage / frequency | Licence | Proposed use / verdict |
|---|---|---|---|---|---|
| UNCTAD LSCI / Port LSCI | UNCTAD ([UNCTADstat maritime](https://unctadstat.unctad.org/insights/theme/45); [Port LSCI news](https://unctad.org/news/shanghai-tops-ranking-worlds-best-connected-ports)); WDI mirror IS.SHP.GCNW.XQ ([World Bank](https://data.worldbank.org/indicator/IS.SHP.GCNW.XQ?page=11)) | CSV/API (new API needs registration: PRIOR-KNOWLEDGE) | 900+ ports from 2006, quarterly | Free with attribution (PRIOR-KNOWLEDGE) | Context only: "Jebel Ali is highly connected". **Never** as capacity |
| World Bank CPPI 2025 | World Bank + S&P ([CPPI page](https://www.worldbank.org/en/topic/transport/publication/cppi); [S&P release, 10 Jun 2026](https://press.spglobal.com/2026-06-10-Container-Port-Performance-Index-2025-Reveals-Ports-Pivotal-Role-in-Supply-Chain-Stability)) | Annex download (format unconfirmed) | ~400 ports, annual; 2025 edition = 2024 data (pre-Hormuz) | Likely CC BY (PRIOR-KNOWLEDGE) | Static efficiency prior. Khalifa was reported No. 3 globally in a 2024 AD Ports release, edition unstated ([AD Ports](https://www.adports.ae/?p=40375)) |
| UN Comtrade | UN ([subscription wiki](https://comtradewiki.azurewebsites.net/?p=78)); `comtradeapicall` client ([PyPI](https://pypi.org/project/comtradeapicall/1.2.1/)) | Free key: 500 calls/day, 100k records/call; bulk is paid | Country × HS, annual/monthly, lagged | Free with attribution; bulk redistribution restricted (PRIOR-KNOWLEDGE) | Optional: rank HS chapters by sea-route exposure. **Not** inventory |
| OSM / Geofabrik GCC | OSM contributors | .osm.pbf, a few hundred MB (PRIOR-KNOWLEDGE) | Daily extracts | ODbL: "© OpenStreetMap contributors", share-alike for derived databases | Inland road distances Khor Fakkan/Fujairah → KEZAD |
| Natural Earth | Public domain | Shapefile/GeoJSON | Static | Public domain | Basemap fallback; `ne_10m_ports`. Shipping lanes are **not** a standard layer |
| NGA World Port Index | US NGA | API (not tested) | ~3,700 ports | Public domain | Port metadata |
| Freight indices | Drewry (WCI), Freightos/Baltic (FBX: [Baltic Exchange](https://www.balticexchange.com/en/data-services/market-information0/container-services.html); [Freightos Terminal](https://www.freightos.com/enterprise/terminal/)), SSE (SCFI) | Headline values public; series licensed | Weekly | **High risk for series** | Manually entered, dated, attributed headline table only |
| Public AIS | MarineCadastre (US only), Danish Maritime Authority (DK only), aisstream.io (terrestrial, no history), GFW (CC BY-NC, fishing focus) | Various (none tested) | — | Various | **Rejected**; PortWatch is the aggregated AIS layer |
| Academic benchmarks | LINER-LIB (Brouer et al. 2014), berth instances | GitHub (unverified URL) | Synthetic | Research | **Rejected** for v1 |
| Kaggle / HF | e.g. DataCo (~180k rows, unclear provenance) | — | — | Unclear | **Rejected** |
| Weather | Open-Meteo Marine (CC BY 4.0, non-commercial API), Copernicus (free account) | Not tested | Hourly | Open | Deferred |

### 7.6 Misuse risks the project must state explicitly

| Brief's warning | How it applies here | Control |
|---|---|---|
| Port calls ≠ container throughput | `portcalls_container` counts vessel visits; one ULCV call can equal many feeder calls | Label "port calls"; calibrate only against operator TEU releases |
| AIS estimates ≠ cargo records | PortWatch import/export are modelled tonnage, "preliminary" ([PortWatch](https://portwatch.imf.org/pages/data-and-methodology)) | Label DERIVED (modelled); never call them cargo |
| Vessel time in port ≠ container dwell | CPPI measures ship hours in port ([World Bank](https://www.worldbank.org/en/topic/transport/publication/cppi)) | No dwell claims from CPPI; dwell is ASSUMED |
| Connectivity ≠ capacity | LSCI is a relative index | Never feed LSCI into capacity constraints |
| Freight indices ≠ contract quotes | Spot benchmarks; contracts differ and lag | Option costs are ASSUMED; indices shown as context |
| Trade values ≠ shipment inventory | Comtrade is annual USD by HS; UAE re-exports distort it | Exposure weights only |
| Missing AIS ≠ no activity | Dark transits explicitly reported in Hormuz ([USNI](https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows)) | Treat PortWatch counts as a lower bound; show a "NO DATA" state distinct from zero |
| *(new)* `searoute` defaults | Silent Panama fallback; 24 kn | Explicit restrictions; ASSUMED speed |
| *(new)* Suez framing for Asia→UAE | Wrong corridor | Use Hormuz + east-coast bypass |

### 7.7 Smallest reliable dataset set

**[REC]** Use these four, plus one optional source:

1. **IMF PortWatch**: chokepoints and the 15 UAE ports, aggregated weekly.
2. **`searoute`**: route geometry for maps; three restriction sets.
3. **OSM-derived inland distances**: 4–6 legs, computed once and frozen.
4. **Operator-reported figures**, transcribed manually with date and URL: AD Ports Q3 throughput, Jebel Ali Q2, Khor Fakkan surge, Maersk surcharge schedule.
5. *(Optional)* **UN Comtrade**, for one exposure chart.

Everything else is context or rejected. **Do not build any feature whose data has not been re-tested from your own machine** (Phase 0, Section 20).

---

## 8. Real versus simulated data strategy

### 8.1 Classification of every important variable

| Variable | Class | Source / rationale |
|---|---|---|
| Chokepoint daily transits by vessel type | **REAL** | PortWatch (AIS-derived; lower bound) |
| UAE port calls by vessel type | **REAL** | PortWatch |
| UAE port import/export tonnage | **DERIVED** (modelled by PortWatch) | Capacity × draught model, preliminary |
| Weekly 7-day mean, robust z-score, alert flag | **DERIVED** | Formula on REAL inputs |
| Sea distances under restrictions | **DERIVED** | `searoute` on Eurostat network |
| Voyage days | **DERIVED** from distance + **ASSUMED** speed | 14–18 kn assumption |
| Operator TEU figures (Jebel Ali Q2, AD Ports Q3) | **REAL** (reported) | Press/operator releases, dated |
| Maersk Emergency Freight, storage-in-transit, return fees | **REAL** (published tariff, secondary summary) | [Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/) |
| Khor Fakkan delay >10 days; truck shortages | **REAL** (qualitative) → anchors an **ASSUMED** distribution | [Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure) |
| Change-of-destination fee, truck rate, extra handling | **ASSUMED** | No public UAE figure found |
| Truck-slot cap, air allotment | **ASSUMED** | Anchored to documented truck shortages |
| Arrival-week distributions (WAIT/KF/AIR) | **ASSUMED** | Stated in Section 12 |
| SKUs, demand, on-hand stock, containers, POs | **SIMULATED** | Fictional distributor |
| Shortage penalties | **ASSUMED** | Not empirically grounded; to be derived from margin in a real setting |
| Holding rate (20%/yr) | **ASSUMED** | No UAE-specific rate found |
| Policy outcomes, costs, fill rates | **SIMULATED** | Model outputs |
| LLM brief text | **SIMULATED** (generated) | Validated against evidence JSON |

### 8.2 Rules

**[REC]** Five rules govern how real and simulated data appear together:

1. **Two worlds, one wall.** The *Observatory* shows only REAL/DERIVED historical data. The *Response Lab* shows only SIMULATED experiments. The *Domino ledger* is the one place they meet, and there the boundary is drawn visibly: dominoes switch from solid to dashed at the first SIMULATED stage (Section 18).
2. **No simulated movement on real geography without a label.** A simulated container on a map of Khor Fakkan carries a persistent "Simulated scenario — not observed data" panel label.
3. **Fictional company, real geography.** This rule applies Section 10 of the brief.
4. **Freeze a dated source snapshot.** Facts about 2026 are moving: Hormuz status, carrier advisories, corridor services. Store every cited figure in a `sources.csv` with `as_of`, URL and retrieval date, and display the snapshot date ("Evidence frozen 27 Nov 2026"). Re-freezing is a versioned release, never a silent update.
5. **Historical analysis and hypothetical response experiments never share a chart axis** unless an "observed | modelled" divider is drawn.

---

## 9. Commercial and academic competitive landscape

### 9.1 What commercial products do

Between October 2025 and May 2026, every major visibility and planning vendor launched named AI agents. The thing that sets them apart is **proprietary data and enterprise integration, not algorithms**.

| Vendor | Verified 2025–26 capability | Data moat |
|---|---|---|
| project44 | Six AI agents announced 8 Apr 2026, including Disruption Management ("monitors global events in real time, maps their effect on a shipper's network"), plus Port Intel, Sailing Schedules, and D&D costs in Ports & Terminals ([project44](https://www.project44.com/press-releases/project44-launches-ai-agent-portfolio-at-decision44-built-on-a-decade-of-context-skills-and-orchestration/)) | Carrier integrations; 700M+ events/day (claimed) |
| FourKites | Loft orchestration platform, plus "digital workers" (9 Feb 2026) ([Business Wire](https://www.businesswire.com/news/home/20260209627320/en/FourKites-Launches-Loft-AI-Platform-to-Orchestrate-Enterprise-Systems-with-Real-World-Intelligence)); an Agentic Ocean Booking Platform (headline only) | 200+ TMS/ERP integrations |
| Kpler / MarineTraffic | Kpler acquired MarineTraffic and FleetMon ([Maritime Executive](https://www.maritime-executive.com/article/kpler-buys-marinetraffic-and-fleetmon-consolidating-ais-tracking)) and Spire Maritime satellite AIS (25 Apr 2025) ([Kpler](https://www.kpler.com/blog/kpler-completes-acquisition-of-spire-maritime-strengthening-maritime-intelligence-capabilities)). Its Container Intelligence API added terminal congestion metrics in Q1 2026 ([Kpler, 2 Mar 2026](https://www.kpler.com/blog/maritime-product-updates-smarter-risk-signals-stronger-apis-faster-mobile-experience)) | Terrestrial + satellite AIS |
| Windward | "Maritime AI" for risk and compliance; taken private by FTV Capital (Mar 2025) ([FTV Capital](https://ftvcapital.com/2025/ftv-capital-completes-acquisition-of-maritime-ai-leader-windward/)). Reported deal values differ by source | AIS behavioural analytics |
| Sea-Intelligence | Monthly GLP reliability report: 34 trade lanes, 60+ carriers ([FreshPlaza](https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/)) | Proprietary schedule data |
| Xeneta | GenAI agents (spend, supplier, capacity), index-linked contracts (13 Oct 2025) ([Cyprus Shipping News](https://cyprusshippingnews.com/2025/10/13/xeneta-launches-integrated-rate-management-ai-agents-and-indexing-solution-at-industry-summit/)); ML Market Rate Outlook ([Xeneta](https://www.xeneta.com/about-us/our-data/market-rate-outlook)) | Crowdsourced contract rates |
| Freightos | FBX/Terminal (only reseller listings verified) | Marketplace rates |
| Kinaxis | Maestro Agents with human-in-the-loop (17 Oct 2025); Agent Studio (5 Feb 2026) ([Business Wire 2025](https://www.businesswire.com/news/home/20251017746583/en/Kinaxis-Accelerates-Agentic-Era-for-Supply-Chain-Orchestration-with-the-Launch-of-Maestro-Agents); [2026](https://www.businesswire.com/news/home/20260205030346/en/Kinaxis-Introduces-Maestro-Agent-Studio-Unlocking-Next-Level-Decision-Making-Through-Composable-AI-Agents)) | Customer planning data |
| Blue Yonder | Cognitive Solutions; Inventory Ops Agent; Fulfillment Sourcing Simulator (19 May 2026) ([FinancialContent/Business Wire](https://www.financialcontent.com/article/bizwire-2026-5-19-blue-yonder-launches-new-cognitive-solutions-and-ai-driven-innovations-at-icon-2026)) | Customer planning data |
| SAP IBP/TM, o9 | **Not verified this session** | — |
| Maqta Gateway ATLP | Abu Dhabi single window; 70%+ of customs clearances through its module; no public API mentioned ([Abu Dhabi Media Office, 2023](https://mediaoffice.abudhabi/en/technology/maqta-gateway-to-further-simplify-digital-trade-via-advanced-trade-and-logistics-platform)) | Customs/PCS transactions |
| Navis N4, DP World CARGOES | TOS deployments (e.g. [DP World Jeddah](https://porttechnology.org/news/dp_world_jeddah_upgrades_to_navis_n4); [CARGOES TOS+ Southampton](https://www.hellenicshippingnews.com/dp-world-southampton-completes-go-live-of-new-terminal-operating-system-cargoes-tos/)) | Terminal operations |

**What they do well.** Real-time milestone visibility, AIS at scale, rate benchmarks and enterprise workflow. **What they do not publish.** None of these releases gives accuracy metrics for its disruption agents. Visibility vendors stop at "where is it and when will it arrive". Planning (APS) vendors start from internal supply and demand. Marketing claims a link from port disruption through corridor choice to SKU exposure, but no vendor demonstrates it publicly.

### 9.2 Academic anchors

| Work | Key finding | Use in project |
|---|---|---|
| Verschuur, Lumma & Hall (2025), *Nature Communications* 16:10421 ([DOI](https://doi.org/10.1038/s41467-025-65403-w)) | ~USD 192bn/yr of trade at risk at chokepoints; losses ~USD 10.7bn/yr plus ~3.4bn/yr from freight costs | Macro framing |
| Devetak, Verschuur & Klimek (2026), arXiv:2606.13431 ([arXiv](https://arxiv.org/html/2606.13431)), **preprint** | Hormuz is "non-reroutable". Losses grow superlinearly with closure length (56 days: 2.54 shipping days of global net loss; 28 days: 0.74). Knowing the reopening date cut loss from 4.62 to 3.54 shipping days in a 50-day scenario | Value-of-information extension; independent support for the "no sea detour" finding |
| Brockhaus, Hinz & Serfaty (2026), Banque de France WP 1057 ([BdF, 6 Aug 2026](https://www.banque-france.fr/en/publications-and-statistics/publications/navigating-shocks-ripple-effects-shipping-route-closures)) | Red Sea transits fell ~2/3; Suez-dependent trade fell >10% and recovered within months; air share of Turkish exports rose up to 1.4 pp | Supports including an "expedite by air" option |
| Reyes-Heroles & Zhou (2026), Dallas Fed WP 2638 ([Dallas Fed, 9 Nov 2026](https://www.dallasfed.org/research/papers/2026/wp2638)) | A major chokepoint disruption raises US consumer prices ~0.2% for nearly two years; covers Red Sea 2023 and Hormuz 2026 | Context |
| Ivanov & Dolgui (2021), *IJPE* 232:107921 ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7491383)) | "Disruption tails": backlogs persist after recovery begins | Why "wait" costs more than it looks |
| Simchi-Levi et al. (2015), *Interfaces* 45(5) ([DOI](https://pubsonline.informs.org/doi/references/10.1287/inte.2015.0804); [MIT DSpace](https://dspace.mit.edu/handle/1721.1/101782)) | Time-to-recover risk-exposure model (Ford) | TTS/TTR per SKU |
| Peng et al. (2023), *Maritime Policy & Management* 50(7) ([RePEc](https://ideas.repec.org/a/taf/marpmg/v50y2023i7p835-860.html)) | AIS + LSTM port congestion prediction | Shows what proprietary-scale AIS enables; not attempted here |
| Liu et al. (2026), arXiv:2601.08013 ([arXiv](https://arxiv.org/abs/2601.08013)) | Multi-task transformer for future segment durations | Out of scope; cited to explain why |
| OptiGuide (Microsoft Research, 2023) arXiv:2307.03875 ([arXiv](https://arxiv.org/abs/2307.03875v2); [MSR blog](https://www.microsoft.com/en-us/research/blog/optiguide-genai-for-supply-chain-optimization/)) | LLM translates what-ifs; the solver remains the source of truth | AI design pattern |
| ORLM, arXiv:2405.17743 ([arXiv](https://arxiv.org/html/2405.17743v5)) | LLMs formulate industrial OR models poorly (IndustryOR 25–38% vs expert 76%) | Why the LLM must not formulate the model |
| Eppen & Martin (1988), *Management Science* 34(11) ([INFORMS](https://pubsonline.informs.org/doi/fpi/10.1287/mnsc.34.11.1380)) | Safety stock under stochastic lead time; the normal approximation can mislead (finding from prior knowledge, **not re-read**) | Why Monte Carlo checks the formula |

Works that are probably real but were **not verified** (SteadieSeifi et al. 2014 on intermodal planning; Notteboom on port systems; Ivanov 2018 IJPR) must not be cited until their DOIs are checked.

### 9.3 Where you can genuinely differentiate (no novelty claims)

**[REC]** Do **not** compete on data. There are four honest differentiators:

- **UAE-specific corridor logic**, grounded in documented 2026 events.
- **An end-to-end chain** from chokepoint to shelf. Vendors keep these in separate products.
- **Transparent, reproducible decision logic.** This means competent baselines, matched scenarios, CVaR, and a published hand-check.
- **An honest evaluation of whether an LLM adds anything** beyond a template.

Present the project as "a transparent, reproducible decision model and evaluation study". Do not describe it as "a better project44".

---

## 10. Original product concepts and ranked features

### 10.1 Assessment of the brief's concepts

Scores run 1–5. For *misleading risk*, a higher score means more risk. All scores are **[REC]**.

| Concept | Ops relevance | Data | Feasibility | Story | Career | Misleading risk | Verdict |
|---|---|---|---|---|---|---|---|
| Chokepoint Intelligence (statistical detection) | 4 | 5 (REAL) | 5 | 4 | 4 | 2 | **CORE** (inside Observatory) |
| Global Trade Pulse (observatory) | 3 | 5 | 4 | 4 | 3 | 2 | **CORE, slimmed** into Observatory (4–6 chokepoints, UAE ports) |
| The Domino Effect | 5 | 3 (mixed) | 3 | 5 | 5 | 4 unless the provenance boundary is explicit | **CORE (signature)** as a ledger |
| Stockout Countdown (TTS per SKU) | 5 | SIM | 5 | 4 | 5 | 2 | **CORE** (Domino stage 9 + Response Lab) |
| Crisis Response Lab | 5 | SIM | 4 | 4 | 5 | 3 | **CORE** |
| Resilience Frontier (cost vs service vs tail) | 4 | SIM | 4 | 4 | 4 | 3 | **CORE**, as a view in the Response Lab |
| Planner's War Room (exception prioritisation) | 4 | SIM | 3 | 3 | 4 | 3 | **OPTIONAL**; overlaps with GNM's "planner action centre"; fold into a manifest table |
| Port Intelligence | 2 | 3 | 4 | 3 | 2 | **5** (calls ≠ TEU; CPPI ≠ dwell) | **OPTIONAL, minimal** (port-call substitution panel only) |
| The Price of Waiting | 5 | SIM + REAL tariffs | 5 | 4 | 4 | 2 | **CORE**, as the WAIT cost build-up |
| The Cost of Resilience | 4 | SIM | 5 | 3 | 4 | 3 | Merge into Frontier |
| Cargo Priority Engine | 5 | SIM | 4 | 3 | 5 | 2 | **CORE**, the MIP itself |
| Port Capacity Bottleneck Simulator | 2 | proprietary | 2 | 4 | 2 | 4 | **REJECT** (terminal internals) |
| Disruption Replay | 3 | REAL | 4 | 4 | 3 | 2 | **OPTIONAL** (Observatory time scrubber) |
| Alternative Corridor Explorer | 4 | REAL status + ASSUMED capacity | 4 | 4 | 4 | 4 (announced ≠ operational) | **CORE-lite**: corridor status table + map |
| The Empty Shelf Effect | 4 | SIM | 5 | 4 | 3 | 3 | Merge into Domino stage 10 |
| Shipment Decision Passport | 4 | SIM | 4 | 4 | 4 | 2 | **CORE** ("Follow one box") |
| Recovery Timeline (TTR) | 4 | SIM | 4 | 4 | 4 | 3 | Merge into Domino ledger |
| Network Vulnerability Map | 3 | REAL/DERIVED | 3 | 4 | 2 | 3 | **OPTIONAL** |
| Capacity Auction / Allocation Lab | 3 | SIM | 3 | 3 | 3 | 3 | **DEFER**; the truck-slot shadow value covers the insight |

### 10.2 Additional concepts proposed by the research

| New concept | Why it is grounded | Verdict |
|---|---|---|
| **"What is one more truck slot worth?"** (shadow-value strip) | The binding constraint in 2026 was landside. The worked case shows the third slot is worth ~AED 14.5k and the fourth ~AED 216 (SIMULATED) | **CORE**, inside the Response Lab |
| **Change-of-destination feasibility checklist** | Carrier approval, prepaid charges, B/L control, document destination (the phytosanitary example) | **CORE**, as option-infeasibility flags |
| **Value of knowing the reopening date** | Devetak et al. quantify it ([arXiv 2606.13431](https://arxiv.org/html/2606.13431)) | **OPTIONAL** extension: compare a plan made knowing the WAIT distribution against one made on the quoted ETA |
| **Detection scorecard** (lead time, false alarms on the holdout) | Makes the statistics honest and testable | **CORE**, inside the Observatory |
| **Brief vs template comparison panel** | AI evaluation made visible | **CORE**, inside Method |

### 10.3 Final ranking

**[REC]** Five core experiences, in priority order:

1. **Response Lab.** Policy ladder P0–P6, matched scenarios, frontier, truck-slot value, stress tests.
2. **Domino ledger / Follow one box.** The signature interaction.
3. **Observatory.** Chokepoint detection, holdout scorecard, UAE port-call panel, corridor status.
4. **60-second Story.**
5. **Method.** Provenance, limitations, AI evaluation, downloads.

Everything else is deferred or rejected.

---

## 11. Recommended mathematical methodology

Each card gives the business problem, the formulation, inputs and outputs, assumptions, limitations, a small example, libraries, why the method beats simpler options, and a plain-English line you can use in interview. Examples marked *computed* were run in the worked-case script (`case.py`).

### 11.1 Seasonal baseline with robust z-score (detection; CORE)

- **Problem.** Is traffic through Hormuz or Bab el-Mandeb abnormally low this week, early enough to act on open POs and in-transit containers?
- **Formulation.** Let $x_t$ be the trailing 7-day mean of `n_total` (or `n_container`). Using a baseline of the same calendar window in prior years:
  $$z_t = 0.6745\,\frac{x_t - \operatorname{median}_{\text{base}}}{\operatorname{MAD}_{\text{base}}},\qquad \operatorname{MAD} = \operatorname{median}\lvert x - \operatorname{median}\rvert$$
  Raise an alert when $z_t < -k$ for $m$ consecutive days. **[REC]** Pre-register $k = 3$ and $m = 3$.
- **Inputs / outputs.** PortWatch daily counts in; a daily $z$, an alert flag and the alert date out.
- **Assumptions.** The baseline period is "normal" and AIS coverage is stable.
- **Limitations.** AIS gaps and spoofing in conflict zones; slow declines; thresholds must be pre-registered.
- **Worked example (synthetic counts, *computed*).** Baseline of 14 days = [72, 68, 75, 70, 71, 66, 74, 69, 73, 70, 67, 72, 71, 70], giving median 70.5 and MAD 1.5. A day of 64 gives $z = 0.6745 \times (64 - 70.5)/1.5 = -2.92$. A day of 52 gives −8.32, and 38 gives −14.61. The plain mean/SD is 70.57/2.56.
- **Why not a plain z-score?** A single odd day, such as a holiday or a data gap, inflates the SD and hides the next shock. Median and MAD resist this.
- **Precedent.** The World Bank's Chokepoints Monitor uses a **centred** 7-day mean against a same-day-of-year baseline ([World Bank notebook](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html)). A centred mean uses future days, so live detection must use a **trailing** mean.
- **Libraries.** pandas or DuckDB SQL; it also works in Excel with `MEDIAN` and `ABS`.
- **Interview line.** "I flag a corridor when this week's traffic is many 'typical deviations' below what that week normally looks like. I use medians so one odd day can't fool it."

### 11.2 PELT change-point detection (labelling; OPTIONAL)

- **Problem.** On what date did the regime change, both at onset and at recovery?
- **Formulation.** $\min_{\tau} \sum_{i} \mathcal{C}(y_{\tau_{i-1}:\tau_i}) + \beta\,\lvert\tau\rvert$, where $\mathcal{C}$ is the segment cost (L2 or RBF) and $\beta$ is a penalty on the number of change points.
- **Library.** `ruptures` (BSD-2), e.g. `rpt.Pelt(model="l2").fit(x).predict(pen=beta)` ([GitHub](https://github.com/deepcharles/ruptures); [docs](https://centre-borelli.github.io/ruptures-docs/); Truong, Oudre & Vayatis, [arXiv 1801.00826](https://export.arxiv.org/pdf/1801.00826)).
- **Limitations.** Very sensitive to $\beta$, and it is **retrospective**: it sees the whole series. Use it to label events and to evaluate the live z-score rule, **never** as the live alarm.
- **Why include it.** It is new to your portfolio, and it gives an objective onset date against which to score detection lead time.

### 11.3 Capacitated allocation MIP (decision; CORE)

- **Problem.** Which containers should get a change of destination to Khor Fakkan with a bonded truck, given scarce truck slots? How much should be air-freighted, given an air allotment? All of this is traded against shortage and holding costs.
- **Formulation.** Sets: containers $k$, options $o \in \{\text{WAIT}, \text{KF}\}$, SKUs $s$, weeks $t$.
  $$\min \sum_{k,o} c_o\,y_{ko} + \sum_s r_s\,a_s + \sum_{s,t}\big(h_s I^{+}_{st} + p_s I^{-}_{st}\big)$$
  subject to:
  $$\sum_o y_{ko} = 1\ \ \forall k;\qquad \sum_k y_{k,\text{KF}} \le \text{Slots};\qquad \sum_s w_s a_s \le \text{AirKg}$$
  $$I^{+}_{st} - I^{-}_{st} = I^{+}_{s,t-1} - I^{-}_{s,t-1} + \sum_{k,o} q_{ks}\,y_{ko}\,\mathbb{1}[\text{arr}_o = t] + a_s\,\mathbb{1}[\text{arr}_{\text{AIR}} = t] - d_{st}$$
  with $y_{ko} \in \{0, 1\}$ and $a_s, I^{\pm} \ge 0$. $I^{-}$ is a backlog.
- **Inputs.** Container contents $q_{ks}$, option costs $c_o$, air cost per unit $r_s$ and weight $w_s$, capacities, demand, holding cost $h$ and penalty $p$.
- **Outputs.** The assignment, air units, inventory paths and, from the LP relaxation, the shadow value of capacity.
- **Assumptions.** Planning arrival weeks are known in the deterministic version; backlog rather than lost sales; linear costs.
- **Limitations.** A deterministic plan understates its own risk (the flaw of averages; see Section 12). Penalties are invented.
- **Libraries.** PuLP 2.9.0 calling HiGHS (`highspy` 1.16, MIT) ([PyPI highspy](https://pypi.org/project/highspy/)). OR-Tools is not needed unless vehicle routing enters scope.
- **Why not a rule?** The solver sees interactions. In the worked case the rule protected two SKUs twice over and starved the third.
- **Interview line.** "Each diverted box should buy the most shortage relief per dirham. The solver checks every combination rather than doing one greedy pass."

### 11.4 Stochastic lead time with Monte Carlo evaluation (CORE)

- **Problem.** How does each fixed plan perform when arrivals and demand are uncertain?
- **Formulation.** Draw $N$ scenarios $\omega$ of arrival weeks (one correlated shock per option per scenario) and weekly demand. Evaluate each policy's cost $C(\pi, \omega)$, then report the mean, SD, VaR, CVaR, fill rate and $P(\text{stockout})$.
- **Key rule.** Use **separate seeds** for optimisation (seed 7, $S = 300$) and evaluation (seed 2026, $N = 10{,}000$). Evaluate every policy on the **same** draws (common random numbers) and report **paired** differences.
- **Why not deterministic only?** In the worked case the deterministic MIP's plan cost understates its simulated mean by 38%.
- **Note on overlap.** *Grounded No More* already uses Monte Carlo with common random numbers, so here it is an evaluation tool, not the headline.

### 11.5 Sample average approximation and CVaR (CORE, one variant)

- **SAA.** Minimise the average cost over $S$ sampled scenarios inside the MIP.
- **CVaR (Rockafellar–Uryasev linearisation).**
  $$\min\ \eta + \frac{1}{(1-\alpha)S}\sum_{i=1}^{S} u_i,\qquad u_i \ge C_i - \eta,\quad u_i \ge 0$$
- **Worked example (*computed*).** Costs [10, 12, 11, 13, 10, 14, 12, 11, 40, 60] have mean 19.3. CVaR at 80% is the mean of the worst 20%: (40 + 60)/2 = **50**.
- **Interview line.** "CVaR is the average of the bad cases. I use it so that a plan that is cheap on average but terrible one time in ten doesn't win."

### 11.6 Safety stock with lead-time variance (forward-looking policy)

- **Formulation.** $SS = z\sqrt{L\sigma_d^2 + d^2\sigma_L^2}$ ([Wikipedia: Safety stock](https://en.wikipedia.org/wiki/Safety_stock)). Wikipedia itself warns that "No universal formula exists for safety stock".
- **Normal example.** $z = 1.645$, $L = 6$ wk, $\sigma_d = 50$/wk, $d = 200$/wk, $\sigma_L = 1$ wk: $SS = 1.645\sqrt{6 \cdot 2500 + 40000 \cdot 1} = 1.645\sqrt{55000} = 385.8$ units.
- **Disrupted example.** $L = 8$, $\sigma_L = 2.5$: $SS = 1.645\sqrt{20000 + 250000} = 854.8$ units. **Lead-time variance dominates.**
- **Limitation.** The formula assumes normal lead time. Disrupted lead times are discrete and bimodal (wait vs reroute), so check the promised service level with Monte Carlo. *Retail Floor → Planning Desk* already uses this formula, so treat it as supporting, not new.

### 11.7 Days of cover, time-to-survive and time-to-recover (diagnostics)

- **Days of cover.** $DoC = \text{available stock}/\text{average daily demand}$. This is the planner's triage view and drives the P2 rule.
- **TTS.** Cover at onset before stockout with no response. In the case: A = 300/200 = **1.5 weeks**, B = 2,500/1,000 = **2.5 weeks**, C = 600/400 = **1.5 weeks**.
- **TTR.** Days from onset until the SKU is back to target cover or zero backlog.
- **Framing.** Simchi-Levi et al. ([MIT DSpace](https://dspace.mit.edu/handle/1721.1/101782)). Exposure exists when TTR > TTS.

### 11.8 Route geometry (context only)

`searoute`/NetworkX shortest paths produce the maps and distance deltas. **The decision does not depend on them**, because the importer does not choose sea legs. Voyage days = nm ÷ (kn × 24). For example, the Rotterdam→Jebel Ali Cape detour of 4,783 nm ÷ (16 × 24) ≈ 12.5 days [DERIVED, with speed ASSUMED]. This is consistent with UNCTAD's ~12 days for Asia–Europe ([UNCTAD](https://unctad.org/news/red-sea-crisis-and-implications-trade-facilitation-africa)).

### 11.9 Methods considered and not recommended

| Method | Why not (v1) |
|---|---|
| Discrete-event simulation | Port and queue internals are outside the importer's control; represent them as a delay distribution plus a capacity cap. GNM already shows DES |
| Deep-learning / ML forecasting | Demand is not the dominant uncertainty; little labelled history; LightGBM already in *Forecast vs Instinct* |
| Full multi-objective / Pareto machinery | Mean vs CVaR plus cost-per-protected-service is enough |
| Network optimisation across many ports | Overreach for one importer |
| Time-series forecasting of transits | Detection, not prediction, is the decision-relevant task |

---

## 12. Hand-worked representative analytical case

> **Every input in this section is ASSUMED and every output is SIMULATED, unless a source is cited.** The case describes a fictional distributor. **It is not evidence of real savings.** It was actually executed with Python 3.13, PuLP 2.9.0 and HiGHS 1.16 (`/home/claude/scratch_case/case.py`, `stress.py`, `results.json`).

### 12.1 Setting

A fictional KEZAD distributor has five 40′ containers (FEU) inbound from Asia, held up by a Hormuz-type closure. Time runs in weekly buckets over a horizon of T = 8 weeks. Currency is AED, using the dirham peg of 3.6725 AED/USD.

**SKUs [ASSUMED]**

| SKU | Demand/wk | On hand | Unit value (AED) | Shortage penalty (AED/unit-week) | Holding (0.4% of value/wk) | Air kg/unit |
|---|---|---|---|---|---|---|
| A cordless drill kit | 200 | 300 | 250 | 60 | 1.00 | 3 |
| B tile adhesive 25 kg | 1,000 | 2,500 | 20 | 4 | 0.08 | not air-able |
| C LED panel | 400 | 600 | 60 | 15 | 0.24 | 2 |

**Containers [ASSUMED]:** K1 = 800 A; K2 = 2,000 B; K3 = 2,000 B; K4 = 1,600 C; K5 = 400 A + 800 C.

**Options [costs ASSUMED unless cited]**

| Option | Planning arrival week | Cost per container | Build-up |
|---|---|---|---|
| WAIT (contracted routing to Khalifa/KEZAD) | 6 | **AED 4,456** | 21 chargeable days × 2 TEU × USD 25 × 3.6725 = 3,856, plus AED 600 normal drayage. The USD 25/TEU/day after 14 free days is from the Maersk advisory ([Tradlinx](https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/)) |
| KF (change of destination to Khor Fakkan + bonded truck) | 3 | **AED 5,800** | COD fee 1,800 + truck 2,800 + extra handling/customs/docs 1,200. Capacity: **3 containers** (truck slots) |
| AIR (new buy) | 2 | AED 18/kg, so A = AED 54/unit and C = AED 36/unit | Allotment 1,200 kg |
| Excluded common cash | — | AED 15,424 per container | USD 3,000 Emergency Freight + USD 1,200 Abu Dhabi return fee, both from the Maersk advisory. Paid whatever is chosen, so including it in the comparison would double-count |

The KF delay distribution and the truck cap are anchored to reports of Khor Fakkan delays of more than 10 days and truck shortages ([Kuehne+Nagel](https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure)). The ~250 km haul to KEZAD is assumed, anchored to Drewry's 130 km Khorfakkan–Dubai ([Drewry/HSN](https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/)).

**Stochastic model [SIMULATED].** Each scenario has one common shock, so all WAIT containers share the same fate:

- WAIT arrival week: {4: 0.15, 5: 0.20, 6: 0.30, 7: 0.20, 8: 0.10, beyond horizon: 0.05}
- KF arrival week: {3: 0.6, 4: 0.3, 5: 0.1}
- AIR arrival week: {2: 0.85, 3: 0.15}
- Demand: Normal(mean, CV 0.25), clipped at 0
- Seeds: optimisation seed 7 (S = 300); evaluation seed 2026 (N = 10,000), with the same draws for every policy

### 12.2 Reproducing it in Excel

**[REC]** Build one sheet per policy using this layout. Rows are weeks 1–8. For each SKU, add columns for *Arrivals*, *Demand* and *End inventory*. Then:

```
End_inv[t]   = End_inv[t-1] + Arrivals[t] - Demand[t]        (End_inv[0] = On hand)
Short[t]     = MAX(0, -End_inv[t])                            (backlog unit-weeks)
Hold[t]      = MAX(0,  End_inv[t]) * holding_rate
Penalty      = SUM(Short) * penalty_rate
Spend        = (#WAIT * 4456) + (#KF * 5800) + air_units_A*54 + air_units_C*36
Total        = Spend + SUM(Hold over SKUs) + SUM(Penalty over SKUs)
```

Arrivals: a container arrives in full in its option's planning week. Air units arrive in week 2. Shortages are backlogged, and later arrivals fill the backlog first. You can then use Excel Solver with binary cells $y_{k,KF}$, a constraint of $\le 3$, and air units constrained by kg $\le 1{,}200$ to reproduce the deterministic MIP.

### 12.3 Hand check 1: P0 fixed routing (all WAIT; deterministic)

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| A end inventory | 100 | −100 | −300 | −500 | −700 | 300 | 100 | −100 |
| B end inventory | 1,500 | 500 | −500 | −1,500 | −2,500 | 500 | −500 | −1,500 |
| C end inventory | 200 | −200 | −600 | −1,000 | −1,400 | 600 | 200 | −200 |

- Shortage unit-weeks: A 1,700 × 60 = 102,000; B 6,500 × 4 = 26,000; C 3,400 × 15 = 51,000. **Penalty = 179,000.**
- Holding: A 500 × 1.00 + B 2,500 × 0.08 + C 1,000 × 0.24 = 500 + 200 + 240 = **940.**
- Spend: 5 × 4,456 = **22,280.**
- **Total = 202,220.** This matches the script.

### 12.4 Hand check 2: P4 deterministic MIP

The decision is KF for K1, K3, K4; WAIT for K2, K5; and 100 units of A by air.

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| A | 100 | 0 | 600 | 400 | 200 | 400 | 200 | 0 |
| B | 1,500 | 500 | 1,500 | 500 | −500 | 500 | −500 | −1,500 |
| C | 200 | −200 | 1,000 | 600 | 200 | 600 | 200 | −200 |

- Spend: 3 × 5,800 + 2 × 4,456 + 100 × 54 = **31,712.**
- Penalty: B 2,500 × 4 + C 400 × 15 = **16,000.**
- Holding: 1,900 × 1.00 + 4,500 × 0.08 + 2,800 × 0.24 = 1,900 + 360 + 672 = **2,932.**
- **Total = 50,644.** This matches the solver.

### 12.5 Results across the policy ladder [SIMULATED]

Costs and spend are in AED. MC = 10,000 evaluation scenarios. The Monte Carlo standard error of the mean ranges from 220 (P6) to 1,243 (P0).

| Policy | Decision | Spend | Deterministic total | MC mean | MC SD |
|---|---|---|---|---|---|
| P0 fixed routing | all WAIT | 22,280 | 202,220 | 232,144 | 124,272 |
| P1 cost-min (spend only) | same as P0 | 22,280 | 202,220 | 232,144 | 124,272 |
| P2 rule-based | KF: K1, K4, K5; air A 200, C 300 | 47,912 | 79,568 | 95,055 | 23,684 |
| P3 service-protect | KF: K2, K3, K5; air A 100, C 450 | 47,912 | 72,654 | 110,254 | 50,351 |
| P4 deterministic MIP | KF: K1, K3, K4; air A 100 | 31,712 | 50,644 | 82,102 | 33,691 |
| P5 SAA mean-MIP | KF: K1, K3, K4; air A 202.3, C 62.9 | 39,500 | 57,337 | **79,654** | 26,925 |
| P6 SAA CVaR90-MIP | KF: K1, K3, K4; air A 280.5, C 179.2 | 47,912 | 62,946 | 81,196 | **21,954** |

| Policy | VaR95 | CVaR95 | MC unit-weeks short | MC fill rate | P(A short) |
|---|---|---|---|---|---|
| P0 | 488,717 | 544,151 | 13,640 | 0.502 | 1.00 |
| P2 | 138,599 | 153,922 | 8,134 | 0.667 | 0.58 |
| P3 | 220,521 | 255,263 | 3,919 | 0.789 | 0.94 |
| P4 | 151,612 | 177,499 | 5,161 | 0.723 | 0.85 |
| P5 | 135,113 | 157,294 | 4,855 | 0.741 | 0.63 |
| P6 | **126,057** | **145,293** | 4,535 | 0.759 | 0.48 |

**P2 rule, written down before results [REC].** Divert containers in order of lowest days of cover first, breaking ties by cargo value, up to the truck cap. Then air-freight one week of demand for air-able SKUs with cover under 2 weeks, capped by the allotment. **P3** minimises unweighted unit-weeks short, then cost.

**Paired differences against P2** (same 10,000 scenarios):

| Policy | Mean difference vs P2 (AED) | 95% CI | Beats P2 in |
|---|---|---|---|
| P0 | +137,089 | ±2,101 | 4.0% |
| P3 | +15,199 | ±635 | 38.6% |
| P4 | −12,953 | ±324 | 81.7% |
| P5 | **−15,401** | **±220** | 93.1% |
| P6 | −13,859 | ±186 | 93.5% |

### 12.6 What the case teaches

1. **Weak baselines exaggerate.** Measured against fixed routing, every response "saves" AED 137k–152k. Measured against a competent rule, the best optimiser saves **AED 15,401 (~16% of P2's 95,055)**. Report the second number.
2. **Why the optimiser wins.** The rule diverted K5 (A + C), whose SKUs K1, K4 and air were already covering. B, which is low value and high volume, ran 6,500 unit-weeks short. The MIP diverts K3 (B) instead.
3. **The metric drives the decision.** P3, which optimises unweighted unit-weeks, diverts the cheap, bulky B containers and worsens both mean and tail cost. Weight shortages by business impact, or report service per SKU.
4. **The flaw of averages.** P4's plan cost is 50,644, but its simulated mean is 82,102 (+62%; the plan understates by 38%). SAA's in-sample objective was 77,747 against 79,654 out of sample (+2.5%). That gap is why the two seeds must be separate.
5. **The risk trade-off.** P6 cuts CVaR95 by 12,001 compared with P5 (145,293 vs 157,294), for +1,542 of mean cost, mainly by buying more air units (spend +8,411).
6. **Truck-slot value** (deterministic MIP re-solved):

| KF truck slots | MIP objective (AED) | Marginal value of the slot |
|---|---|---|
| 1 | 81,756 | — |
| 2 | 65,140 | 16,616 |
| 3 | 50,644 | 14,496 |
| 4 | 50,428 | 216 |
| 5 | 50,428 | 0 |

7. **Stress tests.** Policies are fixed at base assumptions and re-evaluated on new draws. Each cell is MC mean / CVaR95 in AED.

| Policy | KF congestion: KF arrival {3:.2, 4:.4, 5:.3, 6:.1} | Longer closure: WAIT arrival {6:.2, 7:.3, 8:.3, 9+:.2} | Demand CV 0.5 |
|---|---|---|---|
| P2 rule | 111,410 / 197,742 | 113,467 / 168,512 | 108,480 / 198,250 |
| P4 deterministic MIP | 107,636 / 235,281 | 104,437 / 209,074 | 101,130 / 239,246 |
| P5 SAA | 99,761 / 207,850 | 97,842 / 184,701 | 96,551 / 213,062 |
| P6 CVaR | 96,825 / 189,078 | 96,160 / 168,695 | 96,072 / 195,622 |

**Under every stress, the deterministic MIP has a worse tail than the simple rule.** CVaR roughly ties the rule on tail and beats it on mean. The honest headline is: *"the optimised plan is cheaper on average and no worse in the tail than a good rule"*. It is **not** *"the optimiser is safer"*.

### 12.7 Known simplifications (state them on the site)

- Backlog, not lost sales.
- No further POs arrive within 8 weeks, so B's end-of-horizon backlog is an artefact.
- WAIT and KF delays are perfectly correlated across containers.
- COD acceptance is certain.
- The purchase price of air units is treated as cash, not cost.
- Penalties are invented.
- No public source exists for a UAE COD fee, the Khor Fakkan→KEZAD truck rate during the crisis, or 2026 air rates.

---

## 13. Fair baseline and experimental design

### 13.1 Lessons from *Grounded No More* turned into controls

| GNM lesson (from the brief) | Control in *Against the Current* |
|---|---|
| A weak baseline exaggerates benefits | P2 is a competent rule written down before results are seen. Headline numbers are always reported against P2, never against P0 |
| Excluding system-wide consequences flatters local decisions | Truck-slot cap, KF congestion stress, COD refusal, and documents treated as infeasibility flags |
| Net inventory value ≠ acquisition cash | A separate cash report (Section 14). Air-unit purchase price and common surcharges are shown as cash, outside the cost comparison |
| Calibration targets chosen after looking at results introduce bias | Thresholds, penalties, distributions, seeds and acceptance criteria are committed in `preregistration.yaml` before any holdout run |
| Passing tests ≠ operational validity | Separate "verification" (software is correct) from "validation" (model is realistic). The second needs practitioner review |
| Simulated results ≠ achievable savings | The words "savings" and "loss" are banned in UI copy. Use "modelled cost difference" |
| AI reviews ≠ domain experts | Red-team section labelled as AI-generated; real practitioner questions in Section 23 |

Your repo audit adds one point. GNM's P0 baseline was calibrated to a chosen target range rather than benchmarked, and its generator gave its own forecast a "home advantage" ([grounded-no-more repo](https://github.com/akashgajjar07-hue/grounded-no-more), README and LIMITATIONS). **[REC]** In this project, the simulated world should be written down **before** the optimiser is tuned, and its parameters frozen.

### 13.2 Baseline ladder

| Policy | Represents | Status |
|---|---|---|
| P0 fixed contracted routing | "Do nothing different" | Computed |
| P1 cost-minimising on spend only | Shows that naïve cost-min collapses to P0 | Computed |
| P2 competent rule (days of cover first; air for cover < 2 weeks) | What a good planner does in Excel | Computed |
| P3 service-protecting (unweighted unit-weeks) | Service-first instinct | Computed |
| P4 deterministic MIP | Optimiser fed quoted ETAs | Computed |
| P5 stochastic (SAA) MIP | Optimiser under uncertainty | Computed |
| P6 CVaR MIP | Risk-averse optimiser | Computed |
| P7 AI-assisted (an LLM proposes the plan from the same information) | Tests whether GenAI can plan | **Not computed.** Record prompt and model version; score with the same simulator and seeds |

**[REC]** Add one more competent baseline before coding: **P2b "planner with a spreadsheet Solver"**. This is the deterministic MIP built in Excel. It shows that the gain comes from stochastic thinking, not from Python.

### 13.3 Detection experiment: periods and splits

| Period | Use |
|---|---|
| 2019–2022 PortWatch (2020 Q2 excluded or flagged for COVID) | Calibrate baseline windows |
| Jan–Oct 2023 | Validate false-alarm rate |
| **Holdout 1: Nov 2023–2024 (Red Sea)** | Score detection lead time against the documented 17 Nov 2023 onset ([World Bank notebook](https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html)), days to detect, and magnitude compared with the published −45% Suez / +67% Cape |
| **Holdout 2: 2026 (Hormuz)** | Live test on a frozen snapshot; onset 28 Feb 2026 |

**Detection metrics.** Detection delay = alert date − documented onset. False alarms per year in the non-event period. Missed events. The $k$, $m$ and baseline window are fixed in the committed file. If thresholds change after the holdout has been seen, report **both** the original and the revised results.

**Open risk.** Whether PortWatch's 2026 Hormuz series is affected by AIS spoofing or jamming was not verified. It must be checked before Hormuz is used as a holdout.

### 13.4 Decision experiment

- **Calibration.** Distributions are anchored to sources dated on or before the decision date $D$ (for example, carrier advisories up to $D$). Nothing later is used.
- **Optimisation and evaluation.** Separate seeds; common random numbers across policies; paired confidence intervals.
- **Pre-registered acceptance criteria [REC example]:** (i) the chosen policy beats P2 on paired mean cost, with a 95% CI that excludes 0; (ii) CVaR95 is no more than 5% worse than P2's; (iii) no SKU's fill rate falls more than 5 points below P2; (iv) the result holds in at least 3 of 4 stress scenarios.
- **Status in the worked case.** P5 passes (i). It passes (ii): CVaR95 157,294 is 2.2% worse than P2's 153,922. Criteria (iii) and (iv) still need per-SKU fill output and a fourth stress scenario. **Do not claim a pass until they are computed.**

### 13.5 Sensitivity and structural uncertainty

- **One at a time:** truck slots, COD fee, air rate, penalties, holding rate.
- **Distribution shifts:** the three stress tests in Section 12.6, plus a fourth to be added. **[REC]** The fourth should be "COD refusal probability 30%".
- **Structural alternatives:** correlated vs independent delays; backlog vs lost sales; COD acceptance below 1; a COD fee that rises with market-wide demand (competition for capacity); rolling re-planning vs a one-shot plan.

### 13.6 System-wide effects: represented or excluded

| Effect | Treatment |
|---|---|
| Congestion transferred to the east-coast port | **Represented** as a shifted KF delay distribution (stress 1), optionally as a function of market-wide diversions (an exogenous parameter) |
| Inland transport bottleneck | **Represented** as a hard truck-slot cap; shadow value reported |
| Competition for alternative capacity | **Represented** as a stress on COD fee and refusal probability |
| Additional handling | **Represented** as a cost line |
| Customs and contractual restrictions | **Represented** as option-infeasibility flags (documents naming the original destination; regime withdrawal) |
| Increased lead-time variability | **Represented** as wider distributions |
| Delayed replenishment of later POs | **Partly**: the 8-week horizon has no further POs. **[REC]** v1.1 adds one follow-on PO |
| Shortages elsewhere in the network | **Excluded**: single DC. Stated |
| The importer's own effect on port congestion | **Excluded**: negligible for one importer. Stated |
| Carrier network re-optimisation | **Excluded**: carrier decisions are exogenous. Stated |

### 13.7 Leakage prevention and reproducibility

- Use trailing baselines only. PELT is for labelling only. No future advisories in the calibration.
- Pin versions in `uv.lock`. The case used PuLP 2.9.0, HiGHS 1.16 and numpy 2.5.3.
- Use a single `python -I` entry point that writes results JSON with a hash.
- Keep an Excel hand-check sheet reproducing P0 and P4.
- Record the evidence snapshot date on every output.

---

## 14. Business and financial metric definitions

### 14.1 Four kinds of number that must never be added together

**[REC]** Every metric is one of four kinds: **cash outflow**, **operating cost**, **expected (modelled) shortage cost**, or **stock/value measure**. *Total modelled logistics cost* = incremental option spend + air freight + carrying cost + expected shortage penalty. It excludes cargo value, purchase price and common surcharges.

### 14.2 Definitions

| Metric | Definition | Kind |
|---|---|---|
| Shipment delay | $\Delta_k = \text{actual availability date}_k - \text{planned availability date}_k$; report mean, P90, max | Time |
| On-time delivery | $\text{OTD} = \frac{\#\{k: \Delta_k \le 0\}}{\#k}$ | Service |
| Lead-time variability | SD (or P90 − P50) of door-to-door lead time | Time |
| Transportation cost | $\sum$ freight + COD fee + inland haul | Cash |
| Additional handling | $\sum$ extra lifts, storage, documentation | Cash |
| D&D / storage exposure | $\sum_k \max(0, \text{days}_k - \text{free}_k) \times \text{rate}$. Example: WAIT = 21 × 2 TEU × USD 25 = USD 1,050 | Cash (expected or actual) |
| Emergency transport spend | Air/sea-air freight attributable to the response; common surcharges reported separately | Cash |
| Shortage exposure | $\sum_{s,t} \max(0, -I_{s,t})$ unit-weeks. In the case, P0 = 11,600 (deterministic) | Service |
| Unfulfilled demand | Backlog at horizon end (or lost units under a lost-sales variant) | Service |
| Fill rate | $\sum \text{served from stock} / \sum \text{demand}$ | Service |
| Cycle service level | $P(\text{no stockout in cycle})$; **never mixed with fill rate** ([Wikipedia](https://en.wikipedia.org/wiki/Safety_stock)) | Service |
| Carrying cost | $\sum h_s I^{+}_{s,t}$, with $h = \text{annual rate} \times \text{value}/52$ (20%/yr ASSUMED) | Operating (opportunity) cost |
| Capacity utilisation | slots used ÷ slots available (truck slots; air kg) | Operational |
| TTS / TTR | Section 11.7 | Time |
| Total modelled logistics cost | incremental spend + carrying + expected shortage penalty | Operating + modelled |
| Cost per unit of protected service | $\frac{C(\pi) - C(P2)}{\text{unit-weeks short}(P2) - \text{unit-weeks short}(\pi)}$ | Ratio |
| Emissions | **Not computed in v1** | — |

**Cost-per-protected-service examples [SIMULATED].** P3 vs P2: +15,199 ÷ (8,134 − 3,919 = 4,215) = **AED 3.6 per unit-week protected**. That is below A's and C's penalties but close to B's, so whether it is worth it depends on which SKU is protected. P6 vs P2: −13,859 ÷ 3,599 is negative, meaning P6 is both cheaper and better.

### 14.3 Value taxonomy and double-counting rules

| Concept | What it is | In total modelled cost? |
|---|---|---|
| Cargo value | Invoice value in the box; the insurance exposure base | **No.** Never add it to costs |
| Inventory value | Book value on hand or in transit | **No.** Only its carrying charge counts |
| Cash expenditure | Actual payments, including purchase price of air units | Reported separately |
| Operating cost | Spend + carrying cost attributable to the decision | Yes |
| Expected shortage cost | Penalty × unit-weeks short (a proxy for lost margin and goodwill) | Yes, labelled *modelled* |
| Actual financial loss | Realised lost margin or penalties after the event | Only in an ex-post review; never mixed with simulated cost |
| Opportunity cost | Capital tied up | Already inside carrying cost; do not add again |

**Rules [REC].**

1. Common costs (Emergency Freight, return fees) are excluded from the option comparison but shown in the cash report.
2. Never count both lost margin and a penalty that already includes margin.
3. Holding cost on in-transit stock counts once, against whoever owns it. Under FOB, the importer owns it from loading.
4. Simulated differences are "modelled cost differences", not "savings".
5. The site **never** claims actual lost revenue.

---

## 15. AI contribution and evaluation framework

### 15.1 Who should do what

| Layer | Best tool | In this project |
|---|---|---|
| Hard constraints and policy | Business rules | Closed chokepoint means the WAIT distribution shifts; truck cap; document infeasibility |
| Signal detection | Statistics | Robust z-score; change points for labelling |
| Prediction with history | ML, only if labelled history exists | **Not used.** LightGBM is already shown elsewhere in your portfolio |
| Allocation | Optimisation (MIP, HiGHS) | Container/air allocation; shadow value of slots |
| Network what-if | Graph algorithms | `searoute` under restrictions (maps) |
| Explanation and drafting | Generative AI, constrained | 150-word planner brief from evidence JSON + solver output |
| Agentic workflows | **Out of scope** | Multi-step autonomous tool use adds failure modes; at most an offline scripted pipeline |
| Accountability | **Humans** | Accept or override; set risk appetite; call carriers and customers; sign off |

**Evidence for this split.** OptiGuide keeps the solver as the source of truth and uses the LLM to translate what-if questions ([arXiv:2307.03875](https://arxiv.org/abs/2307.03875v2)). LLMs still formulate industrial optimisation models poorly: 25–38% accuracy on IndustryOR for fine-tuned models, 28% for GPT-4 zero-shot, against 76% for experts ([ORLM, arXiv:2405.17743](https://arxiv.org/html/2405.17743v5)). Simchi-Levi et al. argue that planners lose time explaining and adjusting tools rather than computing, but their abstract gives **no quantitative evaluation** ([arXiv:2507.21502](https://arxiv.org/abs/2507.21502v1)). Treat that as a position, not evidence.

### 15.2 Three-arm evaluation (equal information)

**Tasks.** Each item is one scenario JSON containing evidence fields, solver output and constraints.

- **T1 Disruption brief:** what happened, the exposure, the recommended action, confidence.
- **T2 Explain the optimisation:** why container K3 was diverted, and which constraint binds.
- **T3 Exception triage:** rank about 20 SKU/container exceptions and justify the top 5.

**Arms.**

| Arm | Description | Runs per item |
|---|---|---|
| A. Template | Deterministic Jinja-style template filled from the same JSON | 1 |
| B. Grounded LLM | LLM given only the JSON; no web; every sentence must cite field paths | 5 (consistency) |
| C. LLM + deterministic check | Arm B output passed through a validator that repairs or rejects; falls back to the template | 5 |

**Items.** About 40–80 scenarios: baseline, Red Sea, Hormuz, a port-capacity shock, a **missing-data** variant and a **contradictory-data** variant. 15–20% of items should trigger abstention.

**Metrics.**

| Metric | Measurement |
|---|---|
| Decision quality | Matches the solver-optimal or rule-correct action; cost regret re-evaluated by the solver |
| Feasibility / constraint violations | Re-run any numeric suggestion through the feasibility check |
| Unsupported claims | Atomic claims each cite a `field_path` whose value matches (automatic check, plus ~20% human spot-check) |
| Numeric fidelity | Share of numbers equal to source values within the rounding rule |
| Appropriate abstention | Precision/recall of `insufficient_evidence` on flawed items; false-abstention rate on complete items |
| Consistency | Action agreement across 5 runs; Kendall τ of top-5 rankings |
| Explanation quality | Blind rubric (1–4): correctness, binding constraints, actionability, clarity, calibrated uncertainty. At least 2 human raters with inter-rater agreement; an LLM judge is a secondary signal only |
| Cost / latency | Tokens × price; wall-clock time (template ≈ 0) |
| Schema validity | First-pass JSON Schema pass rate |

**Pre-stated decision rule [REC].** The LLM "earns its place" only if it **beats the template on the explanation rubric and is non-inferior** on decision quality, unsupported claims (for example ≤ 2%), constraint violations (0 after the check) and abstention recall. Otherwise the finding is **"templates are sufficient; the LLM adds prose only"**. That is a valid, publishable result.

**Human testing caveat.** No claim of planner productivity improvement may be made without real human testing (brief Section 16). The human raters are evaluating text quality, not productivity.

### 15.3 Grounding and validation pattern

```
evidence.json  (facts with source, as_of, provenance tag; solver results; rules fired)
      |
      v
LLM (system prompt: no outside knowledge; cite field paths; action from enum only)
      |
      v
validator: schema -> every cite resolves -> every number matches a cited value
           -> action in solver/rule enum -> stale/null check (abstain)
      |  reject (max 2 retries)
      v
fallback: template text      log: rejection rate (itself a metric)
```

The output schema is `{status: ok | insufficient_evidence, headline, claims: [{text, cites[]}], recommended_action: {id ∈ enum}, confidence: low | med | high, caveats[]}`. **The action must come from an enum produced by the solver or the rules**, so the LLM cannot invent actions, capacities or prices.

### 15.4 Secure architecture

**[REC] Precompute offline and ship static JSON.** Briefs are generated on your Mac, with the API key in a git-ignored `.env`. They are validated and written to `docs/data/briefs/*.json` along with model ID, prompt hash, evidence hash, temperature and timestamp. The site shows each brief beside its template version, labelled "AI-generated; validated against evidence; see citations". This gives zero key exposure, zero runtime cost, and full reproducibility. A serverless proxy (for example a Cloudflare Worker with an allow-list) is possible but **not recommended for v1**; its features were not verified. **Never put keys in frontend code.** Add a CI secret scan, reusing GNM's `test_public_scan.py` pattern.

### 15.5 Contribution to *The Decision Gap*

The transferable assets are the evidence-JSON schema, the claim-citation validator, the rubric, the abstention test design, and measured evidence of **when** GenAI adds value beyond templates, null results included. Each prior project can be re-scored on three common measures: time to a defensible decision, unsupported-claim rate, and override rate. Note that **no peer-reviewed study measuring LLM hallucination rates in supply-chain decision briefs was found** in this research. Present the evaluation design as original work, not as a replication.

---

## 16. Port Signal design and visual research

### 16.1 Contrast: what the approved palette can and cannot do

The values below were computed with the WCAG 2.x relative-luminance formula. The thresholds are 4.5:1 for normal text, 3:1 for large text, and 3:1 for non-text and graphical parts that are needed to understand content, such as lines in a graph and focus indicators ([W3C Understanding 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)).

| Pair (foreground / background) | Ratio | Normal text | Large text | Non-text |
|---|---|---|---|---|
| Graphite / Porcelain | 17.13 | Pass (AAA) | Pass | Pass |
| Graphite / Concrete | 15.30 | Pass (AAA) | Pass | Pass |
| Graphite / Steel | 8.38 | Pass (AAA) | Pass | Pass |
| White / Burnt Signal | 6.72 | Pass | Pass | Pass |
| Burnt Signal / Concrete | 6.00 | Pass | Pass | Pass |
| Orange / Graphite (either way) | 5.49 | Pass | Pass | Pass |
| Steel / Burnt Signal | 3.29 | Fail | Pass | Pass |
| White on Orange | 3.12 | **Fail** | Pass | Pass |
| **Orange / Concrete** | **2.79** | **Fail** | **Fail** | **Fail** |
| Graphite / Burnt Signal | 2.55 | Fail | Fail | Fail |
| Orange / Burnt Signal | 2.15 | Fail | Fail | Fail |
| Steel / Porcelain | 2.04 | Fail | Fail | Fail |
| Steel / Concrete | 1.83 | Fail | Fail | Fail |
| Orange / Steel | 1.53 | Fail | Fail | Fail |
| Concrete / Porcelain | 1.12 | Fail | Fail | Fail |

**Usage rules [REC]**

1. **International Orange is a fill and signal colour, never text on light surfaces.** It fails at 2.79:1 on Concrete.
2. **Burnt Signal (#A8320B) is the text-safe orange.** Use it for links and emphasis on light surfaces (6.00:1), always with an underline.
3. **Orange buttons carry Graphite labels (5.49:1)**, not white (3.12:1, large text only). White on Burnt Signal (6.72:1) is used for pressed and active states.
4. **Never put Graphite on Burnt Signal** (2.55:1).
5. **Harbour Steel** is the secondary text colour on Graphite (8.38:1). On light grounds it may appear only as a fill with Graphite text, never as a line or text colour.
6. **Concrete and Porcelain are too close (1.12:1)** to mark a boundary. Interactive panels need a 1px Graphite hairline.
7. **Orange chart marks on Concrete fail 1.4.11.** Direct-label the orange series (the "conveyed another way" clause), outline it in Graphite or Burnt, or use Burnt for thin lines.
8. **Focus indicator.** A 2px Graphite outline with 2px offset on light surfaces; a 2px Orange outline on Graphite (5.49:1).

### 16.2 Status colours, kept separate from brand orange

The research team's first candidate set (magenta + teal) **collapsed under deuteranopia** (ΔE76 = 4.9) and was rejected. The recommended set below is separated by lightness, always pairs colour with a glyph, and **never uses orange hue**. This follows Datawrapper's advice to vary lightness, treat blue as the safest hue, and add a second visual variable ([Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)).

| Status | Hex | On Concrete | Label | Glyph |
|---|---|---|---|---|
| Normal | #5E7686 deep steel | 4.25 (UI pass) | Graphite text beside it | ● |
| Watch | #E8B931 signal yellow | 1.64 (fill only, Graphite edge) | Graphite text on it (9.31) | ▲ |
| Disrupted | #7A1F5C port plum | 8.61 | White on it (9.64) | ■ / ✕ |
| Recovered | #1F6FB2 harbour blue | 4.72 | White on it (5.28) | ✓ |

The lowest pairwise ΔE76, including Orange, Burnt and Graphite, is ~14 under any simulated colour-vision deficiency: Watch–Orange (deutan) and Normal–Recovered (tritan). Mitigations: keep Orange out of status meaning entirely, and always add a glyph and a word. **[UNVERIFIED]** The simulation used Machado et al. matrices from memory, and CIE76 is crude. Validate with a simulator and with real colour-blind reviewers before release.

### 16.3 Provenance is encoded by pattern, never by colour

| Provenance | Lines | Areas/bars | Badge (mono caps, 11–12px) |
|---|---|---|---|
| REAL | solid 2px | solid fill | `REAL`: Graphite fill, white text |
| DERIVED | solid 2px | solid + fine 45° hatch | `DERIVED`: Graphite outline |
| ASSUMED | dotted 2px | outline only, dotted | `ASSUMED`: dotted outline |
| SIMULATED | dashed 2px (6–4) | cross-hatch at 40% ink | `SIM`: dashed border, plus a panel-level "SIMULATED" ribbon |

Rules: any chart with a SIMULATED mark carries a persistent panel label ("Simulated scenario — not observed data"). Shared axes get an "observed | modelled" divider. Every hatched shape keeps a solid 1px Graphite outline so that its edge passes 3:1.

### 16.4 Typography, including a decision you must make

The approved stack is Barlow Condensed, DM Sans and IBM Plex Mono. All three are licensed under SIL OFL 1.1 ([GitHub jpt/Barlow](https://github.com/jpt/Barlow); [Fontsource DM Sans](https://fontsource.org/fonts/dm-sans/about); [Wikipedia: IBM Plex](https://en.wikipedia.org/wiki/IBM_Plex)). Barlow draws on California's public highway visual style, which suits the infrastructure theme. Its variable font is "experimental", so prefer static weights. DM Sans has variable wght (100–1000) and **opsz (9–40)** axes. Its unsubset variable TTF is 235 KB ([Fontsource](https://fontsource.org/fonts/dm-sans/about)).

**Overlap flag (DESIGN DECISION REQUIRING APPROVAL).** *Grounded No More* already self-hosts **IBM Plex Mono** as its data font (latin subsets ~14.8–15.7 KB per weight). It pairs it with Space Grotesk and Inter on a dark midnight/teal palette ([grounded-no-more repo](https://github.com/akashgajjar07-hue/grounded-no-more)). The brief says the new site "must not resemble" GNM. The palette, display and body faces are already completely different, so the risk is modest, but the data font is the face recruiters see in every KPI. Three options:

| Option | Pros | Cons |
|---|---|---|
| Keep IBM Plex Mono (as approved) | Excellent ID legibility (distinct 0/O, 1/l/I); proven loading budget | Visible continuity with GNM's data typography |
| **[REC] Swap to an alternative mono**, e.g. **JetBrains Mono**, **Space Mono** or **DM Mono** | Breaks the visual link; DM Mono would pair naturally with DM Sans | **Not researched in this session**: licences, glyph coverage and subset sizes are **[UNVERIFIED]**; Space Mono has a strong personality that may fight Barlow |
| Use DM Sans tabular numerals for KPIs, and a mono only for container IDs | Fewer font files; more editorial feel | Loses the "manifest" texture for tables |

**Recommendation (pending approval):** evaluate **DM Mono** first, for family harmony with DM Sans, with JetBrains Mono as fallback. Verify licence and subset size before deciding.

**Type scale (from the design research).**

| Token | Font | Size | Use |
|---|---|---|---|
| display-xl | Barlow Cond 700 | clamp(3.5rem, 7vw, 6rem) | Landing statement |
| display-l | Barlow Cond 700 | clamp(2.5rem, 4.5vw, 4rem) | Chapter titles |
| display-m | Barlow Cond 600 | 36 / 28 px | Section heads |
| h3 | DM Sans 600 | 24 / 20 px | Panel titles |
| kicker | Barlow Cond 600 caps +0.06em | 14 px | "03 — DOMINO" |
| body-l / body | DM Sans 400 | 20 px / 17–16 px | Lead / running text (60–72ch) |
| label / caption | DM Sans 500 / 400 | 14 / 13 px | Nav, chart labels / sources |
| data-l / data | Mono 500 / 400 | 32 / 14 px | KPI figures / IDs, tables |
| badge | Mono 500 caps | 11–12 px | Provenance badges |

Barlow Condensed is for display only (≥ 28px); all-caps only for kickers of 4 words or fewer. Use `font-variant-numeric: tabular-nums` on numerals in tables. **Loading:** self-hosted woff2 Latin subsets; Barlow 600 + 700 static; DM Sans as one variable file; mono 400 + 500; `font-display: swap`; preload only the two critical files. **Real subset sizes were not measured.** Run `pyftsubset` and record the KB before fixing the performance budget.

### 16.5 Reference principles worth adapting

| Source | Principle | Port Signal adaptation |
|---|---|---|
| The Pudding ([responsive scrollytelling](https://pudding.cool/process/responsive-scrollytelling/)) | Scroll only when transitions are "truly meaningful"; avoid steppers that override scrolling; don't use `vh`; replace hover with fixed annotations on mobile; "short and sweet" | No scroll-jacking; Domino uses buttons plus an optional scroll |
| Isotype ([Wikipedia](https://en.wikipedia.org/wiki/Isotype_(picture_language))) | More units means more same-sized pictograms, never bigger icons | TEU diverted shown as rows of identical container glyphs (1 glyph = N TEU, stated) |
| Kinneir & Calvert *Transport* ([Wikipedia](https://en.wikipedia.org/wiki/Transport_(typeface))) | Legibility tested on real roads; weight matched to panel polarity | Chapter markers behave like route signs; heavier type on light, lighter on dark |
| Datawrapper ([colour-blindness guide](https://www.datawrapper.de/blog/colorblindness-part2)) | Colour only the key values; direct labels instead of legends | One corridor in Orange, everything else Graphite/Steel |
| Washington Post *Ever Given* explainer ([via FlowingData](https://flowingdata.com/?p=63984)) | Explaining a physical event with a model scene (technique specifics **not verified**) | Isometric cutaways explain by removal |
| Red Sea coverage: [Bloomberg](https://www.bloomberg.com/news/articles/2023-12-19/red-sea-shipping-chaos-in-numbers-as-yemen-houthis-menace-trade), [ACLED map](https://acleddata.com/platform/interactive-map-red-sea-attacks), [Axios](https://www.axios.com/2023/12/20/map-houthi-shipping-vessel-attacks-red-sea) | Event maps paired with numbers | Observatory pairs map and small multiples |

Reuters Graphics, FT visual journalism, National Geographic, Awwwards and Aicher/DB/SBB were **not fetched**. Treat them as lineage only. No colour-psychology claims are made.

### 16.6 Corrections to the draft design copy

The design research proposed the hero line "ONE STRAIT CLOSED. 6,000 EXTRA NAUTICAL MILES." and a Suez-vs-Cape hero map. **Both are wrong for the recommended Hormuz case.** Hormuz has no sea detour, and the Cape detour applies to Europe→UAE (+4,783 nm to Jebel Ali). **[REC]** Use a statement built on documented facts instead, for example: *"One strait closed. Every box came ashore on the wrong coast."* Pair it with a map showing Asia→Khor Fakkan/Fujairah by sea and a bonded road/rail leg to KEZAD. Option 4 in the design notes ("a 30-km chokepoint") relies on an unverified width figure. Do not use it until it is sourced.

---

## 17. Desktop and mobile experience concepts

### 17.1 Navigation structure

```
00 Story   01 Observatory   02 Domino   03 Response Lab   04 Method    [Sources]
           ^^^^^^^^^^^^^ 4px Orange underline + weight 600 + aria-current
```

The chapter bar is a horizontal strip, 56px tall, sticky, on Concrete, with a 1px Graphite rule. Labels are DM Sans 500 at 14px with a mono number prefix. Touch targets are at least 44×44px. On mobile the bar becomes a row of horizontally scrollable chips with a visible "→" cue. A gradient fade is not used, because brand rules forbid gradients. Each workspace has one `h1`. `scroll-padding-top: 72px` stops the sticky bar hiding the focused element.

### 17.2 Concept (a): industrial editorial landing, for Story and Method

```
DESKTOP 1440 ─ 12-col asymmetric (7/5, then 4/8)
+-----------------------------------------------------------------------------+
| chapter bar                                                                 |
+---------------------------------------------+-------------------------------+
| 00 — THE 60-SECOND STORY (kicker)           | [isometric hero: feeder ship  |
| ONE STRAIT CLOSED.                          |  at an east-coast berth,      |
| EVERY BOX CAME ASHORE ON THE WRONG COAST.   |  trucks queued; ship in       |
| Lead paragraph, 60ch .................      |  Orange, rest Concrete/Steel] |
| [Read the 2-min case ->]  [Skip to model]   |                               |
+--------------+------------------------------+-------------------------------+
| FACT STRIP   | 3 mono figures + REAL/DERIVED badges + source lines          |
+--------------+---------------------------------------------------------------+
| Full-bleed map: Asia -> Khor Fakkan/Fujairah (sea), bonded road/rail -> KEZAD |
+-----------------------------------------------------------------------------+
```

```
MOBILE 390
+-------------------------+
| AGAINST THE CURRENT     |
| 00 01 02 03 04  ->      |
| KICKER                  |
| ONE STRAIT CLOSED.      |
| lead (3 lines)          |
| [hero crop]             |
| fact 1   [REAL]         |
| fact 2   [DERIVED]      |
| fact 3   [REAL]         |
| static labelled map     |
| [Read the case ->]      |
+-------------------------+
```

Nothing on this page requires interaction to understand it. CTA buttons are Graphite text on an Orange fill.

### 17.3 Concept (b): map-led research, for the Observatory

```
DESKTOP
+-----------------------------------------------------+-----------------------+
| LARGE FLAT MAP (8 col): chokepoints as status        | CORRIDOR: HORMUZ      |
| glyphs (● ▲ ■ ✓); selected corridor Orange;          | ■ DISRUPTED           |
| UAE ports: Gulf-side vs east-coast labelled          | weekly transits spark |
|                                                      | z-score + alert date  |
| [◀ ▮▮▮▮▮▮▮▯▯ ▶  week stepper, native range input]    | [REAL] PortWatch,     |
|                                                      | as of 2026-10-11      |
+-----------------------------------------------------+-----------------------+
| SMALL MULTIPLES: 6 chokepoints x weekly transits, shared y, Orange = selected |
| DETECTION SCORECARD: Red Sea holdout lead time | false alarms/yr | [table]   |
| UAE PORT-CALL PANEL (calls, not TEU) | CORRIDOR STATUS TABLE                 |
+-----------------------------------------------------------------------------+
```

```
MOBILE
+-------------------------+
| Corridor <select> v     |
| fixed-extent map        |
| status + sparkline      |
| week stepper ◀ ▶ (44px) |
| small multiples 2x3     |
| [View as table]         |
+-------------------------+
```

Interactions: corridors can be selected from the map glyph or from a `<select>`, which gives an equivalent control. The time scrubber is a native range input with ◀ ▶ buttons, as an alternative to dragging. There is no hover-only information. The freshness of the data, including the PortWatch lag, is always visible.

### 17.4 Concept (c): spatial isometric cutaway, for the Domino ledger

```
DESKTOP
+-----------------------------------------------------------------------------+
| STAGE RAIL  1-2-3-4-5-6 ··· 7 - - 8 - - 9 - - 10                            |
|             solid = REAL/DERIVED · dotted = ASSUMED · dashed = SIMULATED    |
+-----------------------------------------------+-----------------------------+
| ISOMETRIC STRIP (left -> right):              | STAGE 7: INLAND HAUL        |
| strait - feeder ship - east-coast berth -     | 3 truck slots  [ASSUMED]    |
| truck/rail - KEZAD DC - customer              | inputs (mono table)         |
| current stage Orange; past stages status      | formula, live numbers       |
| colours; SIM stages wireframe (Steel)         | [Open assumptions >]        |
|                                               | ◀ Prev     Next ▶           |
+-----------------------------------------------+-----------------------------+
| DELAY & COST LEDGER: planned vs modelled days per stage; cumulative AED     |
+-----------------------------------------------------------------------------+
```

```
MOBILE
+-------------------------+
| Stage 7 of 10   ◀ ▶     |
| iso vignette (1 stage)  |
| value + badge           |
| inputs table            |
| [Assumptions >]         |
| cumulative ledger bar   |
+-------------------------+
```

### 17.5 Response Lab: editorial grid plus analytical charts

```
DESKTOP
+---------------------------------------+-------------------------------------+
| POLICY LADDER (P0..P6) as a slope     | FRONTIER: mean cost (x) vs CVaR95   |
| chart: mean cost vs P2, paired CI     | (y); shapes per policy family;      |
| bars; "beats P2 in x% of scenarios"   | selected = Orange fill, Graphite    |
|                                       | outline; SIM points dashed          |
+---------------------------------------+-------------------------------------+
| TRUCK-SLOT VALUE: 1..5 slots, step chart | STRESS TESTS: 3-4 columns, table  |
+-----------------------------------------------------------------------------+
| MANIFEST: ID | SKU | option | ETA plan | ETA modelled | Δ days | status | prov|
+-----------------------------------------------------------------------------+
```

### 17.6 Recommended composition per workspace

| Workspace | Concept | Why |
|---|---|---|
| Story | (a) | Statement, three facts, one map; no interaction needed |
| Observatory | (b) | Spatial and temporal; meets Pudding's "spatial movement" test |
| Domino | (c) | The physical chain is the story |
| Response Lab | (a) grid + charts | Analytical comparison is chart-led |
| Method | (a), text-led | Credibility comes from readable prose and tables |

### 17.7 Audience paths

| Audience | Path | Ends with |
|---|---|---|
| Recruiter (30 s) | Story only: headline, map, three badged facts, one sentence on what the model does | "2-minute case" / "CV" buttons |
| Hiring manager (2 min) | Story → Observatory (Hormuz pre-selected) → Follow one box → one Response Lab slope chart | "What this shows about how I work" (3 points) |
| Specialist (deep) | Observatory tables → Domino ledger with assumption drawer → frontier and stress tests → Method → repository | Same "what's real, what's modelled" card |

**Personal contribution statement [REC].** Separate what you did from what AI did: "Research, problem framing, policy design, assumption choices and conclusions are mine. Code was developed with AI assistance and verified by tests and hand calculation." GNM already uses similar wording ("built by Akash Gajjar with AI-assisted development"). Keep it.

---

## 18. Original illustration and interaction specifications

### 18.1 Signature interaction: the Domino ledger with a "Follow one box" mode

**[REC]** Keep the Domino Effect as a **ledger, not a toy**. Each domino is a row showing a value, a provenance badge, inputs, a formula and a source, and the physical scene illustrates it. The design research also proposed **"Follow one box"**: one clearly fictional container (for example `ATCU 000000-0`) travels through the stages, accumulating days late and cost added. Ship both, with **Follow one box as the default narrative mode** and the ledger as the analytical view.

The design notes listed the stages for a **Red Sea** chain (Cape detour, extra vessels). For the recommended **Hormuz** case the chain has to be re-specified, because there is no sea detour. The table below is the re-specification. **[REC]**; provenance classes are expected, not yet confirmed.

| # | Stage | Scene element | Provenance | Inspectable intermediate |
|---|---|---|---|---|
| 1 | Chokepoint disruption | Strait with Orange hazard bar | REAL | PortWatch weekly transits, z-score, alert date |
| 2 | Carrier response | Ship halted; advisory card | REAL | Carrier advisory (POD changed to east-coast / "via Fujairah"), Emergency Freight rate |
| 3 | East-coast port pressure | Berth queue at Khor Fakkan/Fujairah | REAL (qualitative) / DERIVED | Port calls (not TEU); ships waiting snapshot; ">10 days" delay report |
| 4 | Importer option set | Fork: WAIT / COD / AIR | REAL rules + ASSUMED costs | COD feasibility checklist; cost build-up |
| 5 | Inland capacity | Truck/rail wagons | ASSUMED (anchored) | Slot cap; shadow value of a slot |
| 6 | Customs and bonded transit | Seal on container | REAL rules / ASSUMED time | Bonded regime status; document flags |
| 7 | Arrival uncertainty | Calendar blocks | ASSUMED distribution | Arrival-week distribution per option |
| 8 | DC inventory | Warehouse racks emptying | SIMULATED | Days of cover, TTS per SKU |
| 9 | Customer fulfilment | Store shelf | SIMULATED | Fill rate, backlog |
| 10 | Recommended response and trade-offs | Frontier vignette | SIMULATED | P2 vs P5/P6, paired CI, CVaR |

**Marking rules.**

- The rail node style switches from solid to dashed at the first SIMULATED stage. This is the "hero moment" where observed turns into modelled.
- From that stage onwards, isometric scenes are drawn as wireframes in Steel outline.
- A persistent label reads "From here on: modelled scenario."
- Each stage has an **assumption drawer** listing value, unit, range, rationale and source (or "analyst judgement"), with an editable control. Changes recompute downstream stages and highlight the changed numbers. The highlight is static when reduced motion is set.
- A **"Show the maths"** toggle shows the formula with live numbers in mono.
- Each stage has a URL hash (`#stage-7`) so it can be deep-linked.

### 18.2 Isometric illustration specification

- **Projection:** choose either true isometric (30°) or 2:1 pixel isometric (~26.57°). Never mix them.
- **Strokes:** at 1× they are 1.5px silhouette, 1px internal, 0.75px detail, all in Graphite. No coloured outlines.
- **Faces:** top Porcelain, left Concrete, right Steel. Light comes from the top left. **No gradients.**
- **Accent:** only the subject is Orange, for example the diverted feeder or the scarce truck. Status colours are used only on status-bearing elements.
- **Simulated stages:** outline only, in Steel.
- **Scale:** keep relative scale honest, or caption the scene "not to scale". Show counts by Isotype repetition.
- **Originality:** draw every asset from scratch. No tracing. No real logos, liveries or terminal layouts that would imply affiliation.
- **Accessibility:** `role="img"` with an `aria-label` that describes the relationship, not the drawing.

| Illustration | Relationship it must explain |
|---|---|
| Ship at strait | Narrow chokepoint ↔ dependence of Gulf-side ports |
| Feeder at east-coast berth with queue | Diversion ↔ berth congestion transfer |
| Container yard stacks | Dwell ↔ yard density (labelled ASSUMED) |
| Trucks and rail wagons | Inland capacity as the binding constraint |
| Customs seal | Bonded transit rules |
| Warehouse cutaway | Days of cover ↔ replenishment timing |
| Store shelf | Customer-visible outcome |

### 18.3 Components

- **Evidence chip:** `[REAL · UNCTAD 2026]` in 12px mono with a 1px border in the provenance style. Click or Enter opens the source, date, URL and exact figure.
- **Assumption drawer:** a 400px right panel on desktop and a full sheet on mobile. It uses `role="dialog"`, traps focus, closes on Esc, and has a "Reset to default" button and a "Changed assumptions (n)" chip.
- **Manifest row:** `ID | SKU | Option | ETA planned | ETA modelled | Δ days | Status | Provenance`. Status is shown as a glyph plus a word, and Δ is right-aligned with tabular numerals.
- **KPI strip (anti-dashboard):** a large mono number, a DM Sans clause, then a badge and source. No more than 3–4 items, separated by hairlines. No tiles, icons or red/green arrows.
- **Charts:**
  - Small multiples on shared axes.
  - Slope charts with direct labels.
  - A frontier scatter with at most four shapes. The efficient frontier is a solid Graphite line, simulated points are dashed outlines, and the selected point is an Orange fill with a Graphite outline.
  - A delay ledger shaped like a Gantt chart. The planned bar is an outline, the modelled bar is cross-hatched, and an "observed | modelled" line separates them.
  - Every chart is a `<figure>` with a `<figcaption>` (title plus takeaway), a source line, a "View data table" option and a CSV download.

### 18.4 Motion, states and accessibility

**Motion.**

- Use motion only to show causation or a change of state.
- Durations: 150–250ms for UI, ≤ 400ms for scene transitions, with ease-out.
- No parallax, autoplay or scroll-jacking.
- When `prefers-reduced-motion` is set, all changes are instant and count-ups are disabled.

**States.**

- **Loading:** skeleton blocks plus a typeset status line with `aria-live="polite"`. No spinners over maps, no shimmer.
- **Empty:** explain why and what is real, for example "source reports zero, not missing".
- **Missing data:** shown as a gap with a "NO DATA" label, never interpolated.
- **Stale data:** a "data as of" badge appears whenever the source is more than N days old. This is essential given the PortWatch lag.
- **Error:** a plain sentence, a retry button and a static fallback figure.

**WCAG 2.2 AA checklist.**

- Text contrast meets 4.5:1.
- Non-text elements meet 3:1, or carry labels.
- Nothing is signalled by colour alone.
- Focus is visible and not obscured by sticky elements.
- Targets are at least 24×24px, aiming for 44px on touch ([W3C 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)).
- Dragging has button alternatives.
- The map has keyboard alternatives.
- Every chart has a data table, and every illustration has alt text.
- Reduced motion is honoured.
- Layout reflows at 320px and works at 200% zoom.
- Dialog focus is managed.

The criteria for 2.4.11 and 2.5.7 are named from knowledge of WCAG 2.2; their Understanding pages were not fetched.

---

## 19. Proposed technical architecture

### 19.1 What your existing repositories already demonstrate

The repositories were cloned on 27 November 2026 and read statically. None of their code was run, and live sites were checked without JavaScript.

| Repo | Already demonstrated | Visual language |
|---|---|---|
| [retail-floor-to-planning-desk](https://github.com/akashgajjar07-hue/retail-floor-to-planning-desk) ([live](https://akashgajjar07-hue.github.io/retail-floor-to-planning-desk/)) | Seeded synthetic retailer; safety stock with lead-time variance; ABC/XYZ; DuckDB SQL (7 files); Excel ROP calculator; planted-problem validation | Light theme, blue/green, system fonts |
| [forecast-vs-instinct](https://github.com/akashgajjar07-hue/forecast-vs-instinct) ([live](https://akashgajjar07-hue.github.io/forecast-vs-instinct/)) | Real Kaggle Favorita data; LightGBM vs Holt-Winters (holdout WAPE 12.57% vs 17.23%); prediction intervals; Trust Index; CI with JSON contract | Deep navy, mint/amber/pink; Unbounded + Montserrat (Google-hosted) |
| [grounded-no-more](https://github.com/akashgajjar07-hue/grounded-no-more) ([live](https://akashgajjar07-hue.github.io/grounded-no-more/)) | DES, METRIC-style models, **greedy** marginal allocation, Monte Carlo with CRN, REAL/DERIVED/ASSUMED/SIMULATED tags, d3-geo hub map, ~60 pytest files, Playwright | Dark mission control, teal/copper; Space Grotesk, Inter, **IBM Plex Mono** (self-hosted) |

**Not yet demonstrated anywhere:**

- LP/MIP solvers (no PuLP, HiGHS, OR-Tools or NetworkX in any requirements file);
- recurring real public data ingestion;
- change-point detection;
- real sea-route geometry;
- a vector-tile basemap;
- any LLM use (a grep for `openai|anthropic|LLM|gpt-` found nothing).

These are this project's new capabilities. **Do not repeat as headline:** inventory simulation, safety stock, LightGBM, Monte Carlo with CRN, greedy allocation, hub-and-spoke arcs from AUH with a radar pulse, dark mission control, or accept/monitor/review triage.

### 19.2 Recommended stack

```
OFFLINE (MacBook Air M4, Python 3.12 via uv + uv.lock)
  fetch_portwatch.py --> data/raw/ (sha256 manifest, fetch date; gitignored)
          |
  DuckDB (+spatial)  --> data/clean/*.parquet (zstd)  --> SQL views (published .sql)
          |
  detect.py (robust z, ruptures)   routes.py (searoute, cached GeoJSON)
  inland.py (OSM distances, NetworkX)   case.py (PuLP + HiGHS; Monte Carlo)
  briefs.py (LLM offline, validator, template)   export.py (jsonschema)
          |
          v
  docs/data/*.json (<= ~300-500 KB each, total < 10-20 MB) + GeoJSON + PMTiles
ONLINE (GitHub Pages, static)
  vanilla ES modules + D3 (charts) + MapLibre GL + pmtiles protocol, all vendored
```

| Layer | Choice | Reason (alternatives rejected) |
|---|---|---|
| Environment | `uv`, Python 3.12, committed lock | Local and CI match; conda not needed (verify GDAL wheels on first install) |
| Storage/query | DuckDB over zstd Parquet; pandas for small frames | Polars adds a second dialect for little gain at this scale |
| Geo | DuckDB spatial (`INSTALL spatial; LOAD spatial;`; not autoloadable) ([DuckDB docs](https://duckdb.org/docs/2.0/core_extensions/spatial/overview.html)); GeoPandas only for simplification/GeoJSON | Keeps GDAL dependency pain in one place |
| Routing | `searoute` (Apache-2.0) + NetworkX for the inland graph | Visualisation only; cache every result |
| Optimisation | PuLP 2.9.0 → HiGHS (`highspy`, MIT) | No licence server; OR-Tools unnecessary |
| Change points | `ruptures` (BSD-2) | Report penalty sensitivity |
| Frontend | Vanilla ES modules + D3 + MapLibre GL JS | Svelte/Vite only if more than ~6 views share state; React is overkill |
| Basemap | Self-hosted, region-clipped PMTiles (Protomaps, BSD/ODbL) ([Protomaps docs](https://docs.protomaps.com/pmtiles/maplibre)); fallback: Natural Earth GeoJSON as a vector source | No API keys or third-party tiles; extract size **unverified** (measure) |
| In-browser SQL | **Skip DuckDB-WASM by default** | GitHub Pages cannot set COOP/COEP, so only the single-threaded bundle runs ([DuckDB WASM docs](https://duckdb.org/docs/2.0/clients/wasm/instantiation.html)); optional lazy "SQL explorer" tab as a stretch goal |
| Hosting | GitHub Pages via Actions | Site ≤ 1 GB, ~100 GB/month soft bandwidth, 10-minute deploy timeout ([GitHub Docs](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)) |

### 19.3 Resource limits for a fanless 16 GB machine

**[REC]**

- **DuckDB:** `SET memory_limit='4GB'; SET threads=4;` plus a `temp_directory`.
- **Workers:** cap joblib at **4 workers**, and set `OMP_NUM_THREADS=4`.
- **Long runs:** sweep scenarios in resumable chunks, writing Parquet per chunk.
- **Disk:** keep raw and processed data under **5–10 GB**. Never pull raw global AIS. For scale, the UAE PortWatch subset is ~40k rows.
- **Thermals:** fanless laptops throttle under sustained all-core load. This is a general property, not measured here. Run in short bursts and cache aggressively.
- **Fonts:** self-host woff2 subsets, with OFL texts and a `THIRD_PARTY_LICENSES.md` (as GNM does).
- **Geometry:** simplify to 1–5 km tolerance and quantise coordinates to 4–5 decimals.
- **Images:** WebP/AVIF.

### 19.4 Testing and CI

- **pytest:** pipeline invariants (MIP feasibility, sign of shadow values, monotonic route length under restrictions, JSON schema validation), a leakage test (trailing windows only), and a hand-check test asserting P0 = 202,220 and P4 = 50,644.
- **Playwright (Chromium only):** smoke test of each view, map `idle`, numbers in the UI reconciling with the JSON, keyboard navigation, zero console errors; axe-core if time allows.
- **CI workflow:** `uv sync --frozen`, then fast tests, then Playwright against `python -m http.server`, then `upload-pages-artifact` and `deploy-pages`.
- **Data refresh:** manual and offline. **Never fetch live data in CI** unless the source licence permits it.
- **Secrets:** run a secret scan in CI.

### 19.5 Effort estimate (high uncertainty)

| Work package | Hours |
|---|---|
| Data sourcing and licence checks | 15–30 |
| Ingest, clean, DuckDB SQL | 10–20 |
| Routing and network | 10–20 |
| MIP and scenarios | 12–25 |
| Change points / detection | 5–10 |
| LLM brief generation and evaluation harness | 15–30 |
| Frontend (map + 4–6 views) | 25–45 |
| Tests/CI | 8–15 |
| Docs/deck | 8–15 |
| **Total** | **~110–210** |

The architecture research also gave a shorter headline range of 90–160 hours. The table above is more detailed and is the one to use. An MVP (3 views, small-N LLM evaluation) is ~60–110 hours. **The largest risk is data access and licensing, not code.** Excel/Power BI deliverables and the practitioner conversations are **not included** in these hours.

---

## 20. Phased implementation roadmap

Each phase ends at a **gate**. Do not start the next phase until the gate is met.

| Phase | Content | Gate (exit condition) | Est. hours |
|---|---|---|---|
| **0. Preconditions** | Re-test PortWatch, OSM/Geofabrik, Comtrade and CPPI from your Mac; read the PortWatch terms; explain the ~7-week lag; freeze the source snapshot (`sources.csv`); write `preregistration.yaml` (thresholds, P2 rule, penalties, seeds, acceptance criteria); approve the typography decision; send practitioner questions | All six minimum conditions (decision register) met | 10–20 |
| **1. Evidence layer** | PortWatch ingest → weekly Parquet; robust z detection; ruptures labelling; Red Sea holdout scorecard; UAE port-call panel; searoute route cache | Holdout scored once, against the pre-registered rule; results committed | 25–45 |
| **2. Decision model** | Extend the worked case: 15–30 containers, 6–10 SKUs, one follow-on PO, COD refusal; P0–P6 (+P2b); stress tests (4); per-SKU fill; Excel replica | Hand-checks pass; acceptance criteria (i)–(iv) evaluated and reported, pass or fail | 25–45 |
| **3. AI evaluation** | Evidence schema; template arm; LLM arms B and C; 40–80 items; human rubric (2 raters) | Pre-stated decision rule applied; finding written up even if null | 15–30 |
| **4. Frontend** | Story, Observatory, Domino/Follow one box, Response Lab, Method; accessibility checks | Playwright and axe pass; numbers reconcile | 25–45 |
| **5. Deliverables** | Memo, Power BI file, deck, video, interview guide, Decision Gap journal entry | Independent review before publishing anything | 10–20 |

Phases 1 and 2 can overlap. Phase 3 depends on Phase 2's outputs.

---

## 21. Testing and validation strategy

### 21.1 Verification versus validation

| Kind | Question | How | Can it be done without practitioners? |
|---|---|---|---|
| Software verification | Does the code do what the maths says? | Unit tests; hand-check test (P0, P4); Excel replica; schema validation | Yes |
| Statistical validation (detection) | Does the rule detect real events out of sample? | Red Sea holdout lead time, false alarms, misses; pre-registered | Yes, on public data |
| Decision-model validation | Is the model a fair representation of an importer's options and costs? | Practitioner review of options, costs, distributions and the P2 rule | **No.** Needs real practitioners |
| Robustness | Do conclusions survive plausible changes? | Sensitivity, stress tests, structural alternatives | Yes |
| AI evaluation | Does the LLM add value safely? | Three-arm study with human raters | Partly (raters needed) |
| UX/accessibility | Can users find and understand it? | Playwright, axe-core, keyboard testing, colour-blind review | Partly |

### 21.2 What the site must say it has not validated

- No real shipment, cost or inventory data was used.
- Option costs and penalties are assumptions.
- The decision model has not been reviewed by a practising planner (until it has).
- PortWatch counts are AIS-derived lower bounds.
- Simulated differences are not savings.

---

## 22. Professional deliverables

The brief lists 17 possible deliverables. They are ranked below by career value **[REC]**, based on the job-requirement frequencies in Section 5. The guiding rule is the brief's own: avoid paperwork whose only purpose is to make the repository look bigger.

| Rank | Deliverable | Career value | Why | Status |
|---|---|---|---|---|
| 1 | Interactive web application (5 chapters) | Very high | The thing recruiters click | Core |
| 2 | **Excel planning workbook** (worked case + Solver version) | Very high | Excel is the most frequently named tool (9/23) | Core |
| 3 | **Two-page decision memo** to an operations manager | Very high | Stakeholder communication appears in most adverts | Core |
| 4 | Power BI dashboard (.pbix + screenshots) | High | 8/23 adverts name Power BI or Tableau | Core |
| 5 | SQL analysis and data model (published `.sql`) | High | SQL is the differentiator (4/23) | Core |
| 6 | Public GitHub repository with README | High | Evidence of process | Core |
| 7 | Methodology + limitations + assumptions registry (one document) | High | Credibility with specialists | Core; merge items 8, 9, 11 |
| 8 | Validation report (holdout, acceptance criteria, AI evaluation) | Medium-high | Shows experimental discipline | Core, short |
| 9 | Guided demo video (≤ 3 min) | Medium-high | Recruiters' 2-minute path | Core |
| 10 | Personal learning and interview guide | Medium (private value high) | Prepares you; not necessarily public | Core (private) |
| 11 | Decision Gap research journal entry | Medium | Feeds the capstone | Core (short) |
| 12 | Data dictionary | Medium | Needed for SQL/Power BI | Merge into the repo docs |
| 13 | Reproducible notebooks | Medium-low | Scripts plus the Excel replica already cover reproducibility | Optional |
| 14 | Executive presentation (8–10 slides) | Medium | Interview aid | Optional |
| 15 | Original design system document | Low-medium | Designers may value it; recruiters will not | Keep as a CSS tokens file only |
| 16 | LinkedIn announcement materials | Medium | Distribution | After independent review; **not published as part of this research** |
| 17 | Separate model card | Low | Duplicates methodology | Merge |

---

## 23. Personal learning and interview preparation plan

### 23.1 Concepts you must personally master

**Maritime and port.**

- TEU/FEU, port call vs throughput, transshipment, blank sailings, roll-over.
- Schedule reliability.
- Why Hormuz has no sea detour, and when Suez vs the Cape matters.

**Freight economics.**

- Spot index vs contract rate.
- Surcharges: emergency and war-risk.
- Change of destination: mechanics and fees.
- Demurrage vs detention, free time, storage-in-transit.
- Empty returns.

**Customs and UAE corridors.**

- Bonded transit, and why the B/L destination matters.
- The Dubai Customs notice regime.
- The Fujairah–ICAD rail service.
- Corridor status (operational vs announced).

**Incoterms.**

- FOB/FCA vs CFR/CIF vs DAP, and who can request a change of destination.

**Inventory exposure.**

- Days of cover, TTS/TTR, backlog vs lost sales.
- Fill rate vs cycle service level.
- Safety stock with lead-time variance, and why the formula breaks under bimodal lead times.

**Optimisation and uncertainty.**

- Formulating the allocation MIP.
- Shadow value of capacity.
- SAA, CVaR, common random numbers.
- In-sample vs out-of-sample.

**Detection.**

- Robust z-score.
- Trailing vs centred windows (leakage).
- Change points as labels.

**AI.**

- Grounding, citation validation, abstention.
- Why the LLM must not formulate the model.

### 23.2 Eight-week study plan (alongside Phase 0–1)

| Week | Topic | Practical exercise |
|---|---|---|
| 1 | Container shipping fundamentals; UNCTAD RMT 2026 overview | One-page summary of the 2026 Hormuz timeline with dated sources |
| 2 | Port operations and KPIs; what PortWatch measures | Pull one month of UAE port calls into Excel; write the "calls ≠ TEU" caveat in your own words |
| 3 | Freight economics, surcharges, D&D, COD | Rebuild the WAIT and KF cost build-ups in Excel from the Maersk advisory |
| 4 | Customs, bonded transit, Incoterms | Explain in 150 words why a CIF importer cannot easily redirect a box |
| 5 | Inventory exposure | Reproduce P0 and P4 by hand in Excel (Section 12) |
| 6 | Optimisation | Solve the allocation with Excel Solver; then read the PuLP version line by line |
| 7 | Uncertainty and risk | Compute CVaR on the 10-number example; explain the 38% "flaw of averages" gap |
| 8 | Detection and SQL | Write DuckDB SQL for weekly aggregation and the robust z; build the Power BI page |

### 23.3 Calculations you must be able to reproduce without help

1. P0 total = 202,220.
2. P4 total = 50,644.
3. WAIT cost = 4,456 (21 × 2 × 25 × 3.6725 + 600).
4. TTS per SKU (1.5 / 2.5 / 1.5 weeks).
5. Robust z = −2.92 for the example.
6. Safety stock 385.8 → 854.8.
7. CVaR80 = 50 in the 10-cost example.
8. Cost per protected service for P3 = AED 3.6.
9. Voyage-day delta = nm ÷ (kn × 24).
10. The marginal value of the third truck slot (~AED 14.5k).

### 23.4 Excel, SQL and Power BI exercises

- **Excel:** the inventory-balance sheet; option cost build-up with named ranges; a data table for truck slots 1–5; Solver with binary variables; a Monte Carlo of 1,000 rows using `RAND()` lookups on the arrival distributions, to see the flaw of averages for yourself.
- **SQL (DuckDB):** a weekly rollup of PortWatch; a same-window prior-year median; MAD via `median(abs(x - med))`; a policy results view joining per-SKU fill.
- **Power BI:** a chokepoint page with a z-score line and alert markers; a policy comparison with paired-difference bars; a per-SKU fill matrix; a provenance column shown as a slicer.

### 23.5 Interview questions and the competency each tests

| Question | Competency tested |
|---|---|
| "Why didn't you show a Suez-vs-Cape detour for Shanghai→Abu Dhabi?" | Geography and route literacy |
| "Who decides the discharge port, and what can an importer actually do?" | Understanding of decision authority |
| "Your optimiser beats fixed routing by AED 137k. Why do you report AED 15k?" | Baseline honesty |
| "What's the difference between a port call and a TEU?" | Data literacy |
| "Why does your deterministic plan look 38% cheaper than it is?" | Uncertainty reasoning |
| "Is fill rate the same as service level?" | Inventory fundamentals |
| "How did you choose the shortage penalties?" | Assumption ownership (answer: invented; how you'd derive them from margin) |
| "What would change under CIF terms?" | Incoterms and commercial awareness |
| "What does the third truck slot being worth AED 14.5k tell a manager?" | Turning analysis into an action |
| "Did the LLM help? How do you know?" | AI judgement, evaluation design |
| "Which numbers on this page are real?" | Provenance discipline |
| "How would you build this in Excel/Power BI at work?" | Transferability to the real job |

### 23.6 Questions to ask real practitioners before finalising the model

These must be put to actual people, such as a forwarder operations manager, an importer's inbound planner or a customs broker. **No practitioner feedback has been obtained or is implied in this report.**

1. **Change of destination in practice:** "In 2026, how often were UAE-bound change-of-destination requests to Khor Fakkan or Fujairah accepted, what did they typically cost, and how long did approval take? Would a planner treat this as a real option or as mostly carrier-imposed?"
2. **Inland capacity:** "What actually limited bonded trucking from the east coast (trucks, gate slots, customs processing, drivers), and how far ahead did you have to book? Was Etihad Rail a practical option for a mid-sized importer?"
3. **Planner's rule of thumb:** "When boxes are stuck, how do you decide which containers get priority? Is it days of cover, customer commitments, cargo value, or something else?" (This is a test of whether the P2 rule is fair.)
4. **Costs and penalties:** "How do you put a cost on a stockout for a distributor — lost margin, customer penalties, lost accounts? Who signs off on air freight?"
5. **Documentation and free time:** "Which documents most often blocked a reroute, and what free time and storage terms did you actually see at UAE ports during the crisis?"

### 23.7 Separating AI-assisted work from your own contribution

**[REC]** Keep a short `CONTRIBUTIONS.md` that separates three kinds of work. First, *your* decisions: problem framing, choice of importer perspective, the P2 rule, assumptions, acceptance criteria, interpretation, and memo conclusions. Second, *AI-assisted* work: code drafting, literature search, design exploration. Third, *verification*: hand-checks, tests, practitioner input. In interviews, be ready to re-derive any number in Section 23.3 without notes.

---

## 24. Decision Gap research journal

This template can be reused across all seven projects. The maritime answers below come from this research.

| Question | Maritime finding (positive and negative) | Evidence |
|---|---|---|
| What information is available? | Free, AIS-derived chokepoint transits and port calls (lagged ~7 weeks when tested); carrier advisories; operator press releases | PortWatch test; Tradlinx/Maersk; AD Ports |
| What important information is missing? | Container-level ETAs, contract rates, COD fees, truck rates, customs times, inventory positions, dark-fleet transits | Sections 7, 12 |
| What can be predicted? | Little, credibly. Closure duration is the key unknown, and its value of information is large ([arXiv 2606.13431](https://arxiv.org/html/2606.13431)) | Devetak et al. |
| What can be diagnosed? | That a chokepoint is abnormal (robust z); which SKUs are exposed (TTS < delay) | Sections 11, 12 |
| Which decisions can be optimised? | Allocation of scarce truck/air capacity across containers and SKUs | Worked case |
| Which recommendations are operationally feasible? | Only importer-owned levers; COD subject to carrier approval, documents and regime continuity | Maersk FAQ; K+N; Al Tamimi |
| Which decisions require human authority? | Risk appetite, air-freight approval, customer prioritisation, carrier negotiation, sign-off on claims | Section 15 |
| Where can AI improve investigation or communication? | Hypothesis: drafting evidence-cited briefs. **To be tested** against a template | Section 15 |
| Where does AI introduce risk? | Invented capacities, prices or actions; poor model formulation (IndustryOR 25–38%) | [ORLM](https://arxiv.org/html/2405.17743v5) |
| What prevents implementation? | Carrier refusal, documentation tied to original destination, temporary customs regimes, truck scarcity, Incoterms (CIF buyers can't redirect) | Sections 4, 6 |
| How should value be measured? | Modelled cost difference vs a competent rule, tail risk (CVaR), per-SKU service. **Never** "savings" | Sections 13, 14 |
| Data visibility vs effective decisions | The 2026 binding constraint was land capacity, not visibility. Knowing a strait is closed does not create truck slots | Sections 1, 4 |
| Where traditional maths was sufficient | A competent rule captured most of the benefit; the optimiser's edge was ~16% in mean, ~0 in tail | Section 12 |

---

## 25. Independent critical review

> **This is an AI-generated critical assessment, written from simulated reviewer perspectives. It is not professional validation, and no practitioner was consulted.** It should be repeated with real reviewers (Section 23.6).

| Perspective | Criticism | Mitigation | Resolve before development? |
|---|---|---|---|
| AD Ports Group hiring manager | "This looks like a dashboard about our ports built on no access to our data. Does it suggest it knows our operations?" | Fictional importer; real port names as geography only; persistent "no operator data" statement; port panels limited to PortWatch calls | **Yes** (copy and labelling rules) |
| AD Ports Group hiring manager | "Your target roles are reporting/planning analysts. Where are Excel and Power BI?" | Excel workbook and Power BI file promoted to core deliverables | **Yes** (scope) |
| Container terminal planner | "Your KF delay distribution ignores how berth windows and yard density actually work." | Labelled ASSUMED; congestion stress test; terminal internals explicitly out of scope | No (disclose) |
| Freight-forwarding ops manager | "A change of destination isn't a button. It needs the B/L, carrier approval and prepayment, and documents tied to the destination break it. In 2026 most changes were carrier-imposed." | COD modelled with refusal probability, fee and document-infeasibility flags; carrier changes exogenous; practitioner question 1 | **Yes** (model structure) |
| Freight-forwarding ops manager | "AED 2,800 for a truck and AED 1,800 for a COD: where are these from?" | No public figures; labelled ASSUMED; sensitivity ranges; practitioner question 4 | No (disclose; seek data) |
| Inventory planning manager | "Penalties of 60/4/15 AED per unit-week are invented, and they drive which SKUs get protected." | Derive penalties from an assumed gross margin plus a customer-loss probability; show per-SKU results; sensitivity | **Yes** (method for penalties) |
| Inventory planning manager | "An 8-week horizon with no new POs makes B's backlog an artefact." | Add one follow-on PO in Phase 2 | **Yes** |
| Operations research academic | "Your P2 rule was written by the same person who built the optimiser. Is it a fair competitor?" | P2 pre-registered; add P2b (Excel Solver); practitioner question 3 to test the rule | **Yes** (pre-registration) |
| Operations research academic | "Perfectly correlated delays and certain COD acceptance favour diversion." | Structural alternatives (independent delays, refusal) in the sensitivity analysis | No (Phase 2 task) |
| Operations research academic | "Acceptance criteria (iii) and (iv) weren't checked." | Compute them before any claim | **Yes** (before publishing results) |
| Geospatial data scientist | "searoute says 'not for routing', and its network is coarse." | Used for visualisation only; distances labelled DERIVED with caveats | No |
| Geospatial data scientist | "PortWatch was ~7 weeks stale and AIS undercounts dark transits in exactly this conflict." | Lag displayed; counts labelled lower bound; cross-reference UKMTO/Lloyd's figures in a dated table; re-test from your Mac | **Yes** (understand lag; licence) |
| Financial controller | "Is 'AED 15,401 saved' real money?" | Banned word "saved"; "modelled cost difference"; cash report separate; common costs excluded and shown | **Yes** (copy rules) |
| Financial controller | "Holding at 20% a year: whose cost of capital?" | Labelled ASSUMED; sensitivity | No |
| Professional product designer | "The draft hero line about 6,000 nm is factually wrong for your case." | Rewritten around Hormuz (Section 16.6) | **Yes** |
| Professional product designer | "IBM Plex Mono links visually to Grounded No More." | Decision required; DM Mono/JetBrains Mono recommended for evaluation | **Yes** (design approval) |
| Professional product designer | "Isometric scenes risk being pretty but uninformative." | Each illustration must carry a stated relationship (Section 18.2); SIM stages wireframed | No |
| AI governance specialist | "An LLM that writes recommendations could invent actions or prices." | Action enum from solver; citation validator; abstention; template fallback; offline precompute; no keys in frontend | **Yes** (design fixed before Phase 3) |
| AI governance specialist | "LLM-as-judge isn't evaluation." | Two human raters; LLM judge secondary only | No (Phase 3) |
| Cross-cutting | "Too much in scope again: GNM had 12 views and ~60 test files." | Five chapters; MVP of 3 views; deliverables merged | **Yes** (scope freeze) |
| Cross-cutting | "2026 facts keep moving; your site will be wrong next month." | Dated snapshot; "evidence frozen" label; versioned re-freezes | **Yes** |

**Questions a hiring manager could use to expose weaknesses (and the honest answers you need):**

- "Which of these numbers came from a real company?" (None. Explain the provenance tags.)
- "What would you do differently with access to our TOS or ATLP data?"
- "Why should I believe your rule-based baseline is what a planner would do?"
- "If the strait reopened tomorrow, which part of your model breaks?" (The WAIT distribution shifts, and the disruption tail persists, per [Ivanov & Dolgui](https://pmc.ncbi.nlm.nih.gov/articles/PMC7491383).)
- "Did you speak to anyone who actually did this in 2026?"

---

## 26. Outstanding decisions and unresolved questions

| # | Question | Owner | Needed by |
|---|---|---|---|
| 1 | Approve the Hormuz-primary / Red Sea-holdout framing and the revised research question | Akash | Phase 0 |
| 2 | Approve the fictional company concept and name (checked against real KEZAD tenants) | Akash | Phase 0 |
| 3 | Data-font decision: keep IBM Plex Mono or switch (DM Mono / JetBrains Mono / Space Mono, unverified) | Akash | Phase 0 |
| 4 | Confirm PortWatch licence/terms and explain the ~7-week lag | Akash (from own machine) | Phase 0 |
| 5 | Re-test OSM/Geofabrik, Comtrade, CPPI, LSCI from own machine; record results | Akash | Phase 0 |
| 6 | Decide the penalty-derivation method (margin + loss probability) | Akash, ideally with practitioner input | Phase 2 |
| 7 | Choose lost-sales vs backlog as the default | Akash | Phase 2 |
| 8 | Fix the snapshot date and re-freeze policy | Akash | Phase 0 |
| 9 | Decide whether the LLM evaluation is in the MVP or v1.1 | Akash | Phase 2 end |
| 10 | Identify 2–3 practitioners and send the Section 23.6 questions | Akash | Before Phase 2 ends |
| 11 | Verify secondary-source figures before public use (Wikipedia chronology, vendor-blog DP World H1, AIFiltech IMO date) | Akash | Before publishing |
| 12 | Unknowns the research could not resolve: Hormuz status after Sept 2026 in primary sources; Khalifa Port absolute 2025–26 TEU; Etihad Rail freight capacity per train; UAE free-time norms; COD fees for UAE ports; the Incoterms text; KEZAD zone list and bonded status | — | Disclose as gaps |

---

## 27. Complete referenced source register

Status key: **F** = fetched and read. **T** = tested as a data endpoint. **H** = headline, snippet or search result only. **S** = secondary source (aggregator, vendor blog, Wikipedia): verify before public use. All access dates are 27 November 2026. Publication dates are given where known.

### 27.1 Maritime industry and disruptions

- UNCTAD, *Review of Maritime Transport 2026*, publication page (26 Nov 2026), F: https://unctad.org/publication/review-maritime-transport-2026
- UNCTAD, RMT 2026 overview PDF (26 Nov 2026), F: https://unctad.org/system/files/official-document/rmt2026overview_en.pdf
- UN Geneva, UNCTAD RMT 2026 press conference, F: https://www.unognewsroom.org/story/en/3335/unctad-press-conference-review-of-maritime-transport-2026
- UNCTAD, Red Sea crisis and implications for trade facilitation in Africa, F: https://unctad.org/news/red-sea-crisis-and-implications-trade-facilitation-africa
- Wikipedia, 2026 Strait of Hormuz campaign, F/S: https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_campaign
- Wikipedia, 2026 Strait of Hormuz crisis, F/S: https://en.wikipedia.org/wiki/2026_Strait_of_Hormuz_crisis
- Iran International, UKMTO transit figures (21 Nov 2026), F: https://www.iranintl.com/en/202611215184
- Green Worldwide Shipping, Freight Market Update Wk 47 (18 Nov 2026), F: https://www.greenworldwide.com/freight-market-update-week-47-2026/
- USNI News, Hormuz transits at lowest level (1 May 2026), F: https://news.usni.org/2026/05/01/strait-of-hormuz-commercial-transits-at-lowest-level-since-operation-epic-fury-start-shipping-data-shows
- GlobalMilitary.net, Hormuz transits three a day (Sep 2026), H: https://www.globalmilitary.net/news/hormuz-transits-three-a-day-september-2026-gmn-data/
- straits.live tracker, H/S: https://straits.live/
- MacroMicro mirror of PortWatch Hormuz data, H: https://en.macromicro.me/charts/94482/imf-strait-of-hormuz-number-of-ships-and-transit-volume
- Cargo Solutions Network, Jebel Ali collapse / DP World H1 2026, F/S (vendor blog): https://cargosolutionsnetwork.com/insights/jebel-ali-collapse-cuts-dp-world-h1-2026-profit-39
- AGBI, DP World reroutes a million containers (Nov 2026), H: https://www.agbi.com/logistics/2026/11/dp-world-reroutes-a-million-containers-to-bypass-hormuz/
- Claims Journal, Gulf importers reroute (17 Mar 2026), H: https://www.claimsjournal.com/news/national/2026/03/17/336292.htm
- GitHub, hormuz-port-substitution (community analysis), H: https://github.com/alioramuss/hormuz-port-substitution
- Air Cargo News, box lines unlikely to return to Suez in 2026 (2 Mar 2026), F: https://www.aircargonews.net/supply-chains/2026/03/box-lines-unlikely-to-return-to-suez-canal-in-2026-following-middle-east-strikes/
- FreightWaves, Houthi gains deepen risk (15 Sep 2026), F: https://www.freightwaves.com/news/houthi-gains-deepen-risk-as-carriers-restore-red-sea-services
- TT News / Bloomberg, Suez Canal revenue rises (8 Sep 2026), F: https://www.ttnews.com/articles/suez-canal-revenue-rises
- Ahram Online, Suez FY2025/26 revenue, H: https://english.ahram.org.eg/News/571808.aspx
- Egypt Today, Suez monthly traffic record, H: https://www.egypttoday.com/Article/1/150437/Suez-Canal-records-highest-monthly-vessel-traffic-since-Red-Sea
- Yahoo/Lloyd's, Houthi Red Sea stand-down, H: https://finance.yahoo.com/news/houthi-red-sea-stand-down-171012487.html
- Latin Post, Panama Canal maximum draft (13 Nov 2026), F: https://www.latinpost.com/articles/167725/20261113/panama-canal-hits-maximum-draft-34-daily-transits-what-agricultural-energy-exporters-need-know.htm
- World Cargo News, Panama Neopanamax draft cuts (Aug 2026), H: https://www.worldcargonews.com/business/2026/08/panama-canal-cuts-neopanamax-draft-limits-as-water-levels-tighten/
- UkrAgroConsult, Black Sea insurance fivefold (8 Oct 2026), F: https://ukragroconsult.com/en/news/black-sea-vessel-insurance-costs-rise-fivefold-after-attacks-in-romania-and-bulgarias-exclusive-economic-zones/
- CMB News, Black Sea strikes, H/S: https://commodity-board.com/black-sea-strikes-jolt-wheat-trade-and-freight-risk
- Maritimes Crimes, Ukraine grain corridor (26 Oct 2026), H/S: https://maritimescrimes.com/2026/10/26/black-sea-ukraine-grain-corridor-shipping-attacks/
- Wikipedia, Black Sea Grain Initiative, H: https://en.wikipedia.org/wiki/Black_Sea_Grain_Initiative
- Global Maritime Hub, schedule reliability Sep 2026 (29 Oct 2026), F: https://globalmaritimehub.com/global-schedule-reliability-edges-higher-in-september-2026/
- FreshPlaza, schedule reliability 50.6% (29 Oct 2026), F: https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/
- Sea-Intelligence press releases #415, #373, #360, #400, H: https://www.sea-intelligence.com/press-room/415-global-schedule-reliability-records-a-marginal-gain-in-september ; https://sea-intelligence.com/press-room/373-2026-starts-with-global-schedule-reliability-of-62-4 ; https://www.sea-intelligence.com/press-room/360-global-schedule-reliability-drops-to-61-4-in-october-2025 ; https://sea-intelligence.com/press-room/400-global-schedule-reliability-drops-to-62-6-in-june-2026
- India Seatrade News, reliability Oct 2024 (Nov 2024), F: https://indiaseatradenews.com/global-schedule-reliability-increases-modestly-in-october/
- The Loadstar, container spot rates (early Nov 2026, undated), F: https://theloadstar.com/calmer-waters-for-container-spot-rates-but-fragile-middle-east-a-t
- AIFiltech, IMO Net-Zero vote December 2026 (30 Oct 2026), F/S: https://www.aifiltech.com/en/imo-net-zero-framework-vote-december-2026/
- Hill Dickinson, IMO NZF adjourned, H: https://www.hilldickinson.com/our-view/articles/imo-s-net-zero-framework-adoption-adjourned-and-consensus-building-continues/
- CIMAC, MEPC fails to adopt NZF, H: https://www.cimac.com/news-press/news/extraordinary-imo-mepc-meeting-fails-to-adopt-net-zero-framework.html

### 27.2 UAE ports, corridors, customs and operators

- The National, AD Ports Q3 2026 results (11 Nov 2026), F: https://thenationalnews.com/business/economy/2026/11/11/ad-ports-profit-jumps-73-due-to-efforts-to-mitigate-effect-of-hormuz-closure
- Gulf News, AD Ports record Q3 net profit AED 975M, H: https://gulfnews.com/business/markets/ad-ports-posts-record-q3-net-profit-of-dh975-million-up-64-1.500743617
- AD Ports Group, CMA Terminals Khalifa Port inauguration (12 Dec 2024), F: https://www.adportsgroup.com/en/news-and-media/2024/12/12/khaled-bin-mohamed-bin-zayed-inaugurates-cma-terminals-khalifa-port
- AD Ports Group, CMA CGM Khalifa expansion agreement (18 Nov 2025), H: https://www.adportsgroup.com/en/news-and-media/2025/11/18/ad-ports-group-signs-agreement-with-cma-cgm-group-to-expand-terminal-at-khalifa-port
- AD Ports Group, integrated logistics network for trade resilience (16 Apr 2026), F: https://www.adportsgroup.com/en/news-and-media/2026/04/16/ad-ports-group-leverages-integrated-logistics-network-to-ensure-trade-resilience
- AD Ports, Khalifa CPPI ranking (2 Jul 2024), F: https://www.adports.ae/?p=40375
- DP World, FY2025 results (12 Mar 2026), F: https://www.dpworld.com/en/news/releases/uae/dp-world-reports-record-244-bn-revenue-and-64bn-ebitda-for-2025
- DP World, Jebel Ali highest volumes since 2015 (Feb 2025), H: https://www.dpworld.com/news/releases/dp-world-records-highest-cargo-volumes-at-jebel-ali-port-since-2015/
- Seatrade Maritime, DP World shifts 1M TEU through alternative corridors (c. Nov 2026), F: https://www.seatrade-maritime.com/ports-logistics/dp-world-shifts-1m-teu-through-alternative-corridors-amid-hormuz-closure
- Al-Monitor / Reuters, Gulf's fragile trade lifeline (6 May 2026), F: https://www.al-monitor.com/originals/2026/05/gulfs-fragile-trade-lifeline-hangs-two-eastern-uae-ports
- gCaptain / Reuters, same story, F: https://gcaptain.com/gulfs-fragile-trade-lifeline-hangs-on-two-eastern-uae-ports/
- gCaptain, container diversions surge 360%, H: https://gcaptain.com/container-shipping-diversions-surge-360-amid-hormuz-closure/
- Enterprise AM, Gulftainer adds 1k trucks (9 Nov 2026), F: https://enterpriseam.com/infrastructure/2026/11/09/gulftainer-adds-1k-trucks-and-100k-sqm-logistics-park-to-khorfakkan-expansion/
- Maritime Executive, carriers adapt with overland routes (Mar 2026), F: https://maritime-executive.com/article/ocean-carriers-adapt-to-hormuz-shutdown-with-overland-routes
- Semafor, Hormuz closure dents DP World earnings (13 Aug 2026), H: https://semafor.com/article/08/13/2026/hormuz-closure-dents-dp-world-earnings
- Semafor, trucks the Gulf's stopgap (11 Mar 2026), H: https://www.semafor.com/article/03/11/2026/trucks-have-become-the-gulfs-logistics-stopgap
- The National, UAE–Oman corridors (22 May 2026), H: https://www.thenationalnews.com/business/economy/2026/05/22/uae-oman-trade-corridors-vital-for-transport-of-essential-cargo-as-hormuz-remains-closed/
- The National, knock-on effects of the Hormuz blockade (17 Jun 2026), H: https://www.thenationalnews.com/news/uae/2026/06/17/cars-in-colombo-and-paint-by-plane-the-knock-on-effects-of-the-hormuz-blockade/
- The National, Etihad Rail Fujairah–ICAD cargo service (20 Sep 2026), F: https://www.thenationalnews.com/news/uae/2026/09/20/etihad-rail-launches-direct-cargo-service-between-fujairah-and-abu-dhabi-under-port-partnership/
- Abu Dhabi Media Office, Etihad Rail–AD Ports ICAD service, F: https://www.mediaoffice.abudhabi/en/transport/in-partnership-with-ad-ports-group-etihad-rail-launches-integrated-rail-service-connecting-fujairah-terminals-with-industrial-city-of-abu-dhabi-icad/
- Gulf News, Etihad Rail passenger service from 30 June (23 Jun 2026), F: https://gulfnews.com/uae/transport/etihad-rail-to-begin-introductory-phase-of-passenger-train-services-on-june-30-1.500583696
- Gulf News, Hafeet Rail trials late 2027 (16 Sep 2026), F: https://gulfnews.com/world/gulf/oman/oman-uae-rail-link-to-begin-trial-operations-in-late-2027-1.500676388
- Al Tamimi, UAE bonded trucking to Jebel Ali via Khorfakkan/Fujairah (18 Mar 2026), F: https://www.tamimi.com/news/uae-bonded-trucking-to-jebel-ali-via-khorfakkan-fujairah/
- Khaleej Times, Etihad Rail customs corridor Khalifa–Fujairah (1 Oct 2025), F: https://www.khaleejtimes.com/business/infrastructure/etihad-rail-customs-corridor-project-khalifa-port-fujairah-terminals
- Khaleej Times, UAE activates alternative trade corridors (8 Sep 2026), F: https://www.khaleejtimes.com/uae-activates-alternative-trade-corridors-hormuz-supply-chains
- GAC, UAE inter-port transfers and bonded transit (25 Mar 2026), F: https://www.gac.com/hot-port-news/united-arab-emirates-customs-clearance-inter-port-transfers-bonded-transit-solutions
- Abu Dhabi Media Office, Maqta Gateway ATLP (14 Jun 2023), F: https://mediaoffice.abudhabi/en/technology/maqta-gateway-to-further-simplify-digital-trade-via-advanced-trade-and-logistics-platform
- Gulf News, AD Ports × NYU Abu Dhabi AI system (updated 29 May 2026), F: https://gulfnews.com/business/ad-ports-nyu-abu-dhabi-to-develop-ai-system-for-smarter-port-operations-1.500557231
- WAM, AD Ports × NYUAD (page did not render), H: https://www.wam.ae/en/article/bzv0o1n-ports-group-nyu-abu-dhabi-build-pilot
- Zawya, AD Ports × NYUAD intelligence engine, F: https://www.zawya.com/en/business/transport-and-logistics/ad-ports-group-nyu-abu-dhabi-to-build-pilot-high-fidelity-intelligence-engine-for-smarter-port-operations-tx2r1mgo
- Gulf News, AD Ports senior logistics hires, H: https://gulfnews.com/business/markets/ad-ports-boosts-logistics-leadership-with-senior-global-and-regional-hires-1.500401166

### 27.3 Carrier procedures, operations and regulation

- Tradlinx, Maersk Gulf rerouting, POD, D&D and empty returns (summarising Maersk advisories, incl. Update 46 of 11 Sep 2026), F/S: https://blogs.tradlinx.com/maersks-gulf-rerouting-now-changes-port-of-discharge-dd-and-empty-returns/
- Kuehne+Nagel, Gulf import flows rerouted (19 Mar 2026), F: https://mykn.kuehne-nagel.com/news/article/gulf-import-flows-rerouted-as-hormuz-closure
- Hellenic Shipping News / Drewry, can GCC bypass ports fill the gap (17 Mar 2026), F: https://www.hellenicshippingnews.com/container-shipping-via-strait-of-hormuz-under-pressure-can-gcc-bypass-ports-fill-the-gap/
- Maersk FAQ, destination change after bill of lading, F: https://maersk.com/support/faqs/destination-change-after-bill-of-lading
- Hapag-Lloyd, Arabian Gulf COD surcharge (2020), H: https://www.hapag-lloyd.com/de/services-information/news/2020/09/arabian-gulf--middle-east---revision-of-change-of-destination-su.html
- ONE, COD surcharge update, H: https://us.one-line.com/news/notice-surcharge-update-change-destination-cod-surcharge
- US FMC, D&D billing final rule, F: https://www.fmc.gov/fmc-publishes-final-rule-on-detention-and-demurrage-billing-practices/
- trade.gov, Know your Incoterms, F: https://trade.gov/know-your-Incoterms

### 27.4 Datasets and data tools

- IMF PortWatch, Data & Methodology, F: https://portwatch.imf.org/pages/data-and-methodology
- PortWatch Daily_Chokepoints_Data query (Hormuz latest), T: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=portname%3D%27Strait+of+Hormuz%27&outFields=*&orderByFields=date+DESC&resultRecordCount=3&f=json
- PortWatch chokepoints 2025-10-10, T: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2025+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json
- PortWatch chokepoints 2026-10-10, T: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=year=2026+AND+month=10+AND+day=10&outFields=date,portid,portname,n_total&f=json
- PortWatch Daily_Ports_Data layer metadata, T: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0?f=json
- PortWatch UAE ports 2025-10-10, T: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2025+AND+month=10+AND+day=10&outFields=*&f=json
- PortWatch UAE ports 2026-10-10, T: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=ISO3='ARE'+AND+year=2026+AND+month=10+AND+day=10&outFields=*&f=json
- World Bank, Chokepoints Monitor notebook, F: https://worldbank.github.io/alternative-data-for-crisis/notebooks/disruptions-business-trade/chokepoints-monitor.html
- UNCTAD, Port LSCI news, F: https://unctad.org/news/shanghai-tops-ranking-worlds-best-connected-ports
- UNCTADstat maritime theme, F: https://unctadstat.unctad.org/insights/theme/45
- World Bank WDI, LSCI indicator, F: https://data.worldbank.org/indicator/IS.SHP.GCNW.XQ?page=11
- World Bank CPPI page, F: https://www.worldbank.org/en/topic/transport/publication/cppi
- World Bank CPPI 2024 (23 Sep 2025), F: https://www.worldbank.org/en/topic/transport/publication/cppi-2024
- S&P Global, CPPI 2025 press release (10 Jun 2026), F: https://press.spglobal.com/2026-06-10-Container-Port-Performance-Index-2025-Reveals-Ports-Pivotal-Role-in-Supply-Chain-Stability
- Zawya, Hamad Port CPPI 2025 ranking, H: https://www.zawya.com/en/business/transport-and-logistics/qatar-hamad-port-ranks-8th-globally-2nd-in-gulf-in-2025-container-port-performance-index-d0d3xesy
- UN Comtrade subscription wiki, F: https://comtradewiki.azurewebsites.net/?p=78
- PyPI comtradeapicall, F: https://pypi.org/project/comtradeapicall/1.2.1/
- Baltic Exchange, container services (FBX), F: https://www.balticexchange.com/en/data-services/market-information0/container-services.html
- Baltic Exchange, FBX benchmark statement (Mar 2022), H: https://www.balticexchange.com/content/dam/balticexchange/consumer/data-services-/index-governance/FBX%20Container%20Box%20Family%20of%20Benchmarks%20-%20benchmark%20statement%20-%20March%202022.pdf
- Freightos Terminal, F: https://www.freightos.com/enterprise/terminal/
- PyPI searoute 1.6.0, F + T (run): https://pypi.org/project/searoute
- Eurostat searoute (Java), F: https://github.com/eurostat/searoute
- ruptures GitHub, F: https://github.com/deepcharles/ruptures ; documentation, F: https://centre-borelli.github.io/ruptures-docs/ ; paper, H: https://export.arxiv.org/pdf/1801.00826
- PyPI highspy 1.16.0, F: https://pypi.org/project/highspy/
- DuckDB WASM instantiation docs, F: https://duckdb.org/docs/2.0/clients/wasm/instantiation.html ; DuckDB-WASM blog, H: https://duckdb.org/2021/10/29/duckdb-wasm.html ; VLDB paper, H: https://www.vldb.org/pvldb/vol15/p3574-kohn.pdf
- DuckDB spatial overview, F: https://duckdb.org/docs/2.0/core_extensions/spatial/overview.html
- Protomaps, PMTiles in MapLibre, F: https://docs.protomaps.com/pmtiles/maplibre ; PMTiles repo, H: https://github.com/protomaps/PMTiles ; Simon Willison TIL, H: https://til.simonwillison.net/gis/pmtiles
- GitHub Pages limits, F: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits

### 27.5 Competitors and products

- project44, AI agent portfolio (8 Apr 2026), F: https://www.project44.com/press-releases/project44-launches-ai-agent-portfolio-at-decision44-built-on-a-decade-of-context-skills-and-orchestration/
- FreightWaves, project44 acquires LunaPath.ai, H: https://www.freightwaves.com/news/project44-acquires-lunapath-ai-a-key-step-toward-an-ai-native-supply-chain
- Business Wire, FourKites Loft (9 Feb 2026), F: https://www.businesswire.com/news/home/20260209627320/en/FourKites-Launches-Loft-AI-Platform-to-Orchestrate-Enterprise-Systems-with-Real-World-Intelligence
- Business Wire, FourKites agentic ocean booking (4 May 2026), H: https://www.businesswire.com/news/home/20260504510211/en/
- Maritime Executive, Kpler buys MarineTraffic and FleetMon, F: https://www.maritime-executive.com/article/kpler-buys-marinetraffic-and-fleetmon-consolidating-ais-tracking
- Kpler, Spire Maritime acquisition completed (25 Apr 2025), F: https://www.kpler.com/blog/kpler-completes-acquisition-of-spire-maritime-strengthening-maritime-intelligence-capabilities
- Kpler, maritime product updates (2 Mar 2026), F: https://www.kpler.com/blog/maritime-product-updates-smarter-risk-signals-stronger-apis-faster-mobile-experience
- FTV Capital, Windward acquisition (18 Mar 2025), F: https://ftvcapital.com/2025/ftv-capital-completes-acquisition-of-maritime-ai-leader-windward/
- UKTN, Windward USD 216M deal, H: https://www.uktech.news/ai/maritime-ai-firm-windward-bought-by-ftv-capital-in-216m-deal-20241224
- Cyprus Shipping News, Xeneta AI agents (13 Oct 2025), F: https://cyprusshippingnews.com/2025/10/13/xeneta-launches-integrated-rate-management-ai-agents-and-indexing-solution-at-industry-summit/
- Xeneta, Market Rate Outlook, F: https://www.xeneta.com/about-us/our-data/market-rate-outlook
- SoftwareOne, Freightos Terminal listing, H: https://platform.softwareone.com/product/freightos-terminal/PCP-1343-2551
- Business Wire, Kinaxis Maestro Agents (17 Oct 2025), F: https://www.businesswire.com/news/home/20251017746583/en/Kinaxis-Accelerates-Agentic-Era-for-Supply-Chain-Orchestration-with-the-Launch-of-Maestro-Agents
- Business Wire, Kinaxis Maestro Agent Studio (5 Feb 2026), F: https://www.businesswire.com/news/home/20260205030346/en/Kinaxis-Introduces-Maestro-Agent-Studio-Unlocking-Next-Level-Decision-Making-Through-Composable-AI-Agents
- FinancialContent / Business Wire, Blue Yonder ICON 2026 (19 May 2026), F: https://www.financialcontent.com/article/bizwire-2026-5-19-blue-yonder-launches-new-cognitive-solutions-and-ai-driven-innovations-at-icon-2026
- Business Wire, interos.ai 2026 Predictions (21 Jan 2026), H: https://secure.businesswire.com/news/home/20260121425844/en/interos.ai-2026-Predictions-Report-Finds-Supply-Chains-Are-the-Front-Line-of-a-New-Era-of-Global-Risk
- IndustryWeek, Everstream 2026 threats, H: https://industryweek.com/supply-chain/news/55342958/everstream-analytics-global-divisions-and-trade-policy-pose-biggest-supply-chain-threats-for-2026
- Resilinc, risk outlook, H: https://resilinc.ai/in-the-news/global-supply-chain-risks-2026-and-beyond
- Hellenic Shipping News, CARGOES TOS+ Southampton, F: https://www.hellenicshippingnews.com/dp-world-southampton-completes-go-live-of-new-terminal-operating-system-cargoes-tos/
- India Sea Trade News, DP World UK PCS (Jul 2026), H: https://indiaseatradenews.com/dp-world-introduces-new-port-community-system-in-uk/
- Port Technology, DP World Jeddah Navis N4, F: https://porttechnology.org/news/dp_world_jeddah_upgrades_to_navis_n4

### 27.6 Academic and methodological literature

- Verschuur, Lumma & Hall (2025), *Nature Communications* 16:10421: https://doi.org/10.1038/s41467-025-65403-w ; Oxford Martin summary, F: https://www.oxfordmartin.ox.ac.uk/publications/systemic-impacts-of-disruptions-at-maritime-chokepoints
- Verschuur, Koks & Hall (2023), *Nature Climate Change* 13: https://doi.org/10.1038/s41558-023-01754-w ; Oxford Martin, F: https://www.oxfordmartin.ox.ac.uk/publications/systemic-risks-from-climate-related-disruptions-at-ports
- OPSIS, Verschuur port disruption work, H: https://opsis.eci.ox.ac.uk/publication/verschuur-1/
- Devetak, Verschuur & Klimek (2026) preprint, F: https://arxiv.org/html/2606.13431
- Brockhaus, Hinz & Serfaty (2026), Banque de France WP 1057 (6 Aug 2026), F: https://www.banque-france.fr/en/publications-and-statistics/publications/navigating-shocks-ripple-effects-shipping-route-closures
- Reyes-Heroles & Zhou (2026), Dallas Fed WP 2638 (9 Nov 2026), F: https://www.dallasfed.org/research/papers/2026/wp2638
- Bank of Israel, impact of Houthi attacks, H: https://boi.org.il/media/2ywp2drb/the-impact-of-houthi-attacks-on-international-trade.pdf
- VoxEU, Red Sea shipping disruptions, H: https://VoxEU.org/voxeu/columns/shipping-disruptions-red-sea-local-shock-global-impact
- Peng et al. (2023), *Maritime Policy & Management*, F: https://ideas.repec.org/a/taf/marpmg/v50y2023i7p835-860.html
- Liu et al. (2026) preprint, F: https://arxiv.org/abs/2601.08013
- AIS-based ETA in narrow waterways, *JMSE* (Jan 2024), H: https://doaj.org/article/480969b91c3f40a7b6533055182dd576
- Ivanov & Dolgui (2021), *IJPE* 232, F: https://pmc.ncbi.nlm.nih.gov/articles/PMC7491383
- Ivanov et al., IJPR 56(1–2) (title unconfirmed), H: https://ideas.repec.org/a/taf/tprsxx/v56y2018i1-2p414-430.html
- Simchi-Levi et al. (2015), *Interfaces* 45(5): https://pubsonline.informs.org/doi/references/10.1287/inte.2015.0804 ; MIT DSpace: https://dspace.mit.edu/handle/1721.1/101782 ; RePEc: https://econpapers.repec.org/RePEc:inm:orinte:v:45:y:2015:i:5:p:375-390 ; MIT News (2022), H: https://news.mit.edu/2022/companies-use-mit-research-identify-respond-supply-chain-risks-0615
- Eppen & Martin (1988), *Management Science* 34(11), H: https://pubsonline.informs.org/doi/fpi/10.1287/mnsc.34.11.1380
- Wikipedia, Safety stock, F: https://en.wikipedia.org/wiki/Safety_stock
- OptiGuide, arXiv:2307.03875, F (abstract): https://arxiv.org/abs/2307.03875v2 ; full PDF, H: https://arxiv.org/pdf/2307.03875 ; MSR blog, F: https://www.microsoft.com/en-us/research/blog/optiguide-genai-for-supply-chain-optimization/
- Simchi-Levi et al. (2025), LLMs for Supply Chain Decisions, F (abstract): https://arxiv.org/abs/2507.21502v1
- ORLM, arXiv:2405.17743, F: https://arxiv.org/html/2405.17743v5
- OptiBench / ReSocratic, arXiv:2407.09887, H: https://arxiv.org/html/2407.09887v4
- LM4OPT, arXiv:2403.01342, H: https://arxiv.org/pdf/2403.01342
- Huang et al., hallucination survey, arXiv:2311.05232, H: https://arxiv.org/abs/2311.05232v2 ; later survey arXiv:2507.02870, H: https://arxiv.org/html/2507.02870v1

### 27.7 Design, typography and accessibility

- W3C, Understanding SC 1.4.11 Non-text Contrast, F: https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- W3C, Understanding SC 2.5.8 Target Size (Minimum), F: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- Datawrapper, colour-blindness part 2, F: https://www.datawrapper.de/blog/colorblindness-part2
- JFly, Color Universal Design, H: https://jfly.uni-koeln.de/color
- The Pudding, responsive scrollytelling, F: https://pudding.cool/process/responsive-scrollytelling/ ; sticky, H: https://pudding.cool/process/scrollytelling-sticky/ ; Scrollama, H: https://pudding.cool/process/introducing-scrollama/
- ONS digital blog, building scrollytelling (2 Jun 2021), H: https://digitalblog.ons.gov.uk/2021/06/02/how-we-build-scrollytelling-articles
- Wikipedia, Isotype, F: https://en.wikipedia.org/wiki/Isotype_(picture_language) ; Isotype Revisited, H: https://isotyperevisited.org/2012/08/introduction.php
- Wikipedia, Transport typeface, F: https://en.wikipedia.org/wiki/Transport_(typeface) ; Thames & Hudson, H: https://thamesandhudson.com/blogs/all-news-features/designing-the-transport-typeface-margaret-calvert-on-the-making-of-britain-s-road-signs ; Eye Magazine, H: https://eyemagazine.com/feature/article/a-design-to-sign-roads-by
- FlowingData, Washington Post Ever Given explainer, F: https://flowingdata.com/?p=63984
- Bloomberg, Red Sea shipping chaos by the numbers (19 Dec 2023), H: https://www.bloomberg.com/news/articles/2023-12-19/red-sea-shipping-chaos-in-numbers-as-yemen-houthis-menace-trade
- ACLED, Red Sea attacks map, H: https://acleddata.com/platform/interactive-map-red-sea-attacks ; dashboard, H: https://acleddata.com/yemen-conflict-observatory/red-sea-attacks-dashboard
- Axios, map of Houthi attacks (20 Dec 2023), H: https://www.axios.com/2023/12/20/map-houthi-shipping-vessel-attacks-red-sea
- Information is Beautiful Awards, Reuters "Escalating emissions", H: https://www.informationisbeautifulawards.com/showcase/7080-escalating-emissions
- GitHub jpt/Barlow, F: https://github.com/jpt/Barlow ; Google Fonts Barlow Condensed, F: https://fonts.google.com/specimen/Barlow%2BCondensed/about ; Fontsource Barlow Condensed, H: https://fontsource.org/fonts/barlow-condensed/about
- Fontsource DM Sans, F: https://fontsource.org/fonts/dm-sans/about
- Wikipedia, IBM Plex, F: https://en.wikipedia.org/wiki/IBM_Plex ; Google Fonts IBM Plex Mono, F: https://fonts.google.com/specimen/IBM+Plex+Mono/about

### 27.8 Existing portfolio (inspected statically, 27 Nov 2026)

- retail-floor-to-planning-desk: https://github.com/akashgajjar07-hue/retail-floor-to-planning-desk ; live: https://akashgajjar07-hue.github.io/retail-floor-to-planning-desk/
- forecast-vs-instinct: https://github.com/akashgajjar07-hue/forecast-vs-instinct ; live: https://akashgajjar07-hue.github.io/forecast-vs-instinct/
- grounded-no-more: https://github.com/akashgajjar07-hue/grounded-no-more ; live: https://akashgajjar07-hue.github.io/grounded-no-more/

### 27.9 Job postings and labour-market sources

- Etihad, Supply Chain Analytics Officer (26 Jan 2026), F: https://careers.etihad.com/job/Abu-Dhabi-Supply-Chain-Analytics-Officer/732872622
- Fujairah Terminals, Analyst – Report (14 Nov 2026), F: https://www.talentmate.com/jobs/uae/fujairah/analyst-report/2611-4856-717
- Agthia, Supply Planner (15 Jul 2026), F: https://careers.agthia.com/job/Supply-Planner/1415098633/
- Landmark, Planner – HomeBox, F: https://www.founditgulf.com/job/planner-homebox-landmark-group-dubai-landmark-group-united-arab-emirates-39545668
- Kuehne+Nagel, Air Logistics Aerospace Operational Care Specialist, F: https://www.founditgulf.com/job/air-logistics-aerospace-operational-care-specialist-abu-dhabi-kuehne-nagel-logistics-business-united-arab-emirates-56728702
- Jobgether, Supply Chain Analyst (remote), F: https://www.founditgulf.com/job/supply-chain-analyst-jobgether-united-arab-emirates-65760485
- Unnamed, Supply Chain Analyst Abu Dhabi (7 May 2026), F: https://zerotaxjobs.com/jobs/supply-chain-analyst-b9t4ib00
- Transguard, Analyst – Planning (15 Jul 2026), F: https://www.talentmate.com/jobs/uae/dubai/analyst-planning/2607-2679-45
- Pierre Fabre, Demand Planner ME (2 Aug 2025), F: https://bayt.com/en/uae/jobs/demand-planner-middle-east-based-in-uae-72618828
- Noatum, Coordinator – Land Freight (Oct, Jun, Aug 2026), F: https://www.talentmate.com/jobs/uae/abu-dhabi/coordinator-land-freight/2610-4856-609 ; https://www.talentmate.com/jobs/uae/abu-dhabi/coordinator-land-freight/2606-4856-384 ; https://www.talentmate.com/jobs/uae/abu-dhabi/coordinator-land-freight/2608-4856-554
- Noatum, Logistics Planner (11 Jun 2026), F: https://www.talentmate.com/jobs/uae/abu-dhabi/Logistics_Planner/2606-4856-337
- Noatum, Specialist Pricing and Tender Management (31 Jul 2025), F: https://www.talentmate.com/jobs/uae/abu-dhabi/specialist-pricing-and-tender-management/2507-4856-7
- Al-Futtaim Retail, Demand & Supply Planner, F: https://www.gulftalent.com/uae/jobs/demand-supply-planner-retail-657358
- Al-Futtaim Automotive, Demand Planner, F: https://www.gulftalent.com/uae/jobs/demand-planner-630091
- talabat, Analyst Logistics Performance, F: https://careers.deliveryhero.com/job/analyst-logistics-performance-in-dubai-uae-jid-7170
- Kuehne+Nagel, Transport Planning Specialist (31 Jul 2025), F: https://www.talentmate.com/jobs/uae/dubai/contract-logistics-distribution-transport-planning-specialist/2507-3139-7
- Veolia, Transport Planner, F: https://www.gulftalent.com/uae/jobs/transport-planner-571036
- DSV, Senior Analyst (24 May 2025), F: https://www.dsv.com/en/careers/job-openings/ae/senior-analyst-implementation-client-application-jebel-ali-95466-engb
- Gulftainer, Terminal Planning Superintendent, F: https://www.jobsaisle.com/job/terminal-planning-superintendent-urgent-hiring-gulftainer-a0383483
- Etihad, Manager Cargo Analytics (16 Feb 2026), F: https://careers.etihad.com/job/Abu-Dhabi-Manager-Cargo-Analytics/732930422
- Etihad, Cargo Officer – Narrowbody Optimisation (13 Mar 2026), F: https://careers.etihad.com/job/Abu-Dhabi-Cargo-Officer-Narrowbody-Optimisation/732838122
- Etihad, Logistics Officer (22 Jan 2026), F: https://careers.etihad.com/job/Abu-Dhabi-Logistics-Officer/732862122
- Etihad, Load Planner (20 Aug 2025), F: https://careers.etihad.com/job/Abu-Dhabi-Load-Planner/732438022
- Snippet-only postings, H: Lulu Center https://www.naukrigulf.com/junior-strategic-analyst-inventory-management-jobs-in-abu-dhabi-uae-in-lulu-center-sole-proprietorship-llc-3-to-5-years-n-cd-208467-jid-160326000537 ; Pinar Arabia https://www.naukrigulf.com/junior-procurement-analyst-jobs-in-abu-dhabi-uae-in-pinar-arabia-2-to-4-years-n-cd-207147-jid-030226001151 ; Gulftainer Planning Supervisor https://arabic.naukrigulf.com/planning-supervisor-jobs-in-sharjah-uae-in-gulftainer-company-limited-3-to-7-years-m-cd-56412-jid-180326000335 ; MAF Senior Manager Demand Planning https://www.naukrigulf.com/senior-manager-demand-planning-jobs-in-dubai-uae-in-majid-al-futtaim-10-to-15-years-n-cd-20010198-jid-051225500143 ; MAF Replenishment Manager https://www.naukrigulf.com/replenishment-manager-jobs-in-dubai-uae-in-majid-al-futtaim-5-to-7-years-n-cd-20010198-jid-221225500919 ; Solstice https://www.naukrigulf.com/logistics-analyst-jobs-in-uae-in-solstice-advanced-materials-5-to-7-years-n-cd-40004844-jid-260326500582 ; Amazon UAE National https://www.founditgulf.com/job/data-analyst-uae-national-supply-chain-planning-amazon-dubai-67743136 and https://aijobs.net/job/564203-data-analyst-sc-uae-national-amet-supply-chain ; EDGE https://careers.edgegroup.ae/job/Abu-Dhabi-Senior-Supply-Chain-Planning-Engineer/733085222/ ; Michael Page https://www.michaelpage.ae/job-detail/procurement-operations-analyst/ref/jn-102026-7124333 ; ADNOC L&S https://jobxdubai.com/jobs/li-4440589651-coordinator-logistics-planning.md
- Excluded postings: DP World Mumbai https://www.dpworld.com/en/careers/vacancies/executive-regional-data-analytics-express-logistics-orc-req-26487 ; DP World NL https://www.dpworld.com/en/careers/vacancies/business-support-analyst-orc-req-27694 ; Etihad Rail https://careers.etihadrail.ae/job/Performance-Analyst/731754822 and https://careers.etihadrail.ae/job/Logistics-Officer/731927622 ; Aramex https://careers.aramex.com/job/Supply-Chain-Analyst/7733-en_US and https://careers.aramex.com/job/Dubai-Senior-Operations-Performance-Analyst/1175780501 ; DSV https://jobs.dsv.com/job/Jebel-Ali-Data-Analyst%2C-Excel-Expert-Duba-644305/1081850601
- Careers pages: AD Ports Group https://www.adportsgroup.com/en/careers ; DP World https://www.dpworld.com/en/careers/vacancies ; GulfTalent aggregate https://www.gulftalent.com/uae/jobs/title/logistics-analyst
- Emiratisation, Mondaq 2026 update, F: https://www.mondaq.com/contracts-and-commercial-law/1779100/uae-emiratization-key-changes-update-note-2026
- PayScale UAE entry-level SCA (dated 2018; unreliable), F: https://www.payscale.com/research/AE/Job=Supply_Chain_Analyst/Salary/dc149a24/Entry-Level

### 27.10 Local computations (not public sources)

- Worked case: `/home/claude/scratch_case/case.py`, `stress.py`, `results.json` (Python 3.13, PuLP 2.9.0, HiGHS 1.16; seeds 7 / 2026).
- searoute probes: `/home/claude/probe_scripts/sr.py`, `sr2.py`, `sr3.py` (searoute 1.6.0).
- Contrast and colour-vision checks: `/home/claude/scripts/contrast.py`, `cvd2.py`.

---

## Decision register (brief Section 28)

### Recommended final project scope

*Against the Current* follows an **inbound planner at a fictional KEZAD distributor** through a Hormuz-type chokepoint disruption. The site has five chapters: Story, Observatory, Domino/Follow one box, Response Lab and Method. The Observatory carries the real public signal: PortWatch chokepoint transits and UAE port calls, a robust z-score detection rule, and a Red Sea 2023–24 holdout. The decision layer is simulated and transparent: container/air allocation under truck-slot and air-allotment caps, a competent rule-based baseline, deterministic, stochastic and CVaR optimisation, matched scenarios and stress tests. A grounded LLM brief is evaluated against a deterministic template. Alongside the site sit an Excel workbook, a Power BI dashboard, SQL files and a two-page decision memo. **Out of scope:** terminal optimisation, live AIS, deep learning, agentic AI, chatbots, emissions.

### Confirmed accessible datasets

| Dataset | Evidence |
|---|---|
| IMF PortWatch: Daily_Chokepoints_Data and Daily_Ports_Data (ArcGIS REST, no key) | Real schema, IDs and rows retrieved 27 Nov 2026. **Caveats:** newest record 2026-10-11 (~7-week lag); licence not stated in metadata |
| `searoute` 1.6.0 (PyPI, Apache-2.0) | Installed and run; distances and passages reported |
| Published operator/carrier figures (manual transcription) | Fetched pages cited in Sections 3–4 and 6 |

**Not tested from this environment (re-test from your Mac):** OSM/Geofabrik, UN Comtrade, UNCTADstat (LSCI), World Bank CPPI annex, NGA WPI, Open-Meteo/Copernicus, aisstream.io, GFW.

### Rejected datasets

Raw public AIS (MarineCadastre and Danish AIS are the wrong geography; aisstream.io has thin coverage and no history; GFW is fishing-focused and non-commercial). Carrier schedule APIs (no redistribution). Full freight-index series (licensed; dated headline quotes only). LINER-LIB and berth-allocation instances (synthetic, off-target). Kaggle/HF supply-chain sets such as DataCo (synthetic or unclear provenance). Also **excluded from capacity or throughput use**: LSCI (an index, not capacity) and CPPI (vessel time, not dwell; 2024 data).

### Proposed core features

1. Response Lab: P0–P6 (+P2b) on matched scenarios; paired CIs; frontier (mean vs CVaR); truck-slot shadow value; four stress tests; per-SKU service.
2. Domino ledger with Follow one box: 10 Hormuz-specific stages, a visible REAL→SIMULATED boundary, assumption drawer, "show the maths".
3. Observatory: weekly chokepoint small multiples, robust z detection, Red Sea holdout scorecard, UAE port-call substitution panel (calls, not TEU), corridor status table, data-freshness badge.
4. 60-second Story with a corrected Hormuz hero statement.
5. Method: provenance legend, limitations, sources with snapshot date, three-arm AI evaluation results, downloads (Excel, SQL, CSV).

### Deferred features

Planner's War Room as a separate view (fold it into the manifest table). Disruption Replay animation. Network Vulnerability Map. Capacity auction lab. Value-of-reopening-information extension. DuckDB-WASM SQL explorer. Serverless live LLM proxy. Weather-delay module. Comtrade exposure chart. Lost-sales variant as default. Multi-DC network effects. Emissions.

### Mathematical methods requiring approval

| Method | Decision needed |
|---|---|
| Robust z-score detection with trailing 7-day mean; $k = 3$, $m = 3$; same-window prior-year baseline | Approve thresholds **before** holdout |
| PELT (ruptures) for labelling only, with penalty sensitivity | Approve "labelling only" use |
| Capacitated allocation MIP (PuLP + HiGHS) | Approve formulation and the importer-only lever set |
| SAA (S = 300, seed 7) and CVaR90 (Rockafellar–Uryasev) | Approve risk measure and α |
| Monte Carlo evaluation (N = 10,000, seed 2026, CRN, paired CIs) | Approve separation of seeds |
| Safety stock with lead-time variance, as forward-looking context only | Approve as supporting, checked by Monte Carlo |
| Penalty derivation (margin + customer-loss probability) replacing invented penalties | **Approve method** |
| Pre-registered acceptance criteria (i)–(iv) | Approve wording and thresholds |

### Assumptions requiring domain review

These need review by real practitioners, not AI:

- COD acceptance probability, fee and approval time for UAE east-coast ports.
- Bonded truck rate and slot availability from Khor Fakkan/Fujairah to KEZAD.
- Extra handling, customs and document costs.
- The WAIT and KF arrival-week distributions.
- The P2 rule of thumb (how planners actually prioritise).
- Shortage-cost logic and holding rate.
- Air-freight rate and allotment in a crisis.
- FOB as the default Incoterm.
- Free-time and storage terms in practice.
- Road distances (Khor Fakkan/Fujairah → KEZAD).
- Whether Etihad Rail is a realistic option for a mid-sized importer.

### Unresolved risks

| Risk | Severity | Mitigation |
|---|---|---|
| PortWatch licence prohibits redistribution of derived series | High | Read terms in Phase 0; fall back to showing only aggregated charts with attribution |
| PortWatch lag or paused updates undermine "current" claims | Medium | Freshness badge; dated snapshot; cross-reference UKMTO/IMO figures |
| AIS undercount in Hormuz distorts the 2026 holdout | Medium | Treat 2026 as a qualitative live test; Red Sea is the formal holdout |
| 2026 facts change (reopening, new corridors, regime withdrawal) | Medium | Snapshot and versioned re-freeze; model regime continuity as a risk |
| Invented costs/penalties drive conclusions | High | Sensitivity analysis; practitioner review; penalty method |
| Scope creep (GNM pattern: 12 views, ~60 tests) | High | Five chapters; MVP gate; deliverables merged |
| Secondary-source errors (Wikipedia, vendor blogs) | Medium | Verify against primary sources before publication |
| LLM evaluation lacks human raters | Medium | Recruit 2 raters, or report automated metrics only and say so |
| Visual overlap with GNM (mono font) | Low-Medium | Design decision below |

### Design decisions requiring approval

1. **Data font:** keep IBM Plex Mono (shared with *Grounded No More*), or switch. **Recommendation:** evaluate DM Mono first, then JetBrains Mono. Space Mono is a third option. All three are **unverified** for licence and size.
2. **Hero statement and map:** replace the draft "6,000 extra nautical miles" and the Suez-vs-Cape hero with a Hormuz / east-coast-bypass statement and map.
3. **Status colour set B** (deep steel / signal yellow / port plum / harbour blue + glyphs). Brand orange is never used for status.
4. **Provenance encoding** by line and fill pattern plus mono badges, never by colour.
5. **Orange usage rules:** never as text on light surfaces; Burnt Signal for links; Graphite labels on Orange buttons.
6. **Default narrative mode:** Follow one box, with the ledger as the analytical toggle.
7. **Basemap:** self-hosted PMTiles extract, or Natural Earth GeoJSON only.
8. **Illustration projection:** true isometric or 2:1 pixel isometric (choose one).

### Minimum conditions before coding begins

1. **Re-test data access from your own Mac.** At minimum PortWatch (with paging and `min(date)`) and OSM. Read and record the PortWatch terms, and establish why the newest record was ~7 weeks old.
2. **Freeze a dated source snapshot.** Create `sources.csv` with URL, as-of date and retrieval date for every figure used, and resolve or flag the conflicting figures listed in Sections 3.1 and 4.1.
3. **Pre-register.** Write `preregistration.yaml` with the detection thresholds and windows, the P2 (and P2b) rules, penalty method, seeds, acceptance criteria (i)–(iv) and the AI decision rule, and commit it before any holdout run.
4. **Approve the narrowed scope** (five chapters, importer-only levers, MVP definition) and the revised research question.
5. **Make the design decisions above**, at least the data font and the hero statement.
6. **Send the five practitioner questions** (Section 23.6) to at least two real people. Coding may start before replies arrive, but the decision model cannot be called "reviewed" until they do.

---

## Final recommendation: **CONDITIONAL GO**

**Why not NO-GO.** The project rests on a real, current, UAE-centric event, the Hormuz closure since 28 February 2026, with well-documented operational responses. Its upstream signal comes from a free dataset that was **actually tested** and that shows the disruption clearly: Hormuz `n_total` was 4 on 10 October 2026 against 69 a year earlier. The decision problem, allocating scarce truck and air capacity across inbound containers and SKUs, is the right size, sits inside the importer's authority, and maps onto the skills that UAE planner and analyst adverts actually ask for. A small, hand-verifiable worked case has been run. It already produces honest, interview-grade insights: weak baselines exaggerate, the flaw of averages, the value of the marginal truck slot, and risk-aware plans that tie the rule in the tail. The project also adds capabilities missing from your portfolio: LP/MIP, recurring public data, change-point detection, real route geometry, and an evaluated LLM layer.

**Why not an unconditional GO.** Four things are not yet safe to build on:

- **Data rights and freshness.** The PortWatch licence and its ~7-week lag are unresolved, and every other source is untested from your machine.
- **Assumptions drive the answer.** Costs, penalties and the baseline rule are assumptions, and they would determine what the decision layer recommends. The rule especially needs fair, pre-registered treatment and practitioner input.
- **The brief's premises need correcting first.** Suez is not the corridor for Asia→UAE, and the importer does not route ships.
- **Repeat risks from *Grounded No More*.** Scope creep and visual overlap are both live risks if they are not decided up front.

**What "conditional" means in practice.** Satisfy the six minimum conditions above (roughly 10–20 hours of Phase 0 work). Then begin Phase 1. Treat the optimiser's ~16% modelled edge over a competent rule, with no tail advantage, as the **honest expected headline**, not something to improve on by retuning. If Phase 0 shows that PortWatch cannot be redistributed in any form, the project remains viable, but the Observatory must shrink to attributed charts and the verdict should be revisited.
