# Implementation Plan: Frontend Development

**Branch**: `2-frontend-dev` | **Date**: 2026-01-31 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/2-frontend-dev/spec.md`

## Summary

Build a responsive, user-friendly web interface for the Todo application using Next.js 16+, TypeScript, and Tailwind CSS that integrates seamlessly with the backend API (Phase II Step 1). The frontend implements three complexity levels: Basic (P0) authentication and CRUD operations, Intermediate (P1) filtering/search/tags/stats, and Advanced (P2) due dates/bulk operations/analytics. The implementation prioritizes mobile-first responsive design, accessibility (WCAG AA), and performance (<2s load time, <500ms render).

## Technical Context

**Language/Version**: TypeScript 5.3+ | Node.js 20+
**Framework**: Next.js 16+ (App Router) with React 19+
**Primary Dependencies**: next, react, react-dom, typescript, tailwindcss, better-auth, react-datepicker, date-fns
**Styling**: Tailwind CSS 3.4+ (no inline styles)
**State Management**: React Hooks (useState, useEffect, useContext for global state)
**HTTP Client**: Fetch API with credentials for JWT handling
**Storage**: HTTP-only cookies (JWT tokens), localStorage (theme preference only)
**Testing**: Jest + React Testing Library (recommended)
**Target Platform**: Web browsers (Chrome, Firefox, Safari, Edge - latest 2 versions)
**Project Type**: Full-stack frontend (Next.js with backend API dependency)
**Performance Goals**: <2s initial page load, <500ms task list render, <300ms search response, Lighthouse >90
**Constraints**: TypeScript strict mode, mobile-first responsive (320px+), <100ms optimistic UI updates, WCAG AA accessibility
**Scale/Scope**: 1000+ tasks per user (pagination), 100 concurrent users, responsive across mobile/tablet/desktop

## Constitution Check

**GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.**

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-Driven Development | ✅ PASS | All code generated via Claude Code from specs |
| II. Iterative Evolution | ✅ PASS | Phase II Step 2 - frontend builds on backend API (Step 1) |
| III. AI-Native Architecture | ✅ PASS | Claude Code + Spec-Kit Plus for generation |
| IV. Cloud-Native First | ✅ PASS | Stateless frontend, Vercel deployment, API-first architecture |
| V. Security by Default | ✅ PASS | JWT in HTTP-only cookies, no sensitive data in localStorage, CORS validation, XSS/CSRF protection |
| VI. Simplicity Over Cleverness | ✅ PASS | Component-based architecture, clear naming, explicit error handling, React Hooks pattern |

**Technology Stack Compliance (Phase II)**:
- ✅ Next.js 16+ (App Router) frontend
- ✅ TypeScript strict mode
- ✅ Tailwind CSS styling
- ✅ Better Auth client-side integration (JWT validation)
- ✅ React Hooks for state management
- ✅ Vercel deployment ready

**Code Quality Standards**:
- ✅ TypeScript strict mode enforced
- ✅ Prettier formatting required
- ✅ ESLint rules enforced
- ✅ Semantic HTML structure
- ✅ ARIA labels on interactive elements
- ✅ Tailwind CSS exclusively (no inline styles)

## Project Structure

### Documentation (this feature)

```text
specs/2-frontend-dev/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # (To be created) Technology decisions
├── data-model.md        # (To be created) Component architecture
├── quickstart.md        # (To be created) Setup guide
├── contracts/           # (To be created) API integration specs
│   └── api-integration.md
├── checklists/          # Validation checklists
│   └── requirements.md
└── tasks.md             # (To be created by /sp.tasks)
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── app/                          # Next.js App Router
│   │   ├── layout.tsx                # Root layout
│   │   ├── page.tsx                  # Home (redirects to /dashboard)
│   │   ├── auth/                     # Authentication pages
│   │   │   ├── layout.tsx            # Auth layout
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   └── register/
│   │   │       └── page.tsx
│   │   ├── dashboard/                # Protected pages
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx              # Main dashboard
│   │   └── not-found.tsx
│   ├── components/                   # Reusable UI components
│   │   ├── shared/                   # Shared across all pages
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Checkbox.tsx
│   │   │   ├── Modal.tsx
│   │   │   ├── Toast.tsx
│   │   │   ├── Spinner.tsx
│   │   │   ├── Badge.tsx
│   │   │   ├── Dropdown.tsx
│   │   │   └── ProgressBar.tsx
│   │   ├── auth/                     # Authentication components
│   │   │   ├── LoginForm.tsx
│   │   │   └── RegisterForm.tsx
│   │   └── dashboard/                # Dashboard-specific components
│   │       ├── StatsWidget.tsx       # Basic level
│   │       ├── TaskForm.tsx
│   │       ├── TaskList.tsx
│   │       ├── TaskItem.tsx
│   │       ├── FilterBar.tsx         # P1
│   │       ├── SearchBox.tsx         # P1
│   │       ├── ActiveFilters.tsx     # P1
│   │       ├── TagManager.tsx        # P1
│   │       ├── StatsDashboard.tsx    # P2
│   │       ├── UpcomingTasks.tsx     # P2
│   │       ├── DatePicker.tsx        # P2
│   │       └── BulkActions.tsx       # P2
│   ├── lib/                          # Business logic and utilities
│   │   ├── api.ts                    # Centralized API client
│   │   ├── auth.ts                   # Authentication utilities
│   │   ├── hooks/                    # Custom React hooks
│   │   │   ├── useAuth.ts
│   │   │   ├── useTasks.ts
│   │   │   ├── useFilters.ts
│   │   │   ├── useTags.ts
│   │   │   ├── useOptimisticUpdate.ts
│   │   │   └── useDebounce.ts
│   │   ├── context/                  # React Context providers
│   │   │   ├── AuthContext.tsx
│   │   │   └── ThemeContext.tsx
│   │   ├── types/                    # TypeScript type definitions
│   │   │   ├── index.ts
│   │   │   ├── task.ts
│   │   │   ├── user.ts
│   │   │   ├── tag.ts
│   │   │   └── api.ts
│   │   ├── constants.ts              # Constants (colors, limits, etc.)
│   │   ├── utils.ts                  # Helper functions
│   │   └── validation.ts             # Form validation logic
│   ├── styles/                       # Global styles
│   │   └── globals.css
│   └── middleware.ts                 # Next.js middleware (auth protection)
├── public/                           # Static assets
│   ├── favicon.ico
│   └── logo.svg
├── __tests__/                        # Test suite
│   ├── unit/                         # Component unit tests
│   │   ├── Button.test.tsx
│   │   └── Input.test.tsx
│   ├── integration/                  # Integration tests
│   │   ├── auth.test.tsx
│   │   └── tasks.test.tsx
│   └── e2e/                          # E2E tests (Playwright/Cypress)
│       └── dashboard.spec.ts
├── .env.local                        # Local environment (gitignored)
├── .env.example                      # Example environment
├── next.config.js
├── tailwind.config.js
├── tsconfig.json
├── jest.config.js
├── package.json
├── package-lock.json
└── Dockerfile
```

**Structure Decision**: Single Next.js frontend project following App Router conventions. Component-based architecture organized by feature area (auth, dashboard). Centralized API client with custom hooks for state management and API integration. Tailwind CSS for responsive styling. This aligns with Phase II requirements and constitution guidelines for simplicity and scalability.

## Complexity Tracking

> No constitution violations requiring justification. Design follows standard Next.js patterns and React best practices.

| Decision | Rationale | Simpler Alternative Rejected |
|----------|-----------|------------------------------|
| React Context for global state | Manages authentication and theme without Redux complexity | Global variables - violates security/debugging best practices |
| Custom hooks for API/state logic | Encapsulates reusable logic, easier testing and composition | Inline handlers in components - violates DRY principle |
| Tailwind CSS utility classes | Typed by default, maintainable styling, constitution mandate | CSS modules - requires build step, harder to maintain consistency |
| Next.js App Router | Modern, built-in routing, server component support | Pages Router - legacy pattern with more boilerplate |
| Centralized API client | Single source of truth for API calls, consistent error handling | Fetch calls scattered - brittle, hard to maintain credentials |

---

## 1. Scope and Dependencies

### In Scope

**From Specification (All Levels)**:
- **P0 (Basic)**: Authentication UI (login/register), Task CRUD, responsive design, empty states, loading/error states
- **P1 (Intermediate)**: Priority management, tag creation/assignment, filtering (status/priority/tags), search with debounce, sorting, stats widget
- **P2 (Advanced)**: Due dates with date picker, reminders, recurring tasks, bulk operations, advanced stats dashboard, dark mode, keyboard shortcuts, export (CSV/JSON), pagination

### External Dependencies

**Backend API** (`1-todo-backend-api`):
- Authentication endpoints: POST `/api/auth/register`, POST `/api/auth/login`
- Task endpoints: GET/POST/PUT/DELETE `/api/{userId}/tasks`, PATCH `/api/{userId}/tasks/{id}/complete`
- Advanced endpoints: GET `/api/{userId}/tasks/upcoming`, `/overdue`, `/stats`, POST `/tasks/bulk-complete`, `/bulk-delete`
- Tag endpoints: GET/POST `/api/{userId}/tags`, POST/DELETE `/api/{userId}/tasks/{taskId}/tags/{tagId}`

**Third-Party Services**:
- Better Auth: Client-side session management (JWT validation in cookies)
- Vercel: Frontend deployment platform
- Date libraries: react-datepicker, date-fns for date handling

### Out of Scope

- Backend API development (covered in Step 1)
- AI chatbot interface (Phase III)
- Mobile native applications
- Server-side rendering for specific pages (all pages use client components where needed)
- Real-time updates via WebSocket (polling acceptable)

### Critical Path Items

1. Authentication flow (blocking all other features) - P0
2. API client with JWT handling - P0
3. Dashboard layout and task CRUD - P0
4. Responsive design validation - P0
5. FilterBar + Search implementation - P1
6. Stats widget (enables insights) - P1
7. Date picker and due dates - P2
8. Bulk operations UI - P2
9. Performance optimization (Lighthouse) - All phases
10. Accessibility audit (WCAG AA) - All phases

---

## 2. Key Decisions and Rationale

### 2.1 Authentication & Session Management

**Decision**: JWT tokens in HTTP-only cookies (Better Auth pattern)

**Options Considered**:
| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| HTTP-only cookies (JWT) | Automatic send on requests, immune to XSS, constitution mandate | Requires CORS credentials setup | **SELECTED** |
| localStorage (JWT) | Simpler client-side access | Vulnerable to XSS, not constitution compliant | Rejected |
| Session-based (server) | Standard approach, secure | Breaks stateless requirement, constitution violation | Rejected |

**Rationale**:
- Constitution explicitly mandates "JWT tokens in HTTP-only cookies (not localStorage)"
- Automatic credential inclusion via `credentials: 'include'` in fetch
- Protected against XSS attacks (JS cannot access HTTP-only cookies)
- Better Auth library provides best practices implementation

**Implementation**:
- Create `AuthContext` for global auth state (user, login, logout)
- Custom `useAuth()` hook for component access
- Middleware to protect routes (`/dashboard` requires authenticated session)
- Auto-login on mount if valid token present
- Token refresh/expiration handling (default 7 days per backend)

---

### 2.2 State Management Approach

**Decision**: React Hooks + Context API (no Redux/Zustand)

**Options Considered**:
| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| React Hooks + Context | Built-in, simple, constitution mandate | Potential prop drilling for nested components | **SELECTED** |
| Redux | Predictable, DevTools, battle-tested | Overkill for this scope, more boilerplate | Rejected |
| Zustand | Lightweight, simple API | Additional dependency, smaller ecosystem | Rejected |

**Rationale**:
- Constitution explicitly mandates "React Hooks (useState, useEffect)"
- Context API sufficient for auth + theme (two global concerns)
- Component state (filters, forms) managed locally with useState
- Custom hooks (`useFilters`, `useTasks`, `useOptimisticUpdate`) encapsulate complex logic

**Global Context Structure**:
```typescript
// AuthContext: { user, isLoading, error, login(), register(), logout() }
// ThemeContext: { isDark, toggleTheme() } - persisted in localStorage
```

**Component State Pattern**:
- Dashboard: `useState` for filters, pagination, selectedTasks, editingTask
- Forms: `useState` for form fields, validation errors, submitting state
- Custom hooks: `useFilters`, `useTasks`, `useTags` for API + local state

---

### 2.3 Performance Optimization Strategy

**Decision**: Progressive loading, optimistic updates, code splitting, image optimization

**Performance Targets**:
- Initial page load: <2 seconds (Lighthouse target: >90)
- Task list render: <500ms after API response
- Search response: <300ms (with 300ms debounce)
- Optimistic updates: <100ms visual feedback

**Implementation Strategy**:

1. **Code Splitting**:
   - Next.js automatic route-based splitting
   - Lazy load modals, date picker (P2 features)
   - Dynamic imports for heavy components

2. **Data Loading**:
   - Skeleton loaders during fetch
   - Pagination (default 20 items/page) instead of infinite scroll initially
   - Debounced search (300ms) to reduce API calls

3. **Optimistic Updates**:
   - Update UI immediately before API response
   - Revert on failure with error toast
   - Prevent double-submission with loading state

4. **Caching**:
   - Browser cache headers from Vercel
   - Client-side cache for tags (small dataset)
   - Refetch strategy: on window focus, on manual refresh

5. **Bundle Optimization**:
   - Tree-shaking unused code
   - Minify CSS via Tailwind
   - No unused dependencies in package.json

---

### 2.4 Accessibility Implementation Approach

**Decision**: WCAG AA compliance via semantic HTML + ARIA labels + keyboard navigation

**Accessibility Targets**:
- Keyboard navigation: All interactive elements accessible via Tab/Enter/Escape
- Color contrast: Minimum 4.5:1 (WCAG AA standard)
- Touch targets: Minimum 44px × 44px on mobile
- Focus indicators: Visible blue outline (Tailwind focus-ring)
- Screen reader support: Semantic HTML + ARIA labels on icons/buttons

**Implementation**:

1. **Semantic HTML**:
   - Use `<button>`, `<input>`, `<form>`, `<section>`, `<nav>` properly
   - Avoid `<div onclick>` anti-pattern
   - Proper heading hierarchy (h1 > h2 > h3)

2. **ARIA Labels**:
   ```tsx
   <button aria-label="Add new task">+ New</button>
   <input aria-label="Search tasks" placeholder="Search..." />
   <div role="alert" aria-live="polite">{errorMessage}</div>
   ```

3. **Keyboard Navigation**:
   - Ctrl+N: New task
   - Ctrl+F: Focus search
   - Ctrl+A: Select all (bulk operations)
   - Escape: Close modals
   - Tab: Navigate between form fields

4. **Focus Management**:
   - Visible focus ring on all interactive elements
   - Focus trap inside modals
   - Auto-focus on error messages

5. **Color & Contrast**:
   - Tailwind palette meets WCAG AA (tested)
   - Use color + icons (not color-only) for status indicators
   - Light mode default; dark mode toggle

---

### 2.5 Responsive Design Approach

**Decision**: Mobile-first Tailwind CSS breakpoints with semantic layout

**Breakpoints**:
- Mobile: 320px - 767px (sm: 640px)
- Tablet: 768px - 1023px (md: 768px, lg: 1024px)
- Desktop: 1024px+ (xl: 1280px, 2xl: 1536px)

**Layout Strategy**:

**Mobile (320px+)**:
- Single-column layout
- Sticky header with menu button
- Task list takes full width
- Modal/forms full-width overlay
- Touch targets: 44px+ for all buttons

**Tablet (768-1023px)**:
- Sidebar toggle (or collapsible)
- Two-column: Sidebar + Content
- Task list + detail panel
- Readable font sizes

**Desktop (1024px+)**:
- Three-column: Sidebar + Task List + Stats
- Max-width 1280px (centered)
- Multi-column dashboard
- Keyboard shortcuts enabled

**Tailwind Implementation**:
```tsx
<div className="grid grid-cols-1 md:grid-cols-[250px_1fr] lg:grid-cols-[250px_1fr_300px]">
  {/* Mobile: 1 col, Tablet: 2 col, Desktop: 3 col */}
