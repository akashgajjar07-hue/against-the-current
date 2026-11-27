# LinkedIn post: DRAFT, NOT PUBLISHED

> Status: draft for Akash Gajjar to edit and decide on. It has not been posted and must not be posted by any
> automated process. Check every number against `engine/RESULTS.md` before use.

---

When a trade route breaks, should an importer trust an optimiser or a planner's rule of thumb?

For *Against the Current* I built a decision model for a fictional UAE importer facing the 2026 Strait of Hormuz
disruption: which containers to divert to Khor Fakkan, what to air-freight, and what happens when carriers say no.

What I found (importer FICTIONAL, inputs ASSUMED, results SIMULATED; not savings):
- With every diversion request accepted, a stochastic optimiser beat the better planner rule by 12.48% in mean simulated cost.
- If carriers refuse requests independently, that edge was no longer material from roughly q = 0.2 (Case A).
- If they refuse per vessel, it stayed materially better (about 6-12% in Case A).
- Against tests I registered before seeing any result, no optimiser passed: 16 of 16 primary cells failed.

The most useful question for a real importer turned out not to be "which algorithm?" but "how does your carrier decide
on change-of-destination requests?"

Maritime data: Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform). Code drafted with AI assistance; framing, assumptions and
interpretation are mine. [TODO(Akash): confirm this sentence matches contributions.md before posting.]

[TODO(Akash): link to the site and repository]
