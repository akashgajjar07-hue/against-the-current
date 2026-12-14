// One chart family: every D3 chart takes its palette and axis style from here (values mirror css/tokens.css).
export const C = Object.freeze({
  navy: "#123746", ink: "#253C48", muted: "#4A6572", line: "#D5E1E7", water: "#DCECF0", ground: "#F5F9FB",
  surface: "#FFFFFF", positive: "#007C83", warning: "#B84316", highlight: "#F97316", mist: "#9FB9C6", gold: "#B8963E",
});

/** Light gridlines, no domain lines, tabular mono numbers. Call after the axes are drawn. */
export function styleAxes(svg) {
  svg.selectAll(".domain").attr("stroke", "none");
  svg.selectAll(".tick line").attr("stroke", C.line);
  svg.selectAll(".tick text").attr("fill", C.muted).style("font-variant-numeric", "tabular-nums");
  return svg;
}