</div>
```

---

### 2.6 Component Organization & Composition

**Decision**: Feature-based component structure with shared UI library

**Component Hierarchy**:

1. **Page Components** (`/app/**/page.tsx`):
   - Fetch initial data
   - Manage page-level state
   - Compose feature components

2. **Feature Components** (`/components/dashboard/*`):
   - Self-contained features (TaskForm, FilterBar, StatsWidget)
   - Handle own state and API calls via custom hooks
   - Compose shared UI components

3. **Shared UI Components** (`/components/shared/*`):
   - Reusable across features (Button, Modal, Input, Toast)
   - Stateless or minimal state
   - Accept props for customization

**Composition Pattern**:
```tsx
// Page
<DashboardPage>
  <StatsWidget />
  <TaskForm onSubmit={handleCreate} />
  <FilterBar onChange={handleFilter} />
  <TaskList tasks={tasks} onEdit={handleEdit} />
</DashboardPage>

// Feature uses shared components
<TaskForm>
  <Input name="title" />
  <Textarea name="description" />
  <Select name="priority" />
  <Button type="submit">Create Task</Button>
</TaskForm>
```

---

## 3. Interfaces and API Contracts

### 3.1 Frontend-Backend API Contracts

**Base URL**: `process.env.NEXT_PUBLIC_API_URL` (default: `http://localhost:8000`)

**Request Format**:
- Content-Type: `application/json`
- Credentials: `include` (sends HTTP-only cookies)
- Headers: `{ "Content-Type": "application/json" }`

**Response Format** (from backend):
```json
{
  "success": true,
  "data": { /* response body */ },
  "error": null,
  "message": "Operation successful"
}
```

### 3.2 Authentication Endpoints

**POST `/api/auth/register`**
- Request: `{ email, password, name }`
- Response: `{ user: { id, email, name }, token: "jwt..." }`
- Errors: 400 (validation), 409 (email exists)
- Frontend handling: Navigate to dashboard on success, show error toast on failure

**POST `/api/auth/login`**
- Request: `{ email, password }`
- Response: `{ user: { id, email, name }, token: "jwt..." }`
- Errors: 401 (invalid credentials)
- Frontend handling: Set auth context, navigate to dashboard, redirect to login on 401

**POST `/api/auth/logout`** (Optional - backend may handle via cookie expiry)
- Frontend handling: Clear auth context, clear cookies, navigate to login

### 3.3 Task Endpoints

**GET `/api/{userId}/tasks?page=1&limit=20&status=all&priority=all&tags=&search=&sort=created_at&order=desc`**
- Query params: `page`, `limit`, `status` (all/pending/completed), `priority` (all/high/medium/low), `tags` (comma-separated IDs), `search`, `sort` (created_at/due_date/priority/title), `order` (asc/desc)
- Response: `{ tasks: [...], pagination: { current_page, total_pages, total_items, items_per_page, has_next, has_prev } }`
- Frontend: Feed to TaskList, handle pagination clicks

**POST `/api/{userId}/tasks`**
- Request: `{ title, description?, priority?, due_date?, reminder_time?, recurrence_pattern?, recurrence_interval?, tag_ids? }`
- Response: `{ task: { id, user_id, title, ... } }`
- Frontend: Optimistic update, add to task list, reset form, show success toast

**PUT `/api/{userId}/tasks/{id}`**
- Request: `{ title?, description?, priority?, due_date?, reminder_time?, recurrence_pattern?, recurrence_interval?, tag_ids? }`
- Response: `{ task: { id, ... } }`
- Frontend: Optimistic update, show success toast

**DELETE `/api/{userId}/tasks/{id}`**
- Response: `{ success: true }`
- Frontend: Optimistic delete, show success toast, revert on error

**PATCH `/api/{userId}/tasks/{id}/complete`**
- Request: `{ completed: true/false }`
- Response: `{ task: { id, completed, completed_at } }`
- Frontend: Toggle checkbox visually, mark strikethrough

**GET `/api/{userId}/tasks/upcoming?days=7`**
- Response: `{ tasks: [...] }` (incomplete tasks due within N days)
- Frontend: Display in separate section above main list

**GET `/api/{userId}/tasks/overdue`**
- Response: `{ tasks: [...] }` (incomplete tasks past due date)
- Frontend: Display with red indicator at top

**POST `/api/{userId}/tasks/bulk-complete`**
- Request: `{ task_ids: [1, 2, 3] }`
- Response: `{ count: 3 }`
- Frontend: Optimistic update (mark all as complete), clear selection, show success

**POST `/api/{userId}/tasks/bulk-delete`**
- Request: `{ task_ids: [1, 2, 3] }`
- Response: `{ count: 3 }`
- Frontend: Optimistic delete (remove from list), show confirmation

**GET `/api/{userId}/tasks/stats`**
- Response: `{ total, completed, pending, completion_rate, overdue, due_today, due_this_week, by_priority: {...}, by_tag: {...} }`
- Frontend: Display in StatsWidget and StatsDashboard

### 3.4 Tag Endpoints

**GET `/api/{userId}/tags`**
- Response: `{ tags: [{ id, name, color }, ...] }`
- Frontend: Cache in component state, use in filters and task form

**POST `/api/{userId}/tags`**
- Request: `{ name, color? }`
- Response: `{ tag: { id, name, color } }`
- Frontend: Add to tags list, show success toast

**DELETE `/api/{userId}/tags/{id}`**
- Response: `{ success: true }`
- Frontend: Remove from tags list, remove from affected tasks, show success toast

**POST `/api/{userId}/tasks/{taskId}/tags`**
- Request: `{ tag_id }`
- Response: `{ task: { id, tags: [...] } }`
- Frontend: Add tag chip to task

**DELETE `/api/{userId}/tasks/{taskId}/tags/{tagId}`**
- Response: `{ success: true }`
- Frontend: Remove tag chip from task

### 3.5 Error Handling Strategy

**Standard Error Response**:
```json
{
  "success": false,
  "error": "VALIDATION_ERROR",
  "message": "Title is required"
}
```

**Frontend Error Handling**:
```typescript
// Centralized in api.ts
const handleApiError = (error: ApiError) => {
  if (error.status === 401) {
    // Unauthorized - redirect to login
    window.location.href = '/login';
  } else if (error.status === 403) {
    // Forbidden - show error toast (user isolation violation)
    showToast('error', 'Access denied');
  } else if (error.status === 400) {
    // Validation error - show field-specific error
    setFormErrors(error.fieldErrors);
  } else {
    // Generic error
    showToast('error', error.message || 'Something went wrong');
  }
};
```

### 3.6 Optimistic Update Pattern

```typescript
// Example: Complete a task
const handleToggleComplete = async (taskId: number) => {
  const oldTasks = tasks; // Store backup

  // Optimistic update
  setTasks(tasks.map(t => t.id === taskId ? { ...t, completed: !t.completed } : t));

  try {
    // API call
    await api.patch(`/tasks/${taskId}/complete`, {
      completed: !tasks.find(t => t.id === taskId)?.completed
    });
    showToast('success', 'Task updated');
  } catch (error) {
    // Rollback on failure
    setTasks(oldTasks);
    showToast('error', 'Failed to update task');
  }
};
```

---

## 4. Non-Functional Requirements and Budgets

### 4.1 Performance Targets

| Metric | Target | How Verified |
|--------|--------|--------------|
| Initial page load | <2 seconds | Lighthouse, Web Vitals |
| Task list render | <500ms after API response | React DevTools Profiler |
| Search response | <300ms with debounce | Manual testing |
| Optimistic updates | <100ms visual feedback | User perception |
| Lighthouse score | >90 overall | Lighthouse CI |
| CLS (Cumulative Layout Shift) | <0.1 | Web Vitals |
| FCP (First Contentful Paint) | <1.8s | Web Vitals |
| LCP (Largest Contentful Paint) | <2.5s | Web Vitals |

**Performance Optimization Tactics**:
- Next.js Image component for optimized images
- Code splitting by route (automatic in App Router)
- Lazy load heavy components (DatePicker, charts)
- Debounced search (300ms)
- Pagination instead of infinite scroll
- Skeleton loaders during fetch
- CSS optimization via Tailwind purge

---

### 4.2 Responsive Design Breakpoints

| Device | Width | Layout | Touch Target | Notes |
|--------|-------|--------|--------------|-------|
| Mobile | 320px - 767px | Single column | 44px+ | Primary persona (60%) |
| Tablet | 768px - 1023px | Two columns | 44px+ | Secondary persona |
| Desktop | 1024px+ | Multi-column (max 1280px) | Standard | Power user persona |

**Responsive Implementation**:
- Tailwind breakpoints: `sm:` (640px), `md:` (768px), `lg:` (1024px), `xl:` (1280px)
- Sticky header on mobile for navigation
- Collapsible sidebar on tablet/desktop
- Full-width modals on mobile, centered on desktop
- Font sizes: 16px min on mobile (no zoom required)
- No horizontal scrolling at any width

---

### 4.3 Browser Compatibility

**Supported Browsers**:
- Chrome 120+
- Firefox 121+
- Safari 17+
- Edge 120+

**Compatibility Approach**:
- Use Next.js default browser list (`.browserslistrc`)
- CSS Grid and Flexbox (widely supported)
- Modern JavaScript (no IE11 support)
- Graceful degradation for unsupported features (e.g., date picker fallback)

---

### 4.4 Accessibility (WCAG AA)

| Criterion | Implementation |
|-----------|-----------------|
| Keyboard navigation | Tab/Enter/Escape on all interactive elements |
| Color contrast | 4.5:1 minimum (Tailwind palette tested) |
| Touch targets | 44px × 44px minimum on mobile |
| Focus indicators | Visible blue outline (Tailwind focus-ring) |
| Semantic HTML | Proper use of `<button>`, `<input>`, `<form>`, `<section>` |
| ARIA labels | On buttons (aria-label), form inputs (aria-describedby), alerts (role="alert") |
| Form errors | Screen reader announcement via aria-live="polite" |
| Color + icons | Status indicators use icon + color (not color only) |
| Language | lang="en" on html element |

---

### 4.5 Security Requirements

| Requirement | Implementation |
|------------|-----------------|
| JWT in HTTP-only cookies | Automatic credential inclusion via `credentials: 'include'` |
| No sensitive data in localStorage | Only theme preference (safe) in localStorage |
| HTTPS enforced | Vercel default (auto-redirect http to https) |
| CORS headers | Backend handles CORS; frontend sends credentials |
| XSS protection | React auto-escapes JSX, no innerHTML without sanitization |
| CSRF protection | Better Auth library handles CSRF tokens |
| Input validation | Client-side validation + server-side enforcement |

---

### 4.6 SEO & Metadata

| Element | Implementation |
|---------|-----------------|
| Page titles | "Todo App - Dashboard", "Todo App - Login", etc. |
| Meta descriptions | "Manage tasks efficiently with our todo app" |
| Open Graph tags | og:title, og:description, og:image for sharing |
| Canonical URLs | Set on all pages to prevent duplicate content |
| Favicon | 32x32 PNG in `/public/favicon.ico` |
| robots.txt | Allow search indexing (login page marked noindex) |

---

## 5. Component Architecture

### 5.1 Page Routing Structure

```
/                          → Redirect to /dashboard (or /login if unauthenticated)
/login                     → LoginForm page (public)
/register                  → RegisterForm page (public)
/dashboard                 → Main dashboard (protected)
/404                       → Not found page
```

**Route Protection** (via middleware.ts):
```typescript
// Redirect unauthenticated users to /login
// Redirect authenticated users from /login to /dashboard
```

---

### 5.2 Shared UI Components Library

**Button Component**:
- Variants: primary (blue), secondary (gray), danger (red), disabled
- Sizes: sm, md (default), lg
- States: loading (spinner), disabled
- Example: `<Button variant="primary" size="md">Click me</Button>`

**Input Component**:
- Types: text, email, password, number
- States: normal, error (red border), disabled
- Icons: optional left/right icons
- Error message below input
- Example: `<Input type="email" placeholder="Email" error="Invalid email" />`

**Modal Component**:
- Backdrop overlay with click-to-close
- Title, body, footer (action buttons)
- Focus trap (keyboard navigation stays inside)
- Close button (X) and Escape key support
- Example: `<Modal title="Edit Task" onClose={...}>{content}</Modal>`

**Toast Notification**:
- Types: success (green), error (red), info (blue), warning (orange)
- Auto-dismiss after 3 seconds
- Dismissible with X button
- Position: top-right
- Max 3 toasts visible simultaneously
- Example: `showToast('success', 'Task created')`

**Spinner/Loading**:
- Inline spinner for buttons/inputs
- Full-page spinner during initial load
- Skeleton loader for task list
- Example: `{isLoading ? <Spinner /> : <TaskList />}`

**Badge Component**:
- Priority badges: High (red), Medium (yellow), Low (green)
- Tag badges: Custom color background + white text
- Dismissible variant (with X button)
- Example: `<Badge variant="high">High Priority</Badge>`

**ProgressBar Component**:
- Used in StatsWidget for completion rate
- Color-coded: 0-33% red, 34-66% yellow, 67-100% green
- Shows percentage label
- Example: `<ProgressBar value={65} />`

**Dropdown Component**:
- Keyboard navigable (arrow keys)
- Click-outside to close
- Optional search filter
- Example: `<Dropdown options={options} onChange={...} />`

---

### 5.3 Feature Components

**Authentication Pages** (P0):
- `LoginForm`: Email, password inputs, login/register link, form validation, loading state
- `RegisterForm`: Name, email, password, confirm password, validation, loading state

**Dashboard Components** (P0+):
- `StatsWidget`: Total, Completed, Pending, Completion Rate (P0)
- `TaskForm`: Title, description inputs, priority select, tag selector, due date (P2), submit/cancel buttons (P0)
- `TaskList`: Pagination, task items, empty state, loading skeleton (P0)
- `TaskItem`: Title, description, checkbox, edit button, delete button, priority badge, tags (P0)
- `FilterBar`: Status filter, priority filter, tag filter, search box, sort options (P1)
- `SearchBox`: Debounced search (300ms), clear button (X) (P1)
- `ActiveFilters`: Removable filter chips, "Clear All" button (P1)
- `TagManager`: Create tag, assign to tasks, delete tag (P1)
- `DatePicker`: Date input with calendar, time picker, future-only validation (P2)
- `StatsDashboard`: Charts (priority, tags), completion rate, stats breakdown (P2)
- `UpcomingTasks`: Tasks due within 7 days, collapsible section (P2)
- `OverdueTasks`: Overdue incomplete tasks, highlighted at top (P2)
- `BulkActions`: Select all/none, selected count, bulk complete/delete buttons (P2)

---

### 5.4 Layout Components

**Header**:
- Logo/app name (left)
- User menu dropdown (right)
  - Profile: Email, name
  - Dark mode toggle
  - Logout button
- Sticky at top on mobile
- Optional: Keyboard shortcut indicator (?)

**Footer** (Optional):
- Links to privacy, terms
- Copyright info
- Only on login/register pages

**Page Layout** (Auth pages):
- Centered form card (max 450px)
- Header with app name
- Form fields
- Submit button
- Link to alternate page (login ↔ register)

**Page Layout** (Dashboard):
- Header (sticky)
- Optional sidebar (collapsible on mobile)
- Main content area
  - Stats widget or dashboard
  - Task form
  - Filter bar
  - Task list

---

## 6. Implementation Phases

### Phase 1: Basic Level (P0 - Critical)
**Estimated**: 15 tasks | **Duration**: 2-3 weeks

**Entry Criteria**:
- Backend API (Step 1) deployed and tested
- Frontend repository created with Next.js + TypeScript
- Development environment setup (Node 20+, npm, env vars)

**Tasks** (High level):
1. Initialize Next.js project with TypeScript + Tailwind + ESLint
2. Set up project structure (src/, components/, lib/, app/)
3. Configure environment variables (API_URL, auth secret, etc.)
4. Implement AuthContext + useAuth hook
5. Build UI component library (Button, Input, Modal, Toast, Spinner)
6. Create Layout component (Header with user menu, Footer)
7. Build LoginForm + RegisterForm components
8. Implement auth middleware (protected routes)
9. Create Dashboard layout and TaskForm component
10. Implement TaskList + TaskItem components
11. Build API client (centralized fetch with auth)
12. Implement Task CRUD (create, read, update, delete, toggle complete)
13. Add loading/error states and empty state
14. Implement responsive design (mobile/tablet/desktop)
15. Test all P0 features on multiple devices

**Exit Criteria**:
- User can register, login, logout
- Authenticated users see their tasks on dashboard
- Users can create, edit, delete, complete tasks
- App is fully responsive (mobile, tablet, desktop)
- All touch targets >= 44px
- No horizontal scrolling
- Lighthouse score >= 80

---

### Phase 2: Intermediate Level (P1 - High Priority)
**Estimated**: 12 tasks | **Duration**: 2-3 weeks
**Dependencies**: Phase 1 complete

**Tasks**:
1. Add priority field to Task model and UI
2. Build priority dropdown + color badges (High/Medium/Low)
3. Implement tag creation and management (TagManager component)
4. Add tag assignment UI in TaskForm
5. Implement status filter (All/Pending/Completed)
6. Implement priority filter
7. Implement tag filter (multi-select, OR logic)
8. Build SearchBox with 300ms debounce
9. Implement sort options (created_at, priority, title)
10. Create ActiveFilters component (removable chips)
11. Build StatsWidget (Total, Completed, Pending, Completion Rate %)
12. Optimize filtering/search performance + test

**Exit Criteria**:
- Users can set and filter by priority
- Users can create, assign, and filter by tags
- Search works with 300ms debounce
- Active filters display as removable chips
- Stats widget shows accurate counts
- All P1 features responsive
- Lighthouse score >= 85

---

### Phase 3: Advanced Level (P2 - Medium Priority)
**Estimated**: 8 tasks | **Duration**: 2-3 weeks
**Dependencies**: Phase 2 complete

**Tasks**:
1. Implement date picker (DatePicker component) + due date validation
2. Add reminder time selector
3. Build UpcomingTasks section (next 7 days)
4. Build OverdueTasks section (highlighted at top)
5. Implement recurring task UI (recurrence selector + pattern preview)
6. Build bulk operations mode (multi-select, bulk complete/delete)
7. Build advanced StatsDashboard with charts (priority, tags distribution)
8. Implement pagination or infinite scroll
9. Implement optimistic updates with rollback
10. Add keyboard shortcuts (Ctrl+N, Ctrl+F, Ctrl+A, Esc, ?)
11. Add dark mode toggle (localStorage persistence)
12. Add export functionality (CSV, JSON)
13. Performance optimization (code splitting, lazy loading, bundle analysis)
14. Accessibility audit (WCAG AA compliance check)
15. Final testing, polish, and Vercel deployment

**Exit Criteria**:
- Users can set due dates and reminders
- Upcoming/overdue sections work correctly
- Recurring tasks display and function
- Bulk operations work with UI feedback
- Advanced stats dashboard displays charts
- Optimistic updates feel instant
- Keyboard shortcuts functional
- Dark mode toggle works with persistence
- Export to CSV/JSON works
- Lighthouse score > 90
- All interactive elements keyboard accessible
- Color contrast meets WCAG AA (4.5:1)
- Screen reader navigation functional

---

### Entry/Exit Criteria Summary

| Phase | Entry Criteria | Exit Criteria |
|-------|---|---|
| P0 | Backend working, Next.js project created | Users can do basic CRUD, responsive, Lighthouse ≥80 |
| P1 | P0 complete | Filtering/search work, stats show, Lighthouse ≥85 |
| P2 | P1 complete | Advanced features work, a11y compliant, Lighthouse >90 |

---

## 7. Operational Readiness

### 7.1 Deployment Strategy

**Platform**: Vercel (Next.js native deployment)

**Pre-Deployment Checklist**:
- [ ] All environment variables configured (NEXT_PUBLIC_API_URL, etc.)
- [ ] Build succeeds without warnings (`npm run build`)
- [ ] Lighthouse score > 90
- [ ] All tests passing
- [ ] No console errors in production build
- [ ] HTTPS enforced (Vercel default)
- [ ] Security headers configured (CSP, HSTS)
- [ ] Error tracking setup (e.g., Sentry)

**Deployment Workflow**:
1. Push to `2-frontend-dev` branch
2. GitHub Actions runs tests/lint/build
3. Merge to `main` (or create PR)
4. Vercel auto-deploys from `main`
5. Production URL: `https://todo-app.vercel.app` (example)

