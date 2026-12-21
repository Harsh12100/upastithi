# Project memory

## Product intent & audience

- **Upasthiti**: AI-powered attendance system (face recognition via dlib, voice recognition via resemblyzer) with teacher/student roles, subject management, student enrollment, attendance processing and history; Supabase backend; Python AI backend.
- User is upgrading it into a premium, modern, animated SaaS web app; wants it to feel like a professionally designed startup product, not a college dashboard.
- Currently a Python/Streamlit app (dark theme, basic styling). Confirmed conflict: Framer Motion cannot run inside Streamlit.

## Brand personality & voice

- Premium, minimal, professional SaaS product feel — smooth, elegant, purposeful; explicitly not childish or flashy.
- Avoid bouncing, spinning, or flashy effects; animations short, subtle, performance-conscious.

## Visual design & UX direction

- Light theme, white/soft-grey backgrounds, indigo/blue accents, modern typography, subtle gradients, glassmorphism where appropriate, rounded corners, soft shadows, generous spacing, fully responsive.
- Framer Motion (Motion for React) for all animation:
  - Page transitions: smooth fade/slide, no sudden content changes.
  - Dashboard: staggered card entrances, animated stats, smoothly animated charts.
  - Sidebar: smooth active-state transitions.
  - Hover: gentle card lift, subtle button scale/color transitions, small icon animations.
  - Backgrounds: subtle animated gradients, very soft floating decorative elements.
  - Scrolling: smooth scroll; progressive section reveal on viewport entry.
  - Loading: elegant skeleton loaders, smooth transitions, clear success/error feedback.
- Accessibility: respect reduced-motion preferences; good performance required.

## Decisions, constraints & rationale

- Keep the Python AI backend (face/voice pipelines, attendance logic, Supabase calls) untouched — no dummy replacements. Inspect repo and propose safest plan before backend changes.
- Chosen architecture: wrap existing Python AI in a thin FastAPI layer; build a new React (Vite) frontend consuming those APIs; Streamlit files stay temporarily for feature-parity verification, removed later.
- Rationale: Framer Motion is React-only, so a UI rebuild (not a reskin) is the only way to meet animation requirements while preserving the Python AI.
- Feature parity checklist to verify before removing Streamlit: teacher/student auth, face/voice recognition, subjects, enrollment, attendance processing, history, Supabase integration.
- Preserve authentication requirements and references to secure storage (no credentials stored in memory).

## Open questions & assumptions

- User has not yet confirmed the FastAPI + React rebuild plan; a Streamlit CSS-polish-only fallback was offered (nicer, but no Framer Motion-level animation). Direction pending.
- Assumption: all Supabase tables/credentials remain as-is; frontend will access them via the FastAPI layer (assume service-layer handling of auth/keys — to confirm).
- Assumption: existing face/voice capture flows can be reimplemented in the browser UI (camera/mic capture) against the FastAPI endpoints — to verify during build.