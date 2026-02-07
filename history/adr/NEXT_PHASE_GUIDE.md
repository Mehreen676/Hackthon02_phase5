# Next Phase Implementation Guide

**Current Status**: Phase 2 Foundation + Phase 3-4 MVP Complete
**Ready for**: Phase 5 (Responsive Design) or Phase 6 (US4: Tags & Priorities)

---

## Recommended Implementation Order

### Option 1: Complete MVP Features First (US3-US6)
**Estimated Time**: 2-3 weeks
**Enables**: Feature-rich app with filtering and stats

1. **Phase 5: Responsive Design Validation** (T060-T071)
   - Test existing layouts at 320px, 768px, 1024px
   - Verify no horizontal scrolling
   - Check touch targets are 44px+
   - Run Lighthouse audit

2. **Phase 6: Task Organization** (T072-T083)
   - **Files to Create**:
     - `frontend/src/components/dashboard/TagManager.tsx`
     - `frontend/src/lib/hooks/useTags.ts`
   - **Changes Needed**:
     - Add `priority` and `tags` fields to Task type (already done!)
     - Update TaskForm to show tag selector (already done!)
     - Add tag API calls (already done in api.ts!)
   - **Work**: Connect UI to existing API methods
   - **Complexity**: Low (mostly wiring existing code)

3. **Phase 7: Search, Filter & Sort** (T084-T098)
   - **Files to Create**:
     - `frontend/src/components/dashboard/FilterBar.tsx`
     - `frontend/src/components/dashboard/SearchBox.tsx`
     - `frontend/src/components/dashboard/ActiveFilters.tsx`
     - `frontend/src/lib/hooks/useFilters.ts`
     - `frontend/src/lib/hooks/useDebounce.ts`
   - **Implementation Notes**:
     - FilterBar contains Status, Priority, Tags filters + Search + Sort
     - SearchBox is debounced (300ms) with clear button
     - ActiveFilters shows removable chips
     - useFilters manages filter state
     - useDebounce prevents excessive API calls
   - **Complexity**: Medium (state management across components)

4. **Phase 8: Task Statistics** (T099-T105)
   - **Files to Create**:
     - `frontend/src/components/dashboard/StatsWidget.tsx`
     - Update `frontend/src/components/shared/ProgressBar.tsx` (T021)
   - **Implementation Notes**:
     - StatsWidget calculates Total, Completed, Pending, Completion Rate
     - Uses existing api.getTaskStats() method
     - Color-coded progress bar (0-33% red, 34-66% yellow, 67-100% green)
   - **Complexity**: Low (mostly UI, stats calculation straightforward)

### Option 2: Complete Phase 2 Foundation First (T012-T034)
**Estimated Time**: 1 week
**Enables**: Better code organization, easier to extend

1. **T012-T013**: Validation & Constants
   - Create validation utilities for email, password, title
   - Create constants for colors, API endpoints, keyboard shortcuts
   - Low complexity, helps with consistency

2. **T016**: Checkbox Component
   - Standalone component for reuse in bulk operations
   - Low complexity

3. **T021-T022**: ProgressBar & Dropdown
   - Needed for stats and advanced features
   - Medium complexity

4. **T026-T030**: Advanced Hooks
   - useFilters: Manage filter state
   - useTasks: Wrap task CRUD with caching
   - useTags: Wrap tag operations with caching
   - useOptimisticUpdate: Helper for optimistic updates
   - useDebounce: Debounce function for search
   - Medium complexity, used in later phases

5. **T033-T034**: Linting Config
   - Setup Prettier and ESLint with strict rules
   - Low complexity

---

## Quick Implementation Paths

### Path A: "Quick MVP" (1-2 weeks)
Focus on user-facing features that enable the MVP demo:

```
Current → T072-T083 (Tags/Priority) → T084-T098 (Filter/Search)
         → T099-T105 (Stats) → T060-T071 (Responsive Validation)
         → Deploy to Vercel
```

**Result**: Full P0+P1 feature set, ready to demo

### Path B: "Code Quality" (1-2 weeks)
Focus on foundation and architecture before adding more features:

