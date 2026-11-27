# Competitive and academic landscape: maritime and supply chain disruption intelligence (as of 27 Nov 2026)

Scope: commercial products (part A) and academic literature (part B) relevant to "Against the Current", a portfolio project that traces a maritime disruption through a UAE port, inland transport and inventory exposure for a fictional importer, and compares four response policies (wait, reroute via east-coast port plus road/rail, expedite, protect with inventory).

**CRITICAL CONTEXT FOUND DURING RESEARCH (read first):** The Strait of Hormuz was effectively closed in 2026 during an Iran conflict. Most carriers suspended Gulf bookings. Khor Fakkan and Fujairah on the UAE east coast became the main UAE sea gateways, and cargo moved overland to the Gulf-side markets. This is the real version of the project's "reroute via east-coast port plus road/rail" policy. The project should be built around it, or at least acknowledge it explicitly. A fictional Red Sea-only scenario would look out of date to an Abu Dhabi hiring manager in late 2026.

---

## Q0. Real-world 2026 context: the Hormuz closure and the UAE east-coast ports

### Takeaway
In 2026 the reroute policy stopped being hypothetical. Khor Fakkan's weekly container volume rose about 25x, truck movements rose about 70x, and carriers built overland land-bridges via the UAE east coast. Public reporting gives volumes and congestion snapshots, but almost no cost or transit-time figures. That gap is where an educational model can add value.

