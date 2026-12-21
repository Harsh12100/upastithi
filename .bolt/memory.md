# Project memory

## Product intent & audience

- **Upasthiti**: AI-powered attendance system (face recognition via dlib, voice recognition via resemblyzer) with teacher/student roles, subject management, student enrollment, attendance processing and history; Supabase backend; Python AI backend.
- User wants a premium, modern SaaS-feel product — not a college dashboard.

## Brand personality & voice

- Premium, minimal, professional; smooth and purposeful. No bouncing/spinning/flashy effects; animations short and performance-conscious.

## Visual design & UX direction

- Light theme: white/soft-grey backgrounds, indigo/blue accents, modern typography, rounded corners, soft shadows, generous spacing, fully responsive.
- Subtle animated gradient backgrounds with ~3 soft floating indigo/blue orbs.
- Cards: hover lift + shadow transitions; frosted-glass portal cards on home; subject cards with animated entrance.
- Entrance: fade-in + slide-up with gentle stagger per section.
- Buttons: smooth hover lift/brighten/color shift, small press-down on click; smooth transitions on sidebar/tab bar and camera frame styling.
- Loading: shimmering skeleton placeholders and animated progress bar components available.
- Respect reduced-motion preferences.

## Decisions, constraints & rationale

- **Final decision: Streamlit CSS-polish redesign** (user rejected the FastAPI + React rebuild; no React or FastAPI to be introduced).
- Implementation via Streamlit-compatible CSS animations and theming; styling concentrated in styling files (notably `src/ui/base_layout.py`), then screen-by-screen redesign: theme config, base styling, home page/shared components (header, footer, subject card), then teacher screen (login/register forms, dashboard tabs), then student screen (camera frame, dashboard).
- Keep Python AI backend (face/voice pipelines, attendance logic), Supabase integration, and database schema untouched — pure styling change, no dummy data, no feature removal.
- Preserve authentication requirements and references to secure storage (no credentials stored in memory).
- Redesign pass completed; verified no remaining dark-theme colors.

## Open questions & assumptions

- Result not yet visually verified by user; awaiting feedback on home screen, teacher dashboard tabs, and whether stats/dialogs need further polish.
- Assumption: all Supabase tables/credentials remain as-is; no schema changes.
- Assumption: existing face/voice capture flows continue to work unchanged through Streamlit.