**Environment Configuration**:
```bash
# .env.local (development, gitignored)
NEXT_PUBLIC_API_URL=http://localhost:8000
BETTER_AUTH_SECRET=dev-secret-key

# .env.production (Vercel)
NEXT_PUBLIC_API_URL=https://api.todo-evolution.com
```

---

### 7.2 Development Setup

**Prerequisites**:
- Node.js 20+
- npm 10+
- Git
- Code editor (VS Code recommended)

**Setup Steps**:
```bash
# 1. Clone repo
git clone <repo-url>
cd fullstack_todo_app

# 2. Install dependencies
cd frontend
npm install

# 3. Create .env.local
cp .env.example .env.local
# Edit with local backend URL

# 4. Start dev server
npm run dev
# Opens http://localhost:3000

# 5. Start backend (in separate terminal)
cd backend
python -m uvicorn src.main:app --reload
```

**Available Scripts**:
```bash
npm run dev         # Start development server
npm run build       # Build for production
npm start          # Start production server
npm run lint       # Run ESLint
npm run format     # Run Prettier
npm test           # Run tests
npm run type-check # TypeScript check
```

---

### 7.3 Build Process

**Build Configuration** (next.config.js):
```javascript
{
  typescript: { tsflag: true },      // Strict type checking
  eslint: { dirs: ['src', 'app'] },  // Lint on build
  images: { unoptimized: true },     // For Vercel
  experimental: { serverActions: true } // If using server actions
}
```

