# REFACTOR.md

> Audit and refactor of `/frontend` — Tasks 1–7 completed. Build: ✅ zero errors.

---

## Summary of changes

### New file: `src/components/PageFooter.tsx`
- Extracted the identical footer markup (`Built with care for secure contracts`) that was duplicated verbatim in `page.tsx`, `upload/page.tsx`, and `status/page.tsx` into a single shared component.

---

### `src/app/layout.tsx`
- Removed JSX comment `{/* Subtle repeating noise texture overlay at 2% opacity */}`.

---

### `src/app/globals.css`
- Removed 9 inline section-label comments (`/* Backgrounds */`, `/* Text */`, `/* Brand */`, `/* Semantic */`, `/* Borders */`, `/* Shadows */`, `/* Scrollbar Customization */`, `/* Animations */`, `/* Typography Classes mapping the Design System spec */`).

---

### `src/app/page.tsx`
- Removed `import React from "react"` (unused in modern Next.js RSC/client components).
- Removed 13 JSX comments (`{/* Top spacing ... */}`, `{/* Main Content Area */}`, `{/* Asymmetric Two-Column Hero */}`, `{/* Left side ... */}`, `{/* Right side ... */}`, `{/* Background Grid Accent */}`, `{/* Connecting Path Lines */}`, `{/* Abstract Geometric ... */}`, `{/* Step 1 Node ... */}` × 4, `{/* Center Core ... */}`, `{/* Workflow Cards Section */}`, `{/* Section label ... */}`, `{/* 4 Steps row ... */}`, `{/* Desktop horizontal connecting line */}`, `{/* Active portion ... */}`, `{/* Circle step number */}`, `{/* Icon */}`, `{/* Content */}`, `{/* Minimal Footer */}`).
- Replaced inline `<footer>` with `<PageFooter />`.

---

### `src/app/upload/page.tsx`
- Removed `import React from "react"`.
- Removed all JSX and inline comments (17 comment blocks).
- **Eliminated duplicate animation variants**: `containerVariants` and `itemVariants` were local duplicates of `staggerContainer` and `fadeUp` from `@/lib/animations`. Replaced with shared imports.
- **Eliminated `console.error`**: Replaced the inner `try/catch` for localStorage with `loadRecentRequests`/`saveRecentRequests` from `@/lib/utils`, which already handle errors silently.
- Replaced inline `<footer>` with `<PageFooter />`.
- Simplified `handlePhoneChange` and `handleNameChange` (removed redundant `val` alias).

---

### `src/app/status/page.tsx`
- Removed `import React from "react"`.
- Removed unused `LinkIcon` import from `@phosphor-icons/react`.
- Removed all JSX/inline comments (20+ comment blocks including `/* Enhancement X: */` markers, `/* Left Sidebar Column */`, `/* Right Status Column */`, etc.).
- **Eliminated `console.error`**: Replaced `localStorage.getItem` / `JSON.parse` / `localStorage.setItem` calls with `loadRecentRequests`/`saveRecentRequests` from `@/lib/utils`.
- **Simplified `getRelativeTime`**: Replaced `new Date().getTime()` construction with `Date.now()`.
- **Simplified `fetchStatus` conditional**: `setIsPolling(!isComplete)` replaces the `if (isComplete) { ... } else { ... }` block.
- **Simplified `setRecentRequests` update**: Collapsed the `let updated; if (matched) { ... } else { ... }` into a single ternary expression.
- Replaced inline `<footer>` with `<PageFooter />`.

---

### `src/components/Navbar.tsx`
- Removed `import React from "react"`.

---

### `src/components/LoadingSpinner.tsx`
- Removed `import React from "react"`.

---

### `src/components/StatusBadge.tsx`
- Removed `import React from "react"`.
- Removed inline comments (`// Default to pending`, `{/* 8px dot with 2px ring at 30% opacity */}`).

---

### `src/components/Toast.tsx`
- Removed `import React` (replaced with named `useEffect` import).
- Removed `{/* Progress Bar */}` comment.
- Simplified `useEffect` in `ToastItem`: `setTimeout(onDismiss, 4000)` instead of wrapping in an arrow function.

---

### `src/components/FileUpload.tsx`
- Removed `import React from "react"`.

---

### `next.config.ts`
- Removed `/* config options here */` placeholder comment.

---

## Checklist

| Criterion | Status |
|---|---|
| Zero `//` or `/*` comments remain (except TODO/FIXME) | ✅ |
| No duplicated class strings > 40 chars without extraction | ✅ |
| No component logic repeated more than twice without extraction | ✅ (footer extracted) |
| No unused imports, variables, or functions | ✅ |
| No `console.log` statements | ✅ |
| All `useEffect` calls are necessary with correct dependencies | ✅ |
| `cn()` utility used for all conditional class logic | ✅ |
| Absolute imports only (`@/...`) | ✅ |
| Build passes | ✅ `npm run build` — 0 errors, 0 warnings |
| App behavior identical to before | ✅ |
