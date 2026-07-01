"use client";

import { useEffect, useRef, useState } from "react";
import { motion, useInView } from "framer-motion";
import clsx from "clsx";
import type { CalculateResponse } from "@/lib/api";
import { inr, inrMonthly, regimeLabel } from "@/lib/format";

/* ─── Animated Counter ─────────────────────────────────── */

function AnimatedNumber({ value, prefix = "₹" }: { value: number; prefix?: string }) {
  const [display, setDisplay] = useState(0);
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true });

  useEffect(() => {
    if (!inView) return;
    const duration = 1200;
    const startTime = Date.now();
    const step = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);
      // Ease-out cubic
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplay(Math.round(value * eased));
      if (progress < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, [value, inView]);

  return (
    <span ref={ref} className="number-display font-mono">
      {prefix}{display.toLocaleString("en-IN")}
    </span>
  );
}

/* ─── Salary Waterfall Chart ───────────────────────────── */

interface WaterfallItem {
  label: string;
  value: number;
  type: "income" | "deduction" | "result";
}

function WaterfallChart({ items }: { items: WaterfallItem[] }) {
  const maxVal = Math.max(...items.map((i) => i.value));

  return (
    <div className="rounded-3xl border-2 border-canvas-border bg-canvas-raised p-6 md:p-8">
      <p className="section-label mb-6">Where Your Money Goes</p>
      <div className="flex items-end justify-between gap-3 md:gap-4" style={{ height: 200 }}>
        {items.map((item, idx) => {
          const heightPct = maxVal > 0 ? (item.value / maxVal) * 100 : 0;
          const color =
            item.type === "income"
              ? "bg-mint"
              : item.type === "deduction"
                ? "bg-accent"
                : "bg-violet";

          return (
            <div key={item.label} className="flex flex-1 flex-col items-center gap-2">
              <span className="font-mono text-caption font-semibold text-navy-muted whitespace-nowrap">
                {item.value >= 100000
                  ? `₹${(item.value / 100000).toFixed(1)}L`
                  : `₹${(item.value / 1000).toFixed(0)}K`}
              </span>
              <div className="w-full flex items-end" style={{ height: 160 }}>
                <motion.div
                  className={clsx("w-full rounded-t-lg", color)}
                  initial={{ height: 0 }}
                  animate={{ height: `${Math.max(heightPct, 4)}%` }}
                  transition={{
                    duration: 0.8,
                    delay: idx * 0.12,
                    ease: [0.16, 1, 0.3, 1],
                  }}
                />
              </div>
              <span className="text-caption font-semibold text-navy-faint text-center leading-tight whitespace-nowrap">
                {item.label}
              </span>
            </div>
          );
        })}
      </div>
      <div className="mt-4 flex items-center gap-4 text-caption text-navy-faint">
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm bg-mint" /> Income
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm bg-accent" /> Deductions
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm bg-violet" /> Result
        </span>
      </div>
    </div>
  );
}

/* ─── Regime Card ──────────────────────────────────────── */