**Build Output**:
- `.next/` directory (static files for deployment)
- ~2-3 MB bundle size (with compression)

---

### 7.4 Testing Approach

**Testing Strategy**:
- **Unit Tests**: Component rendering, utility functions (Jest + React Testing Library)
- **Integration Tests**: Auth flow, task CRUD, filtering
- **E2E Tests**: Full user journeys (Playwright or Cypress) - optional for MVP
- **Visual Regression**: Manual testing on mobile/tablet/desktop

**Test Example**:
```typescript
// LoginForm.test.tsx
describe('LoginForm', () => {
  it('submits form with valid email and password', async () => {
    render(<LoginForm />);
    await userEvent.type(screen.getByLabelText('Email'), 'test@example.com');
    await userEvent.type(screen.getByLabelText('Password'), 'password123');
    await userEvent.click(screen.getByRole('button', { name: /login/i }));
    expect(mockLogin).toHaveBeenCalledWith('test@example.com', 'password123');
  });
});
```

**Test Coverage Target**: >80% statements + branches (for critical paths)

---

## 8. Risk Analysis and Mitigation

### Top 3 Risks

**Risk 1: Performance Degradation with Large Task Lists**
- **Blast Radius**: Users with 1000+ tasks experience slow UI (>500ms render)
- **Mitigation**:
  - Implement pagination (default 20 items/page, max 100)
  - Use windowing library (react-window) if infinite scroll needed
  - Lazy load task details on click
  - Test with 1000+ items before Phase 2 release

