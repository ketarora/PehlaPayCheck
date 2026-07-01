import { Wizard } from "@/components/Wizard";
import Image from "next/image";

export default function Home() {
  return (
    <main className="min-h-screen">
      {/* Animated top accent line */}
      <div className="accent-line" />

      <header className="sticky top-0 z-40 border-b border-canvas-border/60 bg-canvas-raised/90 backdrop-blur-xl">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3.5">
            <div className="flex h-11 w-11 items-center justify-center shadow-card rounded-2xl overflow-hidden bg-white">
              <Image src="/logo.png" alt="PehlaPaycheck Logo" width={44} height={44} />
            </div>
            <div>
              <p className="font-display text-[1.35rem] leading-none text-navy">
                PehlaPaycheck
              </p>
              <p className="mt-1 text-caption font-semibold uppercase tracking-[0.08em] text-navy-faint">
                FY 2025-26 · Tax Clarity Engine
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-6 sm:flex">
            <div className="flex items-center gap-2 rounded-full border border-canvas-border bg-canvas-sunken px-4 py-2">
              <span className="h-2 w-2 rounded-full bg-mint animate-pulse-soft" />
              <span className="text-body-sm font-semibold text-navy-muted">
                Deterministic Engine
              </span>
            </div>
          </div>
        </div>
      </header>

      <Wizard />

      <footer className="border-t border-canvas-border/40 bg-canvas-sunken">
        <div className="mx-auto max-w-6xl px-6 py-10">
          <div className="flex flex-col items-center gap-4 sm:flex-row sm:justify-between">
            <div className="flex items-center gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg overflow-hidden bg-white">
                <Image src="/logo.png" alt="PehlaPaycheck Logo" width={32} height={32} />
              </div>
              <span className="font-display text-lg text-navy">PehlaPaycheck</span>
            </div>
            <p className="text-body-sm text-navy-faint text-center sm:text-right max-w-md">
              Not tax-filing advice. All numbers are deterministic — computed by tested Python engine, not AI. 
              Verify independently before filing ITR.
            </p>
          </div>
          <div className="mt-6 flex flex-wrap justify-center gap-4 text-caption font-semibold uppercase tracking-[0.08em] text-navy-ghost sm:justify-end">
            <span>Zero LLM Math</span>
            <span className="text-canvas-border">·</span>
            <span>45 Automated Tests</span>
            <span className="text-canvas-border">·</span>
            <span>IT Act Citations</span>
          </div>
        </div>
      </footer>
    </main>
  );
}
