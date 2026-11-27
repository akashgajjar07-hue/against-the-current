// Readers for the columnar PortWatch signal files. null = no observation (a gap), never zero.
export function signalSeries(file, portid, field) {
  const dates = file.data.dates;
  const s = file.data.series.find((x) => x.portid === portid);
  if (!s) throw new Error(`series ${portid} missing`);
  const vals = s.values[field];
  const ma7 = s.ma7?.[field] ?? null;
  const rows = dates.map((d, i) => ({ date: d, t: new Date(`${d}T00:00:00Z`), value: vals ? vals[i] : null, ma7: ma7 ? ma7[i] : null }));
  return {
    name: s.name, portid, field, rows,
    lastObserved() {
      for (let i = rows.length - 1; i >= 0; i--) if (rows[i].ma7 != null) return rows[i];
      return null;
    },
    since(iso) { return rows.filter((r) => r.date >= iso); },
  };
}

// Mean of the 7-day mean across 2019–2022 for the same day-of-year window (±3 days).
// Derived in the browser from REAL values; labelled DERIVED wherever shown.
export function baselineSamePeriod(series, isoDate, years = [2019, 2020, 2021, 2022], halfWindow = 3) {
  const md = isoDate.slice(5);
  const vals = [];
  const used = new Set();
  for (const y of years) {
    const centre = new Date(`${y}-${md}T00:00:00Z`);
    if (Number.isNaN(centre.getTime())) continue;
    for (const r of series.rows) {
      const dd = Math.abs((r.t - centre) / 86400000);
      if (dd <= halfWindow && r.ma7 != null) { vals.push(r.ma7); used.add(y); }
    }
  }
  if (!vals.length) return null;
  return { mean: vals.reduce((a, b) => a + b, 0) / vals.length, years: used.size };
}