```
Current → T012-T034 (Foundation completion) → T072-T083 (Tags)
         → T084-T098 (Filter) → T099-T105 (Stats) → Deploy
```

**Result**: Cleaner codebase, easier to maintain and extend

### Path C: "Advanced Features" (3-4 weeks)
Skip intermediate features, go straight to power user features:

```
Current → T119-T125 (Recurring Tasks) → T126-T137 (Bulk Ops)
         → T147-T169 (Keyboard Shortcuts, Dark Mode, Export)
         → Deploy
```

**Result**: Wow-factor features, but less filtering/organization

---

## Detailed Next Task: T072-T083 (Tags & Priorities)

These are ready to implement immediately since most infrastructure is done.

### Files Already Created
- ✅ Task type with `priority` and `tags` fields
- ✅ API client methods: `getTags()`, `createTag()`, `deleteTag()`, `addTagToTask()`, `removeTagFromTask()`
- ✅ TaskForm already has priority selector and tag checkboxes
- ✅ TaskItem already displays priority badge and tags

### What's Missing
1. **TagManager Component** (T073)
   ```typescript
   // frontend/src/components/dashboard/TagManager.tsx
   // Shows list of tags, create form, delete buttons
   // Props: tags, onCreateTag, onDeleteTag, onSelectTag
   ```

2. **useTags Hook** (T076)
   ```typescript
   // frontend/src/components/dashboard/useTags.ts
   // Wraps api.getTags(), api.createTag(), api.deleteTag()
   // Returns: tags, loading, error, createTag(), deleteTag()
   ```

3. **Integration in Dashboard** (T050)
   - Import useTags hook
   - Load tags on mount
   - Pass tags to TaskForm
   - Add TagManager modal/panel
   - Update TaskItem to show tags

### Estimated Time: 2-4 hours
### Complexity: Low-Medium
### Blocks: US5 (filtering by tags), US6 (stats by tags)

---

## Detailed Next Task: T084-T098 (Filtering & Search)

Build on top of Tags & Priorities.

### Files Already Created
- ✅ Filter state types
- ✅ API client getTasks() accepts filter params
- ✅ TaskList and TaskItem components ready

### What's Needed
1. **FilterBar Component** (T084)
   - Status dropdown (All/Pending/Completed)
   - Priority dropdown (All/High/Medium/Low)
   - Tag multi-select
   - Sort selector (created_at/due_date/priority/title)
   - Sort order toggle (asc/desc)

2. **SearchBox Component** (T085)
   - Text input with debounce
   - Clear button (X icon)
   - useDebounce hook for 300ms delay

3. **ActiveFilters Component** (T086)
   - Show removable chips for active filters
   - "Clear All" button
   - Visual indicator of active filter count

4. **useFilters Hook** (T088)
   - Manage filter state (status, priority, tags, searchQuery, sortBy, sortOrder)
   - Callback functions to update each filter
   - Clear all filters

5. **Filter Logic in useTasks** (T089)
   - Apply filters to task list
   - AND logic between filter types (status AND priority AND tags)
   - OR logic within tags (task with Tag1 OR Tag2)
   - Apply sort order
   - Debounced search

### Estimated Time: 6-8 hours
### Complexity: Medium
### Blocks: US6 (stats), US7 (due dates in sorted view)

---

## Template Code for Next Implementations

### useFilters Hook Template
```typescript
// frontend/src/lib/hooks/useFilters.ts
import { useState, useCallback } from 'react';
import { FilterState } from '@/lib/types/index';

export function useFilters(initialState?: Partial<FilterState>) {
  const [filters, setFilters] = useState<FilterState>({
    status: 'all',
    priority: 'all',
    selectedTags: [],
    searchQuery: '',
    sortBy: 'created_at',
    sortOrder: 'desc',
    ...initialState,
  });

  const setStatus = useCallback((status) => {
    setFilters(prev => ({ ...prev, status }));
  }, []);

  const setPriority = useCallback((priority) => {
    setFilters(prev => ({ ...prev, priority }));
  }, []);

  // ... other setters ...

  const clearAll = useCallback(() => {
    setFilters({
      status: 'all',
      priority: 'all',
      selectedTags: [],
      searchQuery: '',
      sortBy: 'created_at',
      sortOrder: 'desc',
    });
  }, []);

  return { filters, setStatus, setPriority, /* ... */, clearAll };
}
```

