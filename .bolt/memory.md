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
- **Camera frame on student screen**: floating frosted-glass card with detection-state feedback — colored glow/ring communicates face recognition status (e.g. green = single face detected, amber = capture-quality/multiple-face issues, red = no face, indigo = waiting), plus a live status pill with softly pulsing dot beneath the camera. Respects the existing "Screen Glow" toggle (thin colored ring when glow off).
- Entrance: fade-in + slide-up with gentle stagger per section; buttons hover lift/press-down; shimmering skeletons and progress bars available.
- Respect reduced-motion preferences.

## Decisions, constraints & rationale

- **Final decision: Streamlit CSS-polish redesign** (user rejected FastAPI + React rebuild; no React or FastAPI to be introduced).
- Styling concentrated in styling files (notably `src/ui/base_layout.py`); login polish added via a reusable floating-panel helper applied to teacher login/register and student face sign-in.
- Keep Python AI backend, Supabase integration, and database schema untouched — pure styling/UX changes only, no dummy data, no feature removal; detection/recognition logic never modified — UI layers only read existing results.
- Preserve authentication requirements and references to secure storage (no credentials stored in memory).
- Completed: full redesign pass; login floating-card polish; verified no remaining dark-theme colors; camera-frame detection-state indicators wired into student face-capture flow.

## Open questions & assumptions

- Login polish not yet visually verified by user; awaiting feedback on card spacing/glow strength and overall feel of both sign-in flows.
- Camera detection-state indicators not yet user-verified; feedback pending on color/pill clarity.
- Earlier redesign feedback still pending on home screen, teacher dashboard tabs, and stats/dialog polish.
- Assumption: Supabase tables/credentials remain as-is; no schema changes; face/voice capture flows continue working unchanged through Streamlit.