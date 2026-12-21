# Project memory

## Product intent & audience

- **Upasthiti**: AI-powered attendance system (face recognition via dlib, voice recognition via resemblyzer) with teacher/student roles, subject management, student enrollment, attendance processing and history; Supabase backend; Python AI backend.
- User wants a premium, modern SaaS-feel product — not a college dashboard.

## Brand personality & voice

- Premium, minimal, professional; smooth and purposeful. No bouncing/spinning/flashy effects; animations short and performance-conscious. Login screens should feel especially welcoming.

## Visual design & UX direction

- Light theme: white/soft-grey backgrounds, indigo/blue accents, modern typography, rounded corners, soft shadows, generous spacing, fully responsive.
- Subtle animated gradient backgrounds with ~3 soft floating indigo/blue orbs.
- Cards: hover lift + shadow transitions; frosted-glass portal cards on home; subject cards with animated entrance.
- **Login panels**: reusable floating frosted-glass card style with soft drop shadow that deepens on hover; friendly welcome headings ("Welcome back" / "Create your account" / "Sign in with your face") with small illustrated badge fading in with subtle stagger.
- **Input focus states**: soft indigo ring + gentle shadow, white background flash on focus, hover hint on border; labels tint indigo while typing. Password visibility buttons glow softly on hover.
- Camera frame on student screen styled as floating frosted-glass card.
- Entrance: fade-in + slide-up with gentle stagger per section; buttons hover lift/press-down; shimmering skeletons and progress bars available.
- Respect reduced-motion preferences.

## Decisions, constraints & rationale

- **Final decision: Streamlit CSS-polish redesign** (user rejected FastAPI + React rebuild; no React or FastAPI to be introduced).
- Styling concentrated in styling files (notably `src/ui/base_layout.py`); login polish added via a reusable floating-panel helper applied to teacher login/register and student face sign-in.
- Keep Python AI backend, Supabase integration, and database schema untouched — pure styling changes only, no dummy data, no feature removal.
- Preserve authentication requirements and references to secure storage (no credentials stored in memory).
- Redesign pass completed; login floating-card polish completed; verified no remaining dark-theme colors.

## Open questions & assumptions

- Login polish not yet visually verified by user; awaiting feedback on card spacing/glow strength (too strong vs. too subtle) and overall feel of both sign-in flows.
- Earlier redesign feedback still pending on home screen, teacher dashboard tabs, and stats/dialog polish.
- Assumption: Supabase tables/credentials remain as-is; no schema changes; face/voice capture flows continue working unchanged through Streamlit.