### useDebounce Hook Template
```typescript
// frontend/src/lib/hooks/useDebounce.ts
import { useState, useEffect } from 'react';

export function useDebounce<T>(value: T, delay: number = 300): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => clearTimeout(handler);
  }, [value, delay]);

  return debouncedValue;
}
```

---

## Risk Assessment

### Risk 1: Performance with Large Task Lists
**Mitigation**: Implement pagination (already in api.getTasks support)
- Show 20 tasks per page by default
- Add "Load More" or pagination controls

### Risk 2: Accessibility Regression
**Mitigation**: Continue using semantic HTML and ARIA labels
- Test FilterBar with keyboard navigation
- Test that filter changes announced to screen readers

### Risk 3: State Management Complexity
**Mitigation**: Keep hooks focused, test filter combinations
- Unit test useFilters with different combinations
- Test that filter state persists correctly during updates

---

## Testing Checklist for Next Phase

After implementing each feature, verify:

- [ ] All new components render without errors
- [ ] TypeScript strict mode passes (`npm run type-check`)
- [ ] ESLint passes (`npm run lint`)
- [ ] No console warnings or errors
- [ ] Form inputs accept user input correctly
- [ ] API calls include proper auth headers
- [ ] Error states display appropriately
- [ ] Loading states show spinners
- [ ] Empty states show helpful messages
- [ ] Keyboard navigation works (Tab, Enter, Escape)
- [ ] Screen reader can navigate all elements
- [ ] Touch targets are 44px+ on mobile
- [ ] No horizontal scrolling at any viewport

---

## Remaining User Stories (Phases 9-14)

After completing P0+P1 (US1-US6):

- **US7 (P2)**: Due dates & reminders (T106-T118)
- **US8 (P2)**: Recurring tasks (T119-T125)
- **US9 (P2)**: Bulk operations (T126-T137)
- **US10 (P2)**: Advanced stats dashboard (T138-T146)
- **US11 (P2)**: Advanced UX features (T147-T169)
  - Keyboard shortcuts (Ctrl+N, Ctrl+F, etc.)
  - Dark mode (already partially done!)
  - Export to CSV/JSON
  - Pagination or infinite scroll
  - Optimistic update enhancements

---

## Deployment Checklist

Before deploying to Vercel:

- [ ] All P0 features working (auth, CRUD, responsive)
- [ ] All P1 features working (tags, filtering, stats)
- [ ] Environment variables set (.env.example completed)
- [ ] Build succeeds: `npm run build`
- [ ] No TypeScript errors: `npm run type-check`
- [ ] Lighthouse score > 80 (target > 90)
- [ ] Tested on Chrome, Firefox, Safari (latest)
- [ ] Tested on mobile (iPhone/Android)
- [ ] Tested on tablet (iPad)
- [ ] All major user flows tested (register → create → filter → delete)

---

## Recommended Next Implementation Session

Start with **T072-T083 (Tags & Priorities Integration)**:
1. Create TagManager component
2. Create useTags hook
3. Wire tags into dashboard
4. Test create/delete/assign tags
5. Verify tags display on tasks

**Estimated time**: 2-3 hours
**Priority**: HIGH (unblocks filtering and stats)
**Difficulty**: LOW-MEDIUM

Then move to **T084-T098 (Filtering & Search)**:
1. Create FilterBar component
2. Create SearchBox component
3. Create useFilters hook
4. Create useDebounce hook
5. Integrate into dashboard
6. Test all filter combinations

**Estimated time**: 4-6 hours
**Priority**: HIGH (completes P0+P1 MVP)
**Difficulty**: MEDIUM

---

**Questions?** Refer to:
- Spec: `/specs/2-frontend-dev/spec.md`
- Plan: `/specs/2-frontend-dev/plan.md`
- Tasks: `/specs/2-frontend-dev/tasks.md` (now updated with progress)
- Existing code: `/frontend/src/` (well-commented and organized)
