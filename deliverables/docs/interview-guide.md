# Practitioner interview guide

> **Provenance.** Meridian Gulf Trading LLC (KEZAD, Abu Dhabi) is a FICTIONAL importer. All its inputs (containers, stock, costs, capacities, probabilities) are ASSUMED; every result below is SIMULATED. Differences between policies are simulated cost differences on an invented case, **not savings**.

**Purpose.** Test the assumptions that decide the model's answer, with people who make these calls: freight forwarders,
importer logistics managers, carrier customer-service desks and customs brokers in the UAE. We are not asking anyone to
validate results, and we never present the simulated differences as savings.

**Format.** About half an hour, video or phone. Ask permission before recording; offer anonymity; share no confidential
information about the interviewee's company in any output. Notes go in `decision-gap-journal.md` (anonymised).

## 0. Opening (2 min)
- Who we are, what the project is (a research publication on an invented importer), how notes will be used.
- "What does your role involve when a route like Hormuz becomes unreliable?"

## 1. Carrier refusal of change-of-destination requests (ask first; 10 min)
Why first: in the model, whether refusals happen per vessel or one box at a time decides whether the optimiser helps.
With independent refusals it stops being materially better at q = 0.2-0.4 (Case A); with per-vessel refusals it
stays materially better at every q.
1. When an importer asks the carrier to change destination to Khor Fakkan or Fujairah, how often is it refused? Has that changed during the disruption?
2. Is the decision made per container, per bill of lading, or per vessel call? If one box on a vessel is refused, are the others?
3. How long does the answer take? Can a request be withdrawn or resubmitted?
4. What does a refusal cost: fees already paid, storage, a later arrival?
5. Do carriers ever impose discharge at an east-coast port without being asked? How is that communicated?

## 2. Where is the box? (eligibility; 5 min)
6. Which states matter in practice: not shipped, loaded, waiting outside the strait, already inside the Gulf, discharged? Which of them still allow a diversion?
7. Once a vessel is inside the Gulf, is a change of destination ever realistic?

## 3. Inland capacity (5 min)
8. How many bonded truck slots from Khor Fakkan to KEZAD can a mid-sized importer realistically secure in a week? Who allocates them?
9. Does the Etihad Rail freight service change that calculation yet?

## 4. Air freight and purchase orders (5 min)
The model's air freight goes to zero if air-freighted units are charged at purchase value, and comes back only when they
fully replace a future order.
10. When you fly stock in a disruption, does it replace a later sea order, or is it extra stock?
11. What air allotment is realistic per week (the model assumes 1,200 kg), and at what rate?

## 5. How the decision is actually made (5 min)
12. Who decides which containers to divert, and on what information? A spreadsheet, a rule of thumb, a call with the forwarder?
13. How often is the decision revisited?
14. Which shortages hurt most: a key customer, a project deadline, a contract penalty?

## 6. Signals (3 min)
15. Which signals do you watch (carrier advisories, port notices, AIS-based data such as IMF PortWatch)? How quickly do you act on them?

## 7. Close (2 min)
- "What did we not ask that we should have?"
- Ask whether they would review a short summary of how their answers changed the assumptions (no results claims).

## Interviewer checklist
- [ ] Say the importer is fictional and results are simulated.
- [ ] Ask the refusal questions before anything else.
- [ ] Record answers as assumptions to test, not as validation.
- [ ] Never quote a number from the model as a saving.
