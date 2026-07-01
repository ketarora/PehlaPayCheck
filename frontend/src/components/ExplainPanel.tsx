"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { explainTax } from "@/lib/api";

const STARTERS = [
  "Why is my HRA exemption not the full rent I pay?",
  "What is Section 80C and should I max it out?",
  "When does the new regime's ₹12L rebate apply?",
  "Why was the old regime recommended for me?",
];

interface ExplainPanelProps {
  calculationId: number;
  onClose: () => void;
}

export function ExplainPanel({ calculationId, onClose }: ExplainPanelProps) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [citations, setCitations] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(q: string) {
    if (!q.trim()) return;
    setQuestion(q);
    setLoading(true);
    setError(null);
    setAnswer(null);
    try {
      const res = await explainTax(calculationId, q.trim());
      setAnswer(res.answer);
      setCitations(res.cited_sections);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 flex items-end justify-center bg-navy/30 p-4 backdrop-blur-md sm:items-center"
      onClick={onClose}
    >
      <motion.div
        initial={{ y: 60, opacity: 0, scale: 0.97 }}
        animate={{ y: 0, opacity: 1, scale: 1 }}
        exit={{ y: 60, opacity: 0, scale: 0.97 }}
        transition={{ type: "spring", damping: 30, stiffness: 350 }}
        className="max-h-[85vh] w-full max-w-2xl overflow-y-auto rounded-3xl bg-canvas-raised shadow-lift border border-canvas-border"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="sticky top-0 z-10 border-b border-canvas-border bg-canvas-raised/95 px-6 py-5 backdrop-blur-sm rounded-t-3xl">
          <div className="flex items-start justify-between gap-4">
            <div>
              <p className="section-label mb-1">Ask Anything</p>
              <h3 className="font-display text-display-sm text-navy">
                Understand the Rules
              </h3>
              <p className="mt-1 text-body-sm text-navy-faint">
                Every answer cites IT Act sections — never hallucinated numbers.
              </p>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="flex h-10 w-10 items-center justify-center rounded-xl text-navy-faint transition-all hover:bg-canvas-sunken hover:text-navy"
              aria-label="Close"
            >
              <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        <div className="space-y-6 p-6">
          {/* Starter questions */}
          <div className="flex flex-wrap gap-2">
            {STARTERS.map((s) => (
              <button
                key={s}
                type="button"
                onClick={() => submit(s)}
                disabled={loading}
                className="rounded-2xl border-2 border-canvas-border bg-canvas-sunken px-4 py-2 text-left text-body-sm font-medium text-navy-muted transition-all duration-200 hover:border-accent/40 hover:text-accent hover:shadow-card hover:-translate-y-0.5 disabled:opacity-50"
              >
                {s}
              </button>
            ))}
          </div>

          {/* Input */}
          <div className="flex gap-3">
            <input
              className="field-input flex-1 text-base"
              placeholder="Ask about HRA, 80C, slabs, or your result…"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && submit(question)}
              disabled={loading}
            />
            <button
              type="button"
              className="btn-primary shrink-0 px-6"
              disabled={loading || !question.trim()}
              onClick={() => submit(question)}
            >
              {loading ? (
                <svg className="h-5 w-5 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
              ) : (
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
              )}
            </button>
          </div>

          {/* Loading state */}
          {loading && (
            <div className="flex items-center gap-3 rounded-2xl bg-canvas-sunken p-5">
              <div className="flex gap-1.5">
                <span className="typing-dot" />
                <span className="typing-dot" />
                <span className="typing-dot" />
              </div>
              <span className="text-body-sm text-navy-faint">Searching IT Act sections…</span>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="rounded-2xl border-2 border-red-200 bg-red-50 px-5 py-4">
              <p className="text-body-sm font-semibold text-red-800">{error}</p>
            </div>
          )}

          {/* Answer */}
          <AnimatePresence mode="wait">
            {answer && (
              <motion.div
                key="answer"
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
                className="space-y-4"
              >
                {/* Question bubble */}
                <div className="flex justify-end">
                  <div className="max-w-[80%] rounded-2xl rounded-tr-sm bg-accent px-5 py-3 text-body-md text-white font-medium">
                    {question}
                  </div>
                </div>

                {/* Answer bubble */}
                <div className="flex justify-start">
                  <div className="max-w-[90%] rounded-2xl rounded-tl-sm border-2 border-canvas-border bg-canvas-sunken px-5 py-4">
                    <p className="text-body-md text-navy leading-relaxed whitespace-pre-wrap">
                      {answer}
                    </p>
                  </div>
                </div>

                {/* Citations */}
                {citations.length > 0 && (
                  <div>
                    <p className="mb-2 section-label">
                      Sources ({citations.length})
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {citations.map((c) => (
                        <span
                          key={c}
                          className="inline-flex items-center gap-1.5 rounded-xl border-2 border-canvas-border bg-canvas-raised px-3 py-1.5 text-caption font-semibold text-navy-muted"
                        >
                          <svg className="h-3 w-3 text-mint" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                          {c}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </motion.div>
    </motion.div>
  );
}