function RegimeCard({
  title,
  regime,
  data,
  winner,
}: {
  title: string;
  regime: "old" | "new";
  data: CalculateResponse["old_regime"];
  winner: boolean;
}) {
  const rows = [
    { label: "Taxable Income", value: data.taxable_income },
    { label: "Standard Deduction", value: data.standard_deduction },
    { label: "Tax Payable", value: data.tax_payable, isNegative: true },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: regime === "old" ? 0.1 : 0.2, ease: [0.16, 1, 0.3, 1] }}
      className={clsx(
        "relative rounded-3xl border-2 bg-canvas-raised p-6 md:p-8 transition-shadow duration-300",
        winner
          ? "border-mint shadow-card winner-card"
          : "border-canvas-border"
      )}
    >
      {winner && (
        <div className="absolute -top-3 left-6 rounded-full bg-mint px-4 py-1 text-caption font-bold uppercase tracking-[0.08em] text-white shadow-card">
          ✓ Recommended
        </div>
      )}

      <div className="flex items-center gap-3 mb-6">
        <div
          className={clsx(
            "flex h-10 w-10 items-center justify-center rounded-xl text-lg font-bold text-white",
            winner ? "bg-mint" : "bg-navy-faint"
          )}
        >
          {regime === "old" ? "O" : "N"}
        </div>
        <h3 className="font-display text-display-sm text-navy">{title}</h3>
      </div>

      <div className="space-y-4">
        {rows.map((row) => (
          <div
            key={row.label}
            className="flex items-baseline justify-between border-b border-canvas-border/50 pb-3 last:border-0"
          >
            <span className="text-body-sm text-navy-muted">{row.label}</span>
            <span className={clsx(
              "font-mono text-number-md",
              row.isNegative ? "text-accent" : "text-navy"
            )}>
              {inr(row.value)}
            </span>
          </div>
        ))}
      </div>

      {/* Take-home hero number */}
      <div className={clsx(
        "mt-6 rounded-2xl p-5",
        winner ? "bg-mint-soft" : "bg-canvas-sunken"
      )}>
        <p className="text-caption font-bold uppercase tracking-[0.06em] text-navy-faint mb-2">
          Annual Take-Home
        </p>
        <p className={clsx(
          "font-mono text-number-lg",
          winner ? "text-mint-deep" : "text-navy"
        )}>
          <AnimatedNumber value={data.take_home_annual} />
        </p>
        <p className="mt-1 font-mono text-body-sm text-navy-faint">
          {inrMonthly(data.take_home_annual)}
        </p>
      </div>
    </motion.div>
  );
}

/* ─── Main Results ─────────────────────────────────────── */

interface ResultsProps {
  data: CalculateResponse;
  onAskQuestion: () => void;
  onRestart: () => void;
}

export function Results({ data, onAskQuestion, onRestart }: ResultsProps) {
  const oldWins = data.recommendation === "old_regime";
  const winnerLabel = regimeLabel(data.recommendation);
  const grossAnnual = data.old_regime.taxable_income + data.old_regime.standard_deduction +
    (data.hra_exemption_applied || 0);

  const waterfallItems: WaterfallItem[] = [
    { label: "Gross", value: grossAnnual, type: "income" },
    { label: "Std. Ded.", value: oldWins ? data.old_regime.standard_deduction : data.new_regime.standard_deduction, type: "deduction" },
    ...(data.hra_exemption_applied > 0 && oldWins
      ? [{ label: "HRA", value: data.hra_exemption_applied, type: "deduction" as const }]
      : []),
    { label: "Tax", value: oldWins ? data.old_regime.tax_payable : data.new_regime.tax_payable, type: "deduction" },
    { label: "Take-Home", value: oldWins ? data.old_regime.take_home_annual : data.new_regime.take_home_annual, type: "result" },
  ];

  return (
    <div className="space-y-10 stagger-children">
      {/* ─── Hero headline ─── */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        className="text-center"
      >
        <p className="section-label mb-3">Your Numbers Are Ready</p>
        <h2 className="font-display text-display-md text-navy md:text-display-lg">
          {winnerLabel} saves you
        </h2>
        <p className="mt-2 font-mono text-number-hero text-mint">
          <AnimatedNumber value={data.savings_amount} />
        </p>
        <p className="mt-4 mx-auto max-w-xl text-body-lg text-navy-muted">
          FY {data.financial_year} · All numbers from tested Python engine — zero estimates.
          {data.hra_exemption_applied > 0 && (
            <> HRA exemption: {inr(data.hra_exemption_applied)}.</>
          )}
        </p>
      </motion.div>

      {/* ─── Waterfall Chart ─── */}
      <WaterfallChart items={waterfallItems} />

      {/* ─── Regime Cards ─── */}
      <div className="grid gap-6 lg:grid-cols-2">
        <RegimeCard title="Old Regime" regime="old" data={data.old_regime} winner={oldWins} />
        <RegimeCard title="New Regime" regime="new" data={data.new_regime} winner={!oldWins} />
      </div>

      {/* ─── Actions ─── */}
      <div className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
        <button type="button" onClick={onAskQuestion} className="btn-primary min-w-[220px]">
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Ask why — cited answers
        </button>
        <button type="button" onClick={onRestart} className="btn-ghost min-w-[200px]">
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          Start Over
        </button>
      </div>
    </div>
  );
}