**Risk 2: Authentication / Session Timeout Issues**
- **Blast Radius**: Users get logged out unexpectedly, data loss on unsaved forms
- **Mitigation**:
  - Implement token refresh logic (backend returns new token before expiry)
  - Save form state to sessionStorage as backup
  - Handle 401 responses gracefully (redirect to login with return URL)
  - Test token expiration scenarios

**Risk 3: Accessibility Regression**
- **Blast Radius**: Users with disabilities cannot use app (keyboard, screen readers)
- **Mitigation**:
  - Automated accessibility testing (axe-core, jest-axe)
  - Manual WCAG AA audit before release
  - Keyboard navigation testing on all pages
  - Screen reader testing (NVDA, VoiceOver)
  - Include a11y checklists in PR review

---

## 9. Definition of Done

### What Constitutes a Completed Feature

**Code Quality Gates**:
- [ ] TypeScript strict mode: No `any` types, all types explicit
- [ ] ESLint: No warnings or errors
- [ ] Prettier: Code formatted (auto-format on save)
- [ ] No console errors or warnings in development build
- [ ] No unused imports or variables

**Testing Gates**:
- [ ] Unit tests written for components and utilities (>80% coverage for critical paths)
- [ ] Manual testing completed on Chrome, Firefox, Safari (latest 2 versions)
- [ ] Responsive design tested: mobile (320px), tablet (768px), desktop (1024px)
- [ ] Accessibility tested: keyboard navigation, screen reader, focus visible
- [ ] Performance tested: Lighthouse >90, <2s load time