### Cited Findings
- Reuters (6 May 2026, via gCaptain): Fujairah and Khor Fakkan "now handle the bulk of UAE seaborne trade", replacing western Gulf terminals where ships were stranded after the "effective closure" of Hormuz linked to the Iran war — [gCaptain/Reuters](https://gcaptain.com/gulfs-fragile-trade-lifeline-hangs-on-two-eastern-uae-ports/)
- Khor Fakkan weekly container volume rose from about 2,000 to about 50,000 (roughly 25x). Container vessel calls nearly quadrupled. Trucks went from about 100/day to about 7,000/day, and the operator hired 900 people in two weeks — [gCaptain/Reuters](https://gcaptain.com/gulfs-fragile-trade-lifeline-hangs-on-two-eastern-uae-ports/)
- Congestion snapshot: Khor Fakkan had 6 container ships at berth and 10 waiting. Fujairah had 2 at berth and 1 waiting, and began regularly accepting container vessels for the first time — [gCaptain/Reuters](https://gcaptain.com/gulfs-fragile-trade-lifeline-hangs-on-two-eastern-uae-ports/)
- Drone attacks hit Fujairah energy infrastructure on 14 March and 4 May 2026. The IRGC published a map appearing to extend its control zone along the UAE east coast, so the bypass ports carry their own risk — [gCaptain/Reuters](https://gcaptain.com/gulfs-fragile-trade-lifeline-hangs-on-two-eastern-uae-ports/)
- Gulftainer plans a 100+ ha dry port at Al Dhaid, about 50 km from Khor Fakkan, with a first phase costing over USD 100M, jointly with the Sharjah government — [gCaptain/Reuters](https://gcaptain.com/gulfs-fragile-trade-lifeline-hangs-on-two-eastern-uae-ports/)
- 25 Mar 2026: Cosco resumed accepting bookings into the UAE, Saudi Arabia, Bahrain, Qatar, Kuwait and Iraq, apparently without sending ships into the Gulf. Cargo is discharged at Fujairah and moved overland, mirroring an earlier CMA CGM arrangement. Gulftainer/Mawani run a Khor Fakkan to Sharjah to Dammam feeder. "Most other leading container lines have suspended Gulf bookings." No surcharge or transit-time figures were given — [Maritime Executive](https://maritime-executive.com/article/ocean-carriers-adapt-to-hormuz-shutdown-with-overland-routes)
- Other coverage, seen in search results only (not fetched): "Container shipping diversions surge 360% amid Hormuz closure" ([gCaptain](https://gcaptain.com/container-shipping-diversions-surge-360-amid-hormuz-closure/)); "Hormuz closure dents DP World earnings" (13 Aug 2026, [Semafor](https://semafor.com/article/08/13/2026/hormuz-closure-dents-dp-world-earnings)); "Trucks have become the Gulf's logistics stopgap" (11 Mar 2026, [Semafor](https://www.semafor.com/article/03/11/2026/trucks-have-become-the-gulfs-logistics-stopgap)); "UAE–Oman trade corridors vital... as Hormuz remains closed" (22 May 2026, [The National](https://www.thenationalnews.com/business/economy/2026/05/22/uae-oman-trade-corridors-vital-for-transport-of-essential-cargo-as-hormuz-remains-closed/)); "paint by plane" knock-on effects (17 Jun 2026, [The National](https://www.thenationalnews.com/news/uae/2026/06/17/cars-in-colombo-and-paint-by-plane-the-knock-on-effects-of-the-hormuz-blockade/))
- Schedule reliability context: Sea-Intelligence GLP reported global schedule reliability of 50.6% in Sep 2026, after three monthly declines totalling 14.8 pp from a May peak of 64.5%. Average delay for late vessels was 6.65 days. None of the 13 top carriers improved year-on-year — [FreshPlaza, 29 Oct 2026](https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/)

### Inferences
- The project's policies map directly onto 2026 practice. "Wait" means holding for Jebel Ali/Khalifa to reopen. "Reroute" means Khor Fakkan/Fujairah plus trucking. "Expedite" includes air (paint by plane). "Protect" means inventory buffers. Framing the project as a stylised replay of the 2026 Hormuz case with a fictional importer and synthetic numbers is both timely and defensible.
- Reroute is not risk-free in the model. East-coast berth queues (6 at berth and 10 waiting at one snapshot), trucking surge capacity and security incidents should all be stochastic inputs.
- Note that the inbound delay distribution (mean late-arrival delay of about 6.65 days in Sep 2026) is already heavy before any local disruption.

### Gaps
- Exact closure start date, whether Hormuz had reopened by Nov 2026, and current status. Not confirmed in fetched sources. The main session should verify this before publishing.
- No fetched source gave trucking costs, surcharges or door-to-door transit times for Khor Fakkan to Abu Dhabi/Dubai. Etihad Rail's freight role in the reroute was not covered in fetched articles.

---

## Q1. Commercial products: what they do, data they rely on, AI claims

### Takeaway
Vendors have converged on "agentic AI on top of a proprietary data network". Their moats are the data (carrier integrations, AIS reception, crowdsourced rates, customs/PCS transactions) and the enterprise integration, not the algorithms. Every major visibility and planning vendor launched named AI agents between Oct 2025 and May 2026.

### Cited Findings

**Visibility / execution**
- **project44** (8 Apr 2026, decision44): launched six AI agents. Freight Procurement; Disruption Management ("monitors global events in real time, maps their effect on a shipper's network" and starts responses); Network Operations; Exceptions Management; Slot Booking; Carrier Onboarding. Calls itself "the Decision Intelligence Platform" (platform name "Movement"). Claims 700M+ logistics events/day, 1.5B+ shipments/year, 1,000+ brands, and 259k–285k carriers (figures inconsistent within the same release). Ocean capabilities listed: container/RoRo/barge visibility, Port Intel (port congestion), Sailing Schedules, and Ports & Terminals (D&D costs) — [project44 press release](https://www.project44.com/press-releases/project44-launches-ai-agent-portfolio-at-decision44-built-on-a-decade-of-context-skills-and-orchestration/)
- project44 also acquired LunaPath.ai for AI agent orchestration (2026; headline seen in search only) — [FreightWaves](https://www.freightwaves.com/news/project44-acquires-lunapath-ai-a-key-step-toward-an-ai-native-supply-chain)
- **FourKites** (9 Feb 2026): launched Loft, an AI orchestration platform across enterprise systems. Sophie is an AI developer agent that turns natural-language requirements into automations. Digital workers: Tracy (execution), Sam (supplier collaboration), Alan (appointments). Decision reasoning is stored as "Agent Operating Procedures". Claims 500k+ trading partners in 176 countries, about 3–3.2M daily events and 200+ TMS/ERP/CRM integrations. No ocean features in that release — [Business Wire](https://www.businesswire.com/news/home/20260209627320/en/FourKites-Launches-Loft-AI-Platform-to-Orchestrate-Enterprise-Systems-with-Real-World-Intelligence)
- FourKites also launched an "Agentic Ocean Booking Platform" (4 May 2026; headline only) — [Business Wire](https://www.businesswire.com/news/home/20260504510211/en/)

**Maritime data / AIS**
- **Kpler / MarineTraffic:** Kpler bought MarineTraffic and FleetMon ([Maritime Executive](https://www.maritime-executive.com/article/kpler-buys-marinetraffic-and-fleetmon-consolidating-ais-tracking)) and completed its acquisition of Spire Maritime, the satellite AIS business, on 25 Apr 2025 ([Kpler](https://www.kpler.com/blog/kpler-completes-acquisition-of-spire-maritime-strengthening-maritime-intelligence-capabilities); deal value reported around USD 241M by secondary sources). Q1 2026 updates added a Vessel Risk Indicator, an AIS Historical API, and Container Intelligence API v1.3.0 with terminal congestion metrics (average waiting/stay times, vessels at berth). Its AI is marketed as "built on 15 years of proprietary data" — [Kpler blog, 2 Mar 2026](https://www.kpler.com/blog/maritime-product-updates-smarter-risk-signals-stronger-apis-faster-mobile-experience)
- **Windward:** Windward was not acquired by Kpler. FTV Capital completed a take-private of Windward, which delisted from LSE AIM ([FTV Capital, 18 Mar 2025](https://ftvcapital.com/2025/ftv-capital-completes-acquisition-of-maritime-ai-leader-windward/)). Deal value was about USD 216M per [UKTN](https://www.uktech.news/ai/maritime-ai-firm-windward-bought-by-ftv-capital-in-216m-deal-20241224), while a TradeWinds headline cited a USD 271M bid, so figures differ by source and date. Windward positions itself as "the leading Maritime AI™ company", offering risk/compliance and operations analytics with GenAI-enhanced decision support. Customers include supermajors, forwarders, port authorities, banks, insurers and governments — [FTV Capital](https://ftvcapital.com/2025/ftv-capital-completes-acquisition-of-maritime-ai-leader-windward/)
- **Sea-Intelligence:** the monthly GLP report (issue 182, 120 pages) covers schedule reliability across 34 trade lanes and 60+ carriers. Its data is proprietary, and press releases give headline numbers only — [FreshPlaza](https://www.freshplaza.com/asia/article/9887399/global-shipping-schedule-reliability-improves-to-50-6-in-september/); press releases archive at [sea-intelligence.com](https://sea-intelligence.com/press-room/400-global-schedule-reliability-drops-to-62-6-in-june-2026)

**Freight rates**
- **Xeneta** (13 Oct 2025): launched GenAI agents in early access (Spend Optimization, Supplier Optimization, Capacity Planning), Integrated Rate Management, and an Indexing Solution / Index Live Contract Manager for index-linked contracts. It acquired eeSea (service-level data) in 2025 — [Cyprus Shipping News](https://cyprusshippingnews.com/2025/10/13/xeneta-launches-integrated-rate-management-ai-agents-and-indexing-solution-at-industry-summit/). Xeneta also offers an ML "Market Rate Outlook" ([Xeneta](https://www.xeneta.com/about-us/our-data/market-rate-outlook))
- **Freightos (FBX, Terminal):** only marketplace and reseller listings surfaced ([SoftwareOne listing](https://platform.softwareone.com/product/freightos-terminal/PCP-1343-2551)). No 2026 product announcement was verified this session.

**Planning (APS)**
- **Kinaxis** (17 Oct 2025): Maestro Agents analyse live data, flag issues and recommend next-best actions, with human-in-the-loop guardrails and reasoning per recommendation. Maestro Agent Studio followed on 5 Feb 2026 (composable agents), and an agent marketplace is planned for 2026 — [Business Wire 2025](https://www.businesswire.com/news/home/20251017746583/en/Kinaxis-Accelerates-Agentic-Era-for-Supply-Chain-Orchestration-with-the-Launch-of-Maestro-Agents); [Business Wire 2026](https://www.businesswire.com/news/home/20260205030346/en/Kinaxis-Introduces-Maestro-Agent-Studio-Unlocking-Next-Level-Decision-Making-Through-Composable-AI-Agents)
- **Blue Yonder** (19 May 2026, ICON): "Cognitive Solutions" and agents including an Inventory Ops Agent (explainable agentic ordering), dynamic constraint management, Commits Service (flags fulfilment risk and recommends actions) and a Fulfillment Sourcing Simulator. The release describes no transportation features. Claims 3,000+ customers — [Business Wire via FinancialContent](https://www.financialcontent.com/article/bizwire-2026-5-19-blue-yonder-launches-new-cognitive-solutions-and-ai-driven-innovations-at-icon-2026)
- **SAP IBP / S/4 TM, o9:** not verified this session (see Gaps).

**Risk intelligence**
- **Everstream, Resilinc, Interos:** only 2026 prediction reports and news surfaced. Interos.ai published a 2026 Predictions Report (21 Jan 2026, [Business Wire](https://secure.businesswire.com/news/home/20260121425844/en/interos.ai-2026-Predictions-Report-Finds-Supply-Chains-Are-the-Front-Line-of-a-New-Era-of-Global-Risk)). Everstream named trade policy and global divisions as top 2026 threats ([IndustryWeek](https://industryweek.com/supply-chain/news/55342958/everstream-analytics-global-divisions-and-trade-policy-pose-biggest-supply-chain-threats-for-2026)). Resilinc risk outlook: [Resilinc](https://resilinc.ai/in-the-news/global-supply-chain-risks-2026-and-beyond). Product capabilities were not verified from primary pages.

**Port community / terminal systems**
- **Maqta Gateway ATLP** (Abu Dhabi): the "official single window platform for trade in Abu Dhabi", launched May 2020 and operated by Maqta Gateway (AD Ports Group's digital arm) under ADDED. It covers customs inspection/clearance (over 70% of Abu Dhabi customs clearances via its module), 8 border crossings and over 100M transactions since inception (as of Jun 2023). No public data or API is mentioned — [Abu Dhabi Media Office, 14 Jun 2023](https://mediaoffice.abudhabi/en/technology/maqta-gateway-to-further-simplify-digital-trade-via-advanced-trade-and-logistics-platform)
- **DP World CARGOES:** CARGOES TOS+ went live at DP World Southampton ([Hellenic Shipping News](https://www.hellenicshippingnews.com/dp-world-southampton-completes-go-live-of-new-terminal-operating-system-cargoes-tos/)). DP World introduced a new PCS in the UK (CNS; [India Sea Trade News, Jul 2026](https://indiaseatradenews.com/dp-world-introduces-new-port-community-system-in-uk/)).
- **Navis N4:** a widely deployed TOS, e.g. at DP World Jeddah ([Port Technology](https://porttechnology.org/news/dp_world_jeddah_upgrades_to_navis_n4)). No 2026 AI claims were verified.
- **Tideworks, Portbase:** not verified this session.

### Inferences
- Pattern: (1) proprietary network data (carrier EDI/API, AIS terrestrial plus satellite, crowdsourced shipper rates, PCS/customs transactions), (2) ML ETA and congestion layers, (3) since 2025–26, LLM agents for exceptions, procurement and planning with "human-in-the-loop" and "explainability" claims. None of the releases publish accuracy metrics for disruption agents.
- Visibility vendors (project44, FourKites, Kpler) stop at "where is it and when will it arrive". APS vendors (Kinaxis, Blue Yonder) start from internal supply and demand. The connection between a port-level disruption, an inland corridor choice and SKU-level inventory exposure with explicit policy trade-offs is claimed in marketing ("maps their effect on a shipper's network") but not shown publicly. That makes it a legitimate space for an educational demonstration, not a novelty claim.

### Gaps
- SAP IBP / S/4HANA TM 2026 AI features, o9 (agents / "Digital Brain"), Tideworks, Portbase, Freightos FBX methodology, Everstream/Resilinc/Interos product details: not verified from primary pages within the tool budget. Do not assert specifics without checking.
- No vendor publishes validated accuracy for "disruption impact" predictions.

---

## Q2. What remains hard, where proprietary data is needed, and what an independent project can do

### Takeaway
The hard parts are data-bound: real-time multi-carrier container milestones, satellite AIS at scale, contracted rates and shipper inventory positions. An independent project should not compete on data. It should compete on transparent decision logic: explicit policy comparison under uncertainty, cost-of-delay versus cost-of-protection, time-to-survive versus time-to-recover, and an honest validation story.

### Cited Findings
- Static exposure is a poor predictor of realised loss because rerouting shifts delays to later port calls and dependent regions. That needs fleet-level, time-dynamic modelling — [Devetak, Verschuur & Klimek, arXiv 2606.13431 (2026)](https://arxiv.org/html/2606.13431)
- Knowing the reopening date reduced cumulative loss from 4.62 to 3.54 shipping days in a 50-day scenario. The value of information about disruption duration is quantifiable — [arXiv 2606.13431](https://arxiv.org/html/2606.13431)
- Hormuz is "non-reroutable". Losses rise superlinearly with duration (56-day closure: 2.54 shipping days of global net loss versus 0.74 for 28 days) — [arXiv 2606.13431](https://arxiv.org/html/2606.13431)
- Future-port ETA beyond the next call cannot use live AIS. Research reframes it as segment-duration forecasting with congestion proxies — [Liu et al., arXiv 2601.08013 (2026)](https://arxiv.org/abs/2601.08013)
- Kpler sells terminal congestion metrics (waiting/stay times) via a paid API, which confirms congestion data is a commercial product — [Kpler](https://www.kpler.com/blog/maritime-product-updates-smarter-risk-signals-stronger-apis-faster-mobile-experience)

### Inferences
- **Proprietary data required for:** live container milestones (carrier integrations), global satellite AIS at scale, contracted/spot rate benchmarks (Xeneta, Freightos), schedule reliability per service (Sea-Intelligence), UAE customs/PCS transactions (ATLP), shipper inventory/BOM data.
- **Feasible for an independent educational project:**
  1. A synthetic but calibrated importer (SKUs, demand, on-hand stock, safety stock) plus a stochastic lead-time model whose inputs are anchored to public numbers: GLP late-arrival delay of about 6.65 days, Khor Fakkan queue snapshots and truck surges from Reuters, Red Sea/Hormuz parameters from the papers.
  2. Monte Carlo policy comparison (wait / reroute / expedite / protect) on expected cost, stockout probability and CVaR, with sensitivity to disruption duration.
  3. A time-to-survive versus time-to-recover framing per SKU (Simchi-Levi).
  4. A value-of-information analysis: how much a better reopening-date estimate is worth (mirrors arXiv 2606.13431).
  5. Optionally, an LLM explainer that is only allowed to narrate solver/simulation outputs (OptiGuide pattern), with checks against hallucination.
- **Honest differentiation (no global novelty):** (a) UAE-specific corridor logic (Khalifa/Jebel Ali versus Khor Fakkan/Fujairah plus road/rail) grounded in 2026 events; (b) an end-to-end chain from port to corridor to inventory that most vendor demos keep in separate products; (c) transparent assumptions and a reproducible notebook, versus black-box vendor agents; (d) a decision memo written for an operations manager. Present it as "a transparent, reproducible decision model", not as "a better product than project44".
- Avoid claiming real-time AIS or ETA prediction accuracy unless using open AIS (e.g. regional open datasets). Any such claims should be labelled as illustrative.

### Gaps
- Availability and licensing of free AIS data for the Gulf of Oman / Arabian Gulf in 2026 was not researched here.

---

## Q3. Academic literature (verified citations)

### Takeaway
There is a strong, recent and directly relevant literature: chokepoint systemic risk (Verschuur et al. 2023, 2025, 2026), Red Sea/Hormuz trade and inflation effects (Banque de France and Dallas Fed working papers, 2026), ripple-effect and TTR/TTS resilience (Ivanov & Dolgui; Simchi-Levi et al.), AIS-based congestion and ETA ML, and LLM-for-optimisation (OptiGuide, OptiBench). Each citation below was verified this session unless flagged.

### Cited Findings

**Maritime network resilience / chokepoints**
- Verschuur, J., Lumma, J. & Hall, J.W. (2025). Systemic impacts of disruptions at maritime chokepoints. *Nature Communications* 16, 10421. DOI: [10.1038/s41467-025-65403-w](https://doi.org/10.1038/s41467-025-65403-w). Finds expected trade disrupted at chokepoints of about USD 192bn/yr, losses of about USD 10.7bn/yr plus about USD 3.4bn/yr from higher freight costs, dominated by Suez and Bab el-Mandeb — [Oxford Martin](https://www.oxfordmartin.ox.ac.uk/publications/systemic-impacts-of-disruptions-at-maritime-chokepoints)
- Verschuur, J., Koks, E.E. & Hall, J.W. (2023). Systemic risks from climate-related disruptions at ports. *Nature Climate Change* 13, 804–806. DOI: [10.1038/s41558-023-01754-w](https://doi.org/10.1038/s41558-023-01754-w). Covers 1,320 ports and finds about USD 81bn of trade and at least USD 122bn of economic activity at risk per year — [Oxford Martin](https://www.oxfordmartin.ox.ac.uk/publications/systemic-risks-from-climate-related-disruptions-at-ports)
- Devetak, M., Verschuur, J. & Klimek, P. (2026, preprint). Adaptive rerouting reshapes impacts of maritime chokepoint disruptions. arXiv:2606.13431. An agent-based model of 35,954 ships and 1,651 ports. Finds about 3.0% of global arrivals lost per Suez closure day, roughly additive closure costs, superlinear Hormuz losses and value in knowing the reopening date — [arXiv](https://arxiv.org/html/2606.13431). *Preprint, not peer-reviewed.*
- Verschuur et al., port disruptions from natural disasters (earlier work, OPSIS) — [OPSIS page](https://opsis.eci.ox.ac.uk/publication/verschuur-1/) (citation details not fetched)

**Red Sea / chokepoint economics (central bank working papers)**
- Brockhaus, C.P., Hinz, J. & Serfaty, C. (2026). Navigating Shocks: The Ripple Effects of Shipping Route Closures. Banque de France WP no. 1057 (6 Aug 2026). Red Sea transits fell about two-thirds. Suez-dependent sea trade fell more than 10% and recovered within months. Turkish firms' air share of exports rose up to 1.4 pp (a modal shift to air). In a hypothetical Hormuz fee scenario, Hormuz-transiting trade falls 60% and Qatar loses 3.9% of real income — [Banque de France](https://www.banque-france.fr/en/publications-and-statistics/publications/navigating-shocks-ripple-effects-shipping-route-closures)
- Reyes-Heroles, R. & Zhou, X. (2026). Maritime Chokepoint Disruptions, Trade and U.S. Inflation. Federal Reserve Bank of Dallas WP 2638 (9 Nov 2026). A major chokepoint disruption raises US consumer prices about 0.2% for nearly two years, mainly through core prices, passing through freight rates, then import prices, then PPI. Assesses the 2023 Red Sea crisis and the 2026 Hormuz closure — [Dallas Fed](https://www.dallasfed.org/research/papers/2026/wp2638)
- Bank of Israel, "The impact of Houthi attacks on international trade" (PDF, date not verified) — [BoI](https://boi.org.il/media/2ywp2drb/the-impact-of-houthi-attacks-on-international-trade.pdf); VoxEU column "Shipping disruptions in the Red Sea: local shock, global impact" — [VoxEU](https://VoxEU.org/voxeu/columns/shipping-disruptions-red-sea-local-shock-global-impact) (seen in search, not fetched)

**Port congestion prediction / ETA**
- Peng, W., Bai, X., Yang, D., Yuen, K.F. & Wu, J. (2023). A deep learning approach for port congestion estimation and prediction. *Maritime Policy & Management* 50(7), 835–860. DOI: 10.1080/03088839.2022.2057608. Uses AIS for 3,957 container ships at the top 20 ports, DBSCAN berth/anchorage detection, hourly congestion metrics and an LSTM. Adding congestion propagation improves sequence prediction — [IDEAS/RePEc](https://ideas.repec.org/a/taf/marpmg/v50y2023i7p835-860.html)
- Liu, N., He, F., Tang, X. & Wang, Y. (2026, preprint). Beyond the Next Port: A Multi-Task Transformer for Forecasting Future Voyage Segment Durations. arXiv:2601.08013. A transformer that jointly predicts segment durations and port congestion beats GBMs by 7.03% MAE / 39.49% MAPE — [arXiv](https://arxiv.org/abs/2601.08013)
- AIS-based tanker/cargo ETA in narrow waterways, *J. Marine Science and Engineering* (Jan 2024) — [DOAJ](https://doaj.org/article/480969b91c3f40a7b6533055182dd576) (authors not fetched)

**Disruption propagation / resilience metrics**
- Ivanov, D. & Dolgui, A. (2021, online 2020). OR-methods for coping with the ripple effect in supply chains during COVID-19 pandemic. *International Journal of Production Economics* 232, 107921. DOI: 10.1016/j.ijpe.2020.107921. Reviews 40 quantitative studies at network, process and control levels. Identifies "disruption tails" from backlogs after recovery begins, and argues adaptation capability matters most — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7491383)
- Simchi-Levi, D., Schmidt, W., Wei, Y., Zhang, P.Y., Combs, K. et al. (2015). Identifying Risks and Mitigating Disruptions in the Automotive Supply Chain. *Interfaces* 45(5), 375–390. DOI: [10.1287/inte.2015.0804](https://pubsonline.informs.org/doi/references/10.1287/inte.2015.0804). Ford case. Introduces the time-to-recover (TTR) based risk exposure model, showing that low-spend suppliers can carry high risk — [MIT DSpace](https://dspace.mit.edu/handle/1721.1/101782); [RePEc](https://econpapers.repec.org/RePEc:inm:orinte:v:45:y:2015:i:5:p:375-390). (Finding summary based on the paper's well-known framing. Abstract not fetched this session.)
- MIT News (2022) on companies using Simchi-Levi's TTR/TTS stress test — [MIT News](https://news.mit.edu/2022/companies-use-mit-research-identify-respond-supply-chain-risks-0615)

**AI / LLM-assisted supply chain decision-making**
- Microsoft Research (2023). Large Language Models for Supply Chain Optimization (OptiGuide). arXiv:2307.03875. An LLM translates planner what-if questions into solver/code changes and explains outcomes without exposing proprietary data to the LLM. Reported in Azure supply chain planning — [arXiv](https://arxiv.org/abs/2307.03875v2); [MSR blog](https://www.microsoft.com/en-us/research/blog/optiguide-genai-for-supply-chain-optimization/). (Author list not re-verified this session. Commonly cited as Li, Mellou, Zhang, Pathuri & Menache.)
- OptiBench Meets ReSocratic: Measure and Improve LLMs for Optimization Modeling, arXiv:2407.09887. A benchmark showing LLMs make modelling errors when formulating optimisation problems. Relevant to hallucination risk — [arXiv](https://arxiv.org/html/2407.09887v4) (abstract not fetched)

### Inferences
- The strongest anchors for the project: Verschuur et al. (2025) for the macro chokepoint framing; Devetak et al. (2026) for "duration and reopening information matter" and Hormuz superlinearity; Brockhaus et al. (2026) for modal shift to air (the expedite policy); Simchi-Levi TTR/TTS for SKU exposure; Ivanov & Dolgui for "disruption tails" (post-reopening congestion means the "wait" policy is costlier than it looks); OptiGuide for "the LLM explains, the solver decides".
- IMF: no IMF working paper specifically on Red Sea rerouting effects on prices/inventory was found in two searches. The central bank papers above (BdF, Dallas Fed) are the best verified substitutes.

### Gaps (candidates to verify before citing — NOT verified this session)
- Classic stochastic lead-time safety stock (e.g. Eppen & Martin 1988, *Management Science*), intermodal/multimodal planning reviews (e.g. SteadieSeifi et al. 2014, *EJOR*), Notteboom's port-system and port-resilience work, Ivanov's IJPR 2018 ripple-effect review (RePEc lists IJPR 56(1–2):414–430, [link](https://ideas.repec.org/a/taf/tprsxx/v56y2018i1-2p414-430.html), but the exact title and authors were not confirmed), and stochastic programming for logistics network design. These are likely real, well-known works, but details were not fetched. Verify DOIs before use.
- IMF working papers on the Red Sea: none found. The IMF PortWatch platform (IMF plus Oxford) is likely relevant but was not verified this session.
- The Simchi-Levi HBR article ("From superstorms to factory fires", 2014) was not verified this session.
