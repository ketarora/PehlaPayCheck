const formatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

export function inr(value: number): string {
  return formatter.format(value);
}

export function inrMonthly(annual: number): string {
  return `${formatter.format(Math.round(annual / 12))}/mo`;
}

export function regimeLabel(key: string): string {
  return key === "new_regime" ? "New Regime" : "Old Regime";
}
