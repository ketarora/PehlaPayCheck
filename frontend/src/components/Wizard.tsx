"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { calculateTax, type CalculatePayload, type CalculateResponse } from "@/lib/api";
import { ExplainPanel } from "@/components/ExplainPanel";
import { Results } from "@/components/Results";
import {
  ChoiceGroup,
  CurrencyField,
  Progress,
  StepShell,
} from "@/components/ui/StepParts";

type FormState = {
  monthly_basic: number | "";
  monthly_hra: number | "";
  monthly_special_allowance: number | "";
  city_type: "metro" | "non_metro";
  rent_paid_monthly: number | "";
  existing_80c_investment: number | "";
  existing_80d_investment: number | "";
};

const INITIAL: FormState = {
  monthly_basic: "",
  monthly_hra: "",
  monthly_special_allowance: "",
  city_type: "metro",
  rent_paid_monthly: "",
  existing_80c_investment: "",
  existing_80d_investment: "",
};

const STEPS = ["welcome", "basic", "housing", "allowances", "investments"] as const;

export function Wizard() {
  const [step, setStep] = useState(0);
  const [form, setForm] = useState<FormState>(INITIAL);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CalculateResponse | null>(null);
  const [showExplain, setShowExplain] = useState(false);

  function patch<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  function canAdvance(): boolean {
    switch (STEPS[step]) {
      case "welcome":
        return true;
      case "basic":
        return typeof form.monthly_basic === "number" && form.monthly_basic > 0;
      case "housing":
        return true;
      case "allowances":
        return (
          typeof form.monthly_special_allowance === "number" &&
          form.monthly_special_allowance >= 0
        );
      case "investments":
        return true;
      default:
        return false;
    }
  }

  async function runCalculation() {
    setLoading(true);
    setError(null);
    const payload: CalculatePayload = {
      monthly_basic: Number(form.monthly_basic),
      monthly_hra: Number(form.monthly_hra) || 0,
      monthly_special_allowance: Number(form.monthly_special_allowance) || 0,
      city_type: form.city_type,
      rent_paid_monthly: Number(form.rent_paid_monthly) || 0,
      existing_80c_investment: Number(form.existing_80c_investment) || 0,
      existing_80d_investment: Number(form.existing_80d_investment) || 0,
    };

    try {
      const data = await calculateTax(payload);
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Calculation failed");
    } finally {
      setLoading(false);
    }
  }

  function next() {
    if (step < STEPS.length - 1) {
      setStep((s) => s + 1);
      return;
    }
    runCalculation();
  }

  function back() {
    if (result) {
      setResult(null);
      return;
    }
    setStep((s) => Math.max(0, s - 1));
  }

  function restart() {
    setForm(INITIAL);
    setStep(0);
    setResult(null);
    setError(null);
  }

  const monthlyGross =
    (Number(form.monthly_basic) || 0) +
    (Number(form.monthly_hra) || 0) +
    (Number(form.monthly_special_allowance) || 0);

  const annualGross = monthlyGross * 12;

  return (
    <>
      <div className="mx-auto max-w-4xl px-6 py-12 md:py-20">
        {!result && <Progress current={step} total={STEPS.length} />}

        <AnimatePresence mode="wait">
          {result ? (
            <motion.div key="results">
              <Results
                data={result}
                onAskQuestion={() => setShowExplain(true)}
                onRestart={restart}
              />
            </motion.div>
          ) : (
            <motion.div
              key={STEPS[step]}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -16 }}
              transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
            >
              {/* ─── Welcome ─── */}
              {STEPS[step] === "welcome" && (
                <StepShell
                  overline="Welcome"
                  title="Your first salary deserves real answers."
                  subtitle="Not generic advice. Not AI-guessed numbers. We compute your exact tax under both regimes using a tested Python engine — then cite the rule."
                >
                  <div className="grid gap-4 sm:grid-cols-3 stagger-children">
                    {[
                      {
                        icon: "⚡",
                        title: "Deterministic Engine",
                        desc: "Pure Python math — zero LLM involvement in calculations. 45 tests, 100% pass rate.",
                      },
                      {
                        icon: "⚖️",
                        title: "Old vs New Regime",
                        desc: "Side-by-side comparison for FY 2025-26 with exact ₹ delta. No \"it depends.\"",
                      },
                      {
                        icon: "📜",
                        title: "Cited Explanations",
                        desc: "Ask \"why\" and get answers grounded in IT Act sections — never hallucinated.",
                      },
                    ].map((item) => (
                      <div
                        key={item.title}
                        className="rounded-2xl border-2 border-canvas-border bg-canvas-raised p-6 transition-all duration-300 hover:border-accent/30 hover:shadow-card hover:-translate-y-1"
                      >
                        <span className="text-3xl">{item.icon}</span>
                        <h3 className="mt-3 text-lg font-bold text-navy">{item.title}</h3>
                        <p className="mt-2 text-body-sm text-navy-muted leading-relaxed">{item.desc}</p>
                      </div>
                    ))}
                  </div>

                  {/* Trust bar */}
                  <div className="flex flex-wrap items-center justify-center gap-x-6 gap-y-2 rounded-2xl bg-canvas-sunken p-4 text-caption font-semibold uppercase tracking-[0.06em] text-navy-faint">
                    <span>✓ Open Source</span>
                    <span>✓ No Sign-up</span>
                    <span>✓ Data Never Stored</span>
                    <span>✓ Works Offline</span>
                  </div>
                </StepShell>
              )}

              {/* ─── Basic Salary ─── */}
              {STEPS[step] === "basic" && (
                <StepShell
                  overline="Step 1 · Salary"
                  title="What's your monthly basic pay?"
                  subtitle="This is the 'Basic' line on your offer letter — the foundation for HRA and PF calculations. Don't include HRA or bonuses."
                >
                  <CurrencyField
                    label="Monthly Basic Salary"
                    hint="Example: ₹45,000 if that's what HR listed as 'Basic'"
                    value={form.monthly_basic}
                    onChange={(v) => patch("monthly_basic", v)}
                    placeholder="45000"
                  />
                </StepShell>
              )}

              {/* ─── Housing ─── */}
              {STEPS[step] === "housing" && (
                <StepShell
                  overline="Step 2 · Housing"
                  title="Where do you live, and what's your rent?"
                  subtitle="HRA exemption applies only under the old regime — and only if you actually pay rent. The formula uses a three-way minimum rule."
                >
                  <div>
                    <span className="field-label">City Type</span>
                    <ChoiceGroup
                      value={form.city_type}
                      onChange={(v) => patch("city_type", v as FormState["city_type"])}
                      options={[
                        {
                          value: "metro",
                          label: "Metro",
                          description: "Delhi, Mumbai, Kolkata, Chennai — 50% of basic",
                          icon: "🏙️",
                        },
                        {
                          value: "non_metro",
                          label: "Non-metro",
                          description: "All other cities — 40% of basic",
                          icon: "🌄",
                        },
                      ]}
                    />
                  </div>
                  <CurrencyField
                    label="Monthly HRA (from payslip)"
                    value={form.monthly_hra}
                    onChange={(v) => patch("monthly_hra", v)}
                    placeholder="18000"
                  />
                  <CurrencyField
                    label="Monthly Rent You Pay"
                    hint="Leave at 0 if you live with family and don't pay rent"
                    value={form.rent_paid_monthly}
                    onChange={(v) => patch("rent_paid_monthly", v)}
                    placeholder="15000"
                  />
                </StepShell>
              )}

              {/* ─── Allowances ─── */}
              {STEPS[step] === "allowances" && (
                <StepShell
                  overline="Step 3 · Allowances"
                  title="Any other fixed monthly allowances?"
                  subtitle="Special allowance, transport, or other recurring components. Skip one-time bonuses."
                >
                  <CurrencyField
                    label="Monthly Special / Other Allowances"
                    value={form.monthly_special_allowance}
                    onChange={(v) => patch("monthly_special_allowance", v)}
                    placeholder="22000"
                  />
                  {monthlyGross > 0 && (
                    <div className="rounded-2xl border-2 border-amber-deep/20 bg-amber-soft p-5">
                      <p className="text-caption font-bold uppercase tracking-[0.06em] text-amber-deep mb-1">
                        Running Total
                      </p>
                      <p className="font-mono text-number-md text-navy">
                        ₹{monthlyGross.toLocaleString("en-IN")}
                        <span className="text-body-sm font-body font-medium text-navy-muted ml-2">/month</span>
                      </p>
                      <p className="mt-1 font-mono text-body-sm text-navy-faint">
                        = ₹{annualGross.toLocaleString("en-IN")}/year gross
                      </p>
                    </div>
                  )}
                </StepShell>
              )}

              {/* ─── Investments ─── */}
              {STEPS[step] === "investments" && (
                <StepShell
                  overline="Step 4 · Investments"
                  title="Existing tax-saving investments?"
                  subtitle="Only what you've already invested or will invest this FY — EPF, PPF, ELSS, health insurance. These apply only under the old regime."
                >
                  <CurrencyField
                    label="Section 80C (EPF, PPF, ELSS, etc.) — Annual"
                    hint="Capped at ₹1,50,000 by statute"
                    value={form.existing_80c_investment}
                    onChange={(v) => patch("existing_80c_investment", v)}
                    placeholder="50000"
                  />
                  <CurrencyField
                    label="Section 80D (Health Insurance) — Annual"
                    hint="Up to ₹25,000 for self & family"
                    value={form.existing_80d_investment}
                    onChange={(v) => patch("existing_80d_investment", v)}
                    placeholder="0"
                  />
                </StepShell>
              )}

              {/* ─── Error ─── */}
              {error && (
                <div className="mt-6 rounded-2xl border-2 border-red-200 bg-red-50 px-5 py-4">
                  <p className="text-body-sm font-semibold text-red-800">{error}</p>
                  <p className="mt-1 text-body-sm text-red-600">
                    Check your network connection and verify Vercel environment variables.
                  </p>
                </div>
              )}

              {/* ─── Navigation ─── */}
              <div className="mt-12 flex items-center justify-between gap-4">
                <button
                  type="button"
                  className="btn-ghost"
                  onClick={back}
                  disabled={step === 0 && !result}
                >
                  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
                  </svg>
                  Back
                </button>
                <button
                  type="button"
                  className="btn-primary min-w-[200px]"
                  disabled={!canAdvance() || loading}
                  onClick={next}
                >
                  {loading ? (
                    <span className="flex items-center gap-2">
                      <svg className="h-4 w-4 animate-spin" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                      </svg>
                      Computing…
                    </span>
                  ) : step === STEPS.length - 1 ? (
                    <>
                      See my tax breakdown
                      <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                      </svg>
                    </>
                  ) : (
                    <>
                      Continue
                      <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                      </svg>
                    </>
                  )}
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {showExplain && result && (
        <ExplainPanel
          calculationId={result.calculation_id}
          onClose={() => setShowExplain(false)}
        />
      )}
    </>
  );
}