**Performance & UX Gates**:
- [ ] Lighthouse score >90 (Performance, Accessibility, Best Practices, SEO)
- [ ] < 2 seconds initial page load (Web Vitals FCP)
- [ ] < 500ms task list render after API response
- [ ] No horizontal scrolling at any viewport width
- [ ] Touch targets >= 44px on mobile
- [ ] Color contrast >= 4.5:1 (WCAG AA)

**Documentation Gates**:
- [ ] Code comments for complex logic
- [ ] Task ID references in function docstrings
- [ ] README updated if new dependencies added
- [ ] Environment variables documented

**Review & Approval Gates**:
- [ ] Code review approved (semantic, performance, accessibility)
- [ ] No merge conflicts
- [ ] All tests passing in CI/CD
- [ ] Vercel preview URL deployed and working

---

## Critical Files for Implementation

Based on the architecture and dependencies, these are the most critical files:

1. **`/frontend/src/lib/api.ts`** - Centralized API client with auth handling, error management, and optimistic update helpers. This is the single source of truth for all backend communication and affects every feature.

2. **`/frontend/src/lib/context/AuthContext.tsx`** - Global authentication state provider managing user session, login/logout, and protected route access. Critical for security and foundational to all authenticated features.

3. **`/frontend/src/components/shared/Modal.tsx`** - Reusable modal component used in task editing, tag management, confirmations, and bulk operations. Architectural foundation for dialog-based UX.

4. **`/frontend/src/app/dashboard/page.tsx`** - Main dashboard page orchestrating layout, state management, and composition of all task management features. Central hub of the application.

5. **`/frontend/next.config.js`** - Build configuration affecting performance optimization, TypeScript checking, ESLint integration, and Vercel deployment settings. Critical for meeting performance targets and code quality standards.

---

**Status**: Ready for Task Generation Phase
**Next Steps**: Run `/sp.tasks` to generate detailed, actionable implementation tasks with acceptance criteria
