import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        // Rich warm canvas
        canvas: {
          DEFAULT: "#FAFAF8",
          raised: "#FFFFFF",
          sunken: "#F3F1EE",
          border: "#E8E4DE",
        },
        // Bold Indian saffron → coral spectrum
        accent: {
          DEFAULT: "#E8553A",
          soft: "#FFF0EC",
          muted: "#F4A393",
          deep: "#C43E25",
          glow: "rgba(232, 85, 58, 0.12)",
        },
        // Rich emerald for positive outcomes
        mint: {
          DEFAULT: "#0D9465",
          soft: "#ECFDF5",
          muted: "#6EE7B7",
          deep: "#047857",
          glow: "rgba(13, 148, 101, 0.10)",
        },
        // Sophisticated navy for text
        navy: {
          DEFAULT: "#0F1729",
          muted: "#4A5568",
          faint: "#94A3B8",
          ghost: "#CBD5E1",
        },
        // Warm amber for highlights
        amber: {
          DEFAULT: "#F59E0B",
          soft: "#FFFBEB",
          deep: "#D97706",
        },
        // Soft violet accent
        violet: {
          DEFAULT: "#7C3AED",
          soft: "#F5F3FF",
          muted: "#A78BFA",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "Georgia", "serif"],
        body: ["var(--font-body)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      fontSize: {
        "display-xl": ["4.5rem", { lineHeight: "1.05", letterSpacing: "-0.03em", fontWeight: "700" }],
        "display-lg": ["3.5rem", { lineHeight: "1.1", letterSpacing: "-0.025em", fontWeight: "700" }],
        "display-md": ["2.5rem", { lineHeight: "1.15", letterSpacing: "-0.02em", fontWeight: "600" }],
        "display-sm": ["1.875rem", { lineHeight: "1.2", letterSpacing: "-0.015em", fontWeight: "600" }],
        "body-lg": ["1.125rem", { lineHeight: "1.7" }],
        "body-md": ["1rem", { lineHeight: "1.65" }],
        "body-sm": ["0.875rem", { lineHeight: "1.6" }],
        "caption": ["0.75rem", { lineHeight: "1.5", letterSpacing: "0.04em" }],
        "number-hero": ["5rem", { lineHeight: "1", letterSpacing: "-0.04em", fontWeight: "800" }],
        "number-lg": ["2.25rem", { lineHeight: "1", letterSpacing: "-0.03em", fontWeight: "700" }],
        "number-md": ["1.5rem", { lineHeight: "1.2", letterSpacing: "-0.02em", fontWeight: "600" }],
      },
      boxShadow: {
        "card": "0 1px 3px rgba(15,23,41,0.04), 0 4px 24px rgba(15,23,41,0.06)",
        "card-hover": "0 2px 8px rgba(15,23,41,0.06), 0 12px 40px rgba(15,23,41,0.10)",
        "lift": "0 8px 40px rgba(15,23,41,0.12)",
        "inner-glow": "inset 0 1px 0 rgba(255,255,255,0.8)",
        "accent-glow": "0 0 0 4px rgba(232,85,58,0.12)",
        "mint-glow": "0 0 0 4px rgba(13,148,101,0.10)",
      },
      borderRadius: {
        "2xl": "1rem",
        "3xl": "1.5rem",
        "4xl": "2rem",
      },
      animation: {
        "fade-up": "fadeUp 0.6s cubic-bezier(0.16,1,0.3,1) forwards",
        "fade-in": "fadeIn 0.4s ease-out forwards",
        "slide-up": "slideUp 0.5s cubic-bezier(0.16,1,0.3,1) forwards",
        "scale-in": "scaleIn 0.4s cubic-bezier(0.16,1,0.3,1) forwards",
        "count": "count 1.2s cubic-bezier(0.16,1,0.3,1) forwards",
        "bar-grow": "barGrow 0.8s cubic-bezier(0.16,1,0.3,1) forwards",
        "shimmer": "shimmer 2s linear infinite",
        "pulse-soft": "pulseSoft 2s ease-in-out infinite",
        "gradient-x": "gradientX 3s ease infinite",
      },
      keyframes: {
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(32px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        scaleIn: {
          "0%": { opacity: "0", transform: "scale(0.95)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        barGrow: {
          "0%": { transform: "scaleY(0)" },
          "100%": { transform: "scaleY(1)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        pulseSoft: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.7" },
        },
        gradientX: {
          "0%, 100%": { backgroundPosition: "0% 50%" },
          "50%": { backgroundPosition: "100% 50%" },
        },
      },
      transitionTimingFunction: {
        "bounce-out": "cubic-bezier(0.16, 1, 0.3, 1)",
      },
    },
  },
  plugins: [],
};

export default config;
