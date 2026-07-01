"use client";

import clsx from "clsx";

/* ─── Progress ─────────────────────────────────────────── */

interface ProgressProps {
  current: number;
  total: number;
}

export function Progress({ current, total }: ProgressProps) {
  return (
    <div className="mb-10">
      {/* Step indicators */}
      <div className="flex items-center justify-between mb-3">
        {Array.from({ length: total }, (_, i) => {
          const done = i < current;
          const active = i === current;
          return (
            <div key={i} className="flex items-center gap-0 flex-1 last:flex-none">
              <div
                className={clsx(
                  "relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-body-sm font-bold transition-all duration-500",
                  done && "bg-mint text-white shadow-card",
                  active && "bg-accent text-white shadow-accent-glow",
                  !done && !active && "bg-canvas-sunken text-navy-ghost border-2 border-canvas-border"
                )}
              >
                {done ? (
                  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                  </svg>
                ) : (
                  <span>{i + 1}</span>
                )}
              </div>
              {i < total - 1 && (
                <div className="h-0.5 flex-1 mx-2 rounded-full overflow-hidden bg-canvas-border">
                  <div
                    className="h-full rounded-full bg-mint transition-all duration-700 ease-bounce-out"
                    style={{ width: done ? "100%" : "0%" }}
                  />
                </div>
              )}
            </div>
          );
        })}
      </div>
      {/* Labels */}
      <div className="flex justify-between">
        {["Start", "Salary", "Housing", "Allowances", "Investments"].map((label, i) => (
          <span
            key={label}
            className={clsx(
              "text-caption font-semibold uppercase tracking-[0.06em] transition-colors w-10 text-center",
              i === current ? "text-accent" : i < current ? "text-mint" : "text-navy-ghost"
            )}
          >
            {label}
          </span>
        ))}
      </div>
    </div>
  );
}

/* ─── Step Shell ───────────────────────────────────────── */

interface StepShellProps {
  overline?: string;
  title: string;
  subtitle: string;
  children: React.ReactNode;
  className?: string;
}

export function StepShell({ overline, title, subtitle, children, className }: StepShellProps) {
  return (
    <div className={clsx("animate-fade-up", className)}>
      {overline && (
        <p className="section-label mb-3">{overline}</p>
      )}
      <h2 className="font-display text-display-sm text-navy md:text-display-md leading-tight">
        {title}
      </h2>
      <p className="mt-3 max-w-xl text-body-lg text-navy-muted leading-relaxed">{subtitle}</p>
      <div className="mt-8 space-y-6">{children}</div>
    </div>
  );
}

/* ─── Currency Field ───────────────────────────────────── */

interface CurrencyFieldProps {
  label: string;
  hint?: string;
  value: number | "";
  onChange: (v: number | "") => void;
  placeholder?: string;
}

export function CurrencyField({
  label,
  hint,
  value,
  onChange,
  placeholder = "0",
}: CurrencyFieldProps) {
  return (
    <label className="block group">
      <span className="field-label">{label}</span>
      <div className="relative">
        <span className="pointer-events-none absolute left-5 top-1/2 -translate-y-1/2 font-mono text-lg font-semibold text-navy-faint transition-colors group-focus-within:text-accent">
          ₹
        </span>
        <input
          type="number"
          min={0}
          className="field-input pl-12 font-mono"
          value={value}
          placeholder={placeholder}
          onChange={(e) => {
            const raw = e.target.value;
            onChange(raw === "" ? "" : Number(raw));
          }}
        />
      </div>
      {hint && <p className="mt-2 text-body-sm text-navy-faint">{hint}</p>}
    </label>
  );
}

/* ─── Choice Group ─────────────────────────────────────── */

interface ChoiceProps {
  options: { value: string; label: string; description: string; icon?: string }[];
  value: string;
  onChange: (v: string) => void;
}

export function ChoiceGroup({ options, value, onChange }: ChoiceProps) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {options.map((opt) => {
        const selected = value === opt.value;
        return (
          <button
            key={opt.value}
            type="button"
            onClick={() => onChange(opt.value)}
            className={clsx(
              "relative overflow-hidden rounded-2xl border-2 p-5 text-left transition-all duration-300 ease-bounce-out",
              selected
                ? "border-accent bg-accent-soft shadow-accent-glow"
                : "border-canvas-border bg-canvas-raised hover:border-navy-ghost hover:shadow-card hover:-translate-y-0.5"
            )}
          >
            {selected && (
              <div className="absolute top-3 right-3 flex h-6 w-6 items-center justify-center rounded-full bg-accent text-white">
                <svg className="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                </svg>
              </div>
            )}
            {opt.icon && <span className="mb-2 block text-2xl">{opt.icon}</span>}
            <span className={clsx(
              "block text-lg font-bold",
              selected ? "text-accent-deep" : "text-navy"
            )}>
              {opt.label}
            </span>
            <span className="mt-1 block text-body-sm text-navy-muted">{opt.description}</span>
          </button>
        );
      })}
    </div>
  );
}
