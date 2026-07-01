export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export interface CalculatePayload {
  monthly_basic: number;
  monthly_hra: number;
  monthly_special_allowance: number;
  city_type: "metro" | "non_metro";
  rent_paid_monthly: number;
  existing_80c_investment: number;
  existing_80d_investment: number;
}

export interface RegimeSummary {
  taxable_income: number;
  tax_payable: number;
  take_home_annual: number;
  standard_deduction: number;
}

export interface CalculateResponse {
  old_regime: RegimeSummary;
  new_regime: RegimeSummary;
  recommendation: string;
  savings_amount: number;
  hra_exemption_applied: number;
  calculation_id: number;
  financial_year: string;
}

export async function calculateTax(
  payload: CalculatePayload
): Promise<CalculateResponse> {
  const res = await fetch(`${API_BASE}/v1/calculate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || "Calculation failed");
  }
  return res.json();
}

export async function explainTax(
  calculationId: number,
  question: string
): Promise<{ answer: string; cited_sections: string[] }> {
  const res = await fetch(`${API_BASE}/v1/explain`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ calculation_id: calculationId, question }),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || "Explanation failed");
  }
  return res.json();
}
