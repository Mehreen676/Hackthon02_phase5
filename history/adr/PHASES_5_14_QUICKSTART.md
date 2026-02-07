# Phase 5-14 Components Quick Start Guide

**Status**: All components ready for dashboard integration
**Estimated Integration Time**: 2-3 hours to wire up everything
**Dependencies**: All components are standalone and can be integrated independently

---

## What Was Built

### 8 Production-Ready Components

| Component | Location | Purpose | Ready? |
|-----------|----------|---------|--------|
| TagManager | `/dashboard/TagManager.tsx` | Create/manage tags with color picker | ✅ |
| SearchBox | `/dashboard/SearchBox.tsx` | Debounced search input (300ms) | ✅ |
| FilterBar | `/dashboard/FilterBar.tsx` | Status/Priority/Tags/Sort filters | ✅ |
| StatsWidget | `/dashboard/StatsWidget.tsx` | Real-time task statistics | ✅ |
| DatePickerComponent | `/dashboard/DatePickerComponent.tsx` | HTML5 date picker (future-only) | ✅ |
| UpcomingTasks | `/dashboard/UpcomingTasks.tsx` | 7-day upcoming tasks section | ✅ |
| OverdueTasks | `/dashboard/OverdueTasks.tsx` | Red alert overdue section | ✅ |
| BulkActions | `/dashboard/BulkActions.tsx` | Bulk complete/delete with confirm | ✅ |
| TaskForm | `/dashboard/TaskForm.tsx` | EXTENDED with due date + recurrence | ✅ |

### 3 Documentation Guides

| Guide | Purpose | Pages | Status |
|-------|---------|-------|--------|
| PHASES_5_14_IMPLEMENTATION.md | Full architecture & integration guide | 15+ | ✅ |
| ACCESSIBILITY_CHECKLIST.md | WCAG AA compliance checklist | 10+ | ✅ |
| PERFORMANCE_GUIDE.md | Lighthouse optimization guide | 10+ | ✅ |

---

## Quick Copy-Paste Integration

### 1. Update Dashboard Page

File: `/frontend/src/app/dashboard/page.tsx`

```tsx
'use client';

import React, { useState, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/hooks/useAuth';
import { useTasks } from '@/lib/hooks/useTasks';
import { useTags } from '@/lib/hooks/useTags';
import { useFilters } from '@/lib/hooks/useFilters';
import { useToast } from '@/components/shared/Toast';

import { Layout } from '@/components/shared/Layout';
import { StatsWidget } from '@/components/dashboard/StatsWidget';
import { OverdueTasks } from '@/components/dashboard/OverdueTasks';
import { UpcomingTasks } from '@/components/dashboard/UpcomingTasks';
import { TagManager } from '@/components/dashboard/TagManager';
import { FilterBar } from '@/components/dashboard/FilterBar';
import { TaskList } from '@/components/dashboard/TaskList';
import { TaskForm } from '@/components/dashboard/TaskForm';
import { Modal } from '@/components/shared/Modal';
import { Button } from '@/components/shared/Button';
import { BulkActions } from '@/components/dashboard/BulkActions';

export default function DashboardPage() {
  const router = useRouter();
  const { user, loading: authLoading } = useAuth();
  const { addToast } = useToast();

  // Core data fetching
  const {
    tasks,
    stats,
    loading: tasksLoading,
    error: tasksError,
    createTask,
    updateTask,
    deleteTask,
    toggleTaskComplete,
  } = useTasks();

  const { tags, createTag, deleteTag, loading: tagsLoading } = useTags();

  // Filter and search state
  const { filters, setFilters } = useFilters();

  // Bulk operations state
  const [bulkMode, setBulkMode] = useState(false);
  const [selectedTaskIds, setSelectedTaskIds] = useState<string[]>([]);

  // Modal state for task editing
  const [editingTask, setEditingTask] = useState<any>(null);
  const [showTaskModal, setShowTaskModal] = useState(false);
  const [showCreateForm, setShowCreateForm] = useState(false);

  // Apply filters to tasks
  const filteredTasks = useMemo(() => {
    let result = tasks;

    // Status filter
    if (filters.status !== 'all') {
      result = result.filter(t =>
        filters.status === 'completed' ? t.completed : !t.completed
      );
    }

    // Priority filter
    if (filters.priority !== 'all') {
      result = result.filter(t => t.priority === filters.priority);
    }

    // Tags filter (OR logic)
    if (filters.selectedTags.length > 0) {
      result = result.filter(t =>
        t.tags?.some(tag => filters.selectedTags.includes(tag.id))
      );
    }

    // Search (case-insensitive)
    if (filters.searchQuery) {
      const query = filters.searchQuery.toLowerCase();
      result = result.filter(t =>
        t.title.toLowerCase().includes(query) ||
        t.description?.toLowerCase().includes(query)
      );
    }

    // Sorting
    result = result.sort((a, b) => {
      let comparison = 0;
      switch (filters.sortBy) {
        case 'created_at':
          comparison = new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime();
          break;
        case 'title':
          comparison = a.title.localeCompare(b.title);
          break;
        case 'priority': {
          const priorityOrder = { high: 3, medium: 2, low: 1 };
          comparison = (priorityOrder[a.priority || 'low'] || 0) - (priorityOrder[b.priority || 'low'] || 0);
          break;
        }
        default:
          comparison = 0;
      }
      return filters.sortOrder === 'asc' ? comparison : -comparison;
    });

    return result;
  }, [tasks, filters]);

  // Protect route
  if (authLoading) return <Layout><p>Loading...</p></Layout>;
  if (!user) {
    router.push('/login');
    return null;
  }

  // Task handlers
  const handleCreateTask = async (data: Partial<any>) => {
    try {
      await createTask(data);
      setShowCreateForm(false);
      addToast({ type: 'success', message: 'Task created!' });
    } catch (error: any) {
      addToast({ type: 'error', message: error?.message || 'Failed to create task' });
    }
  };

  const handleUpdateTask = async (data: Partial<any>) => {
    try {
      if (!editingTask) return;
      await updateTask(editingTask.id, data);
      setShowTaskModal(false);
      setEditingTask(null);
      addToast({ type: 'success', message: 'Task updated!' });
    } catch (error: any) {
      addToast({ type: 'error', message: error?.message || 'Failed to update task' });
    }
  };

  const handleDeleteTask = async (taskId: string) => {
    try {
      await deleteTask(taskId);
      addToast({ type: 'success', message: 'Task deleted!' });
    } catch (error: any) {
      addToast({ type: 'error', message: error?.message || 'Failed to delete task' });
    }
  };

  const handleToggleComplete = async (taskId: string, completed: boolean) => {
    try {
      await toggleTaskComplete(taskId, completed);
    } catch (error: any) {
      addToast({ type: 'error', message: error?.message || 'Failed to update task' });
    }
  };

  // Filter handlers
  const handleStatusChange = (status: any) => {
    setFilters({ ...filters, status });
  };

  const handlePriorityChange = (priority: any) => {
    setFilters({ ...filters, priority });
  };

  const handleTagsChange = (selectedTags: string[]) => {
    setFilters({ ...filters, selectedTags });
  };

  const handleSearchChange = (query: string) => {
    setFilters({ ...filters, searchQuery: query });
  };

  const handleSortChange = (sortBy: string, sortOrder: 'asc' | 'desc') => {
    setFilters({ ...filters, sortBy: sortBy as any, sortOrder });
  };

  const handleClearAll = () => {
    setFilters({
      status: 'all',
      priority: 'all',
      selectedTags: [],
      searchQuery: '',
      sortBy: 'created_at',
      sortOrder: 'desc',
    });
  };

  // Bulk operations handlers
  const handleSelectAll = () => {
    setSelectedTaskIds(filteredTasks.map(t => t.id));
  };

  const handleDeselectAll = () => {
    setSelectedTaskIds([]);
  };

  const handleBulkComplete = async () => {
    try {
      // TODO: Wire to API: await api.bulkComplete(selectedTaskIds)
      // For now, complete individually
      await Promise.all(
        selectedTaskIds.map(id => toggleTaskComplete(id, true))
      );
      setSelectedTaskIds([]);
      setBulkMode(false);
      addToast({ type: 'success', message: `Marked ${selectedTaskIds.length} tasks complete!` });
    } catch (error: any) {
      addToast({ type: 'error', message: 'Bulk complete failed' });
    }
  };

  const handleBulkDelete = async () => {
    try {
      // TODO: Wire to API: await api.bulkDelete(selectedTaskIds)
      // For now, delete individually
      await Promise.all(
        selectedTaskIds.map(id => deleteTask(id))
      );
      setSelectedTaskIds([]);
      setBulkMode(false);
      addToast({ type: 'success', message: `Deleted ${selectedTaskIds.length} tasks!` });
    } catch (error: any) {
      addToast({ type: 'error', message: 'Bulk delete failed' });
    }
  };

  // Tag handlers
  const handleCreateTag = async (name: string, color: string) => {
    try {
      await createTag(name, color);
      addToast({ type: 'success', message: 'Tag created!' });
    } catch (error: any) {
      addToast({ type: 'error', message: error?.message || 'Failed to create tag' });
    }
  };

  const handleDeleteTag = async (tagId: string) => {
    try {
      await deleteTag(tagId);
      addToast({ type: 'success', message: 'Tag deleted!' });
    } catch (error: any) {
      addToast({ type: 'error', message: error?.message || 'Failed to delete tag' });
    }
  };

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            Welcome, {user?.name || 'User'}!
          </h1>
          <div className="flex gap-2">
            <Button
              variant={bulkMode ? 'danger' : 'secondary'}
              onClick={() => {
                setBulkMode(!bulkMode);
                setSelectedTaskIds([]);
              }}
            >
              {bulkMode ? 'Exit Bulk' : 'Bulk Mode'}
            </Button>
            <Button
              variant="primary"
              onClick={() => setShowCreateForm(!showCreateForm)}
            >
              + New Task
            </Button>
          </div>
        </div>

        {/* Create form toggle */}
        {showCreateForm && (
          <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
            <h2 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">Create Task</h2>
            <TaskForm
              tags={tags}
              onSubmit={handleCreateTask}
              onCancel={() => setShowCreateForm(false)}
              loading={tasksLoading}
            />
          </div>
        )}

        {/* Stats Widget */}
        <StatsWidget stats={stats} loading={tasksLoading} />

        {/* Alerts */}
        <OverdueTasks
          tasks={tasks}
          onEdit={task => {
            setEditingTask(task);
            setShowTaskModal(true);
          }}
          onDelete={handleDeleteTask}
          onToggleComplete={handleToggleComplete}
        />

        <UpcomingTasks
          tasks={tasks}
          onEdit={task => {
            setEditingTask(task);
            setShowTaskModal(true);
          }}
          onDelete={handleDeleteTask}
          onToggleComplete={handleToggleComplete}
        />

        {/* Tag Manager */}
        <TagManager
          tags={tags}
          onCreateTag={handleCreateTag}
          onDeleteTag={handleDeleteTag}
          loading={tagsLoading}
        />

        {/* Filters */}
        <FilterBar
          filters={filters}
          tags={tags}
          onStatusChange={handleStatusChange}
          onPriorityChange={handlePriorityChange}
          onTagsChange={handleTagsChange}
          onSearchChange={handleSearchChange}
          onSortChange={handleSortChange}
          onClearAll={handleClearAll}
          loading={tasksLoading}
        />

        {/* Task List */}
        <TaskList
          tasks={filteredTasks}
          bulkMode={bulkMode}
          selectedIds={selectedTaskIds}
          onToggleSelect={(taskId: string) => {
            setSelectedTaskIds(prev =>
              prev.includes(taskId)
                ? prev.filter(id => id !== taskId)
                : [...prev, taskId]
            );
          }}
          onEdit={task => {
            setEditingTask(task);
            setShowTaskModal(true);
          }}
          onDelete={handleDeleteTask}
          onToggleComplete={handleToggleComplete}
          loading={tasksLoading}
        />

        {/* Bulk Actions */}
        {bulkMode && (
          <BulkActions
            selectedCount={selectedTaskIds.length}
            totalCount={filteredTasks.length}
            onSelectAll={handleSelectAll}
            onDeselectAll={handleDeselectAll}
            onBulkComplete={handleBulkComplete}
            onBulkDelete={handleBulkDelete}
            loading={tasksLoading}
          />
        )}

        {/* Edit Modal */}
        <Modal
          isOpen={showTaskModal}
          onClose={() => {
            setShowTaskModal(false);
            setEditingTask(null);
          }}
          title="Edit Task"
        >
          {editingTask && (
            <TaskForm
              task={editingTask}
              tags={tags}
              onSubmit={handleUpdateTask}
              onCancel={() => {
                setShowTaskModal(false);
                setEditingTask(null);
              }}
              loading={tasksLoading}
            />
          )}
        </Modal>
      </div>
    </Layout>
  );
}
```

---

## Component Props Reference

### TagManager
```tsx
<TagManager
  tags={Tag[]}                      // Current tags
  onCreateTag={(name, color) => Promise<void>>
  onDeleteTag={(tagId) => Promise<void>>
  loading?: boolean
/>
```

### SearchBox
```tsx
<SearchBox
  value={string}                    // Current search query
  onChange={(query) => void}        // Called after 300ms debounce
  placeholder?: string              // "Search tasks..."
  disabled?: boolean
/>
```

### FilterBar
```tsx
<FilterBar
  filters={FilterState}             // Current filter state
  tags={Tag[]}                      // Available tags
  onStatusChange={(status) => void}
  onPriorityChange={(priority) => void}
  onTagsChange={(tagIds) => void}
  onSearchChange={(query) => void}  // Called after debounce
  onSortChange={(sortBy, order) => void>
  onClearAll={() => void}
  loading?: boolean
/>
```

### StatsWidget
```tsx
<StatsWidget
  stats={TaskStats}                 // Computed stats object
  loading?: boolean
/>
```

### DatePickerComponent
```tsx
<DatePickerComponent
  value?: string                    // ISO date string
  onChange={(date: string) => void}
  label?: string                    // "Due Date (optional)"
  minDate?: Date                    // Defaults to today
  disabled?: boolean
  error?: string
/>
```

### UpcomingTasks
```tsx
<UpcomingTasks
  tasks={Task[]}
  onEdit={(task: Task) => void}
  onDelete={(taskId: string) => void}
  onToggleComplete={(taskId: string, completed: boolean) => void}
  loading?: boolean
/>
```

### OverdueTasks
```tsx
<OverdueTasks
  tasks={Task[]}
  onEdit={(task: Task) => void}
  onDelete={(taskId: string) => void}
  onToggleComplete={(taskId: string, completed: boolean) => void}
  loading?: boolean
/>
```

### BulkActions
```tsx
<BulkActions
  selectedCount={number}            // Number of selected items
  totalCount={number}               // Total items in list
  onSelectAll={() => void}
  onDeselectAll={() => void}
  onBulkComplete={() => Promise<void>>
  onBulkDelete={() => Promise<void>>
  loading?: boolean
/>
```

### TaskForm (Extended)
```tsx
<TaskForm
  task?: Task                       // For editing
  tags={Tag[]}
  onSubmit={(data: Partial<Task>) => Promise<void>>
  onCancel={() => void}
  loading?: boolean
/>
// Includes: title, description, priority, tags, dueDate, recurrence
```

---

## Key Features to Test

After integration, test these features:

### ✅ Search & Filter
- [ ] Search 300ms debounce works (no lag)
- [ ] Status filter: All, Pending, Completed
- [ ] Priority filter: All, High, Medium, Low
- [ ] Tag multi-select: Shows only tasks with selected tags
- [ ] Sort: created_date, title, priority (asc/desc)
- [ ] Clear All resets all filters

### ✅ Tags
- [ ] Create tag with 8-color picker
- [ ] Delete tag removes from all tasks
- [ ] Tags display on TaskItem with correct colors
- [ ] Editing task shows selected tags

### ✅ Due Dates & Recurring
- [ ] Date picker shows only future dates
- [ ] OverdueTasks displays at top with red alert
- [ ] UpcomingTasks shows 7-day window
- [ ] Recurrence selector: None, Daily, Weekly, Monthly, Custom
- [ ] Custom interval input shows only when needed

### ✅ Statistics
- [ ] StatsWidget shows correct Total, Completed, Pending
- [ ] Completion Rate percentage calculated correctly
- [ ] Progress bar color changes: red (<33%), yellow (33-66%), green (>66%)
- [ ] Stats update in real-time when task added/deleted/completed

### ✅ Bulk Operations
- [ ] Bulk mode toggle works
- [ ] Select All: selects all visible (filtered) tasks
- [ ] Deselect All: clears selection
- [ ] Bulk Complete: marks selected as done
- [ ] Bulk Delete: asks for confirmation
- [ ] Shows selected count

### ✅ Responsive
- [ ] 320px (mobile): single column, button wraps
- [ ] 768px (tablet): 2-3 columns where appropriate
- [ ] 1024px+ (desktop): full layout
- [ ] Touch targets 44px+
- [ ] No horizontal scroll at any viewport

---

## Common Integration Mistakes to Avoid

1. **Forgetting to import useFilters** - Required for filter state
2. **Not connecting onChanges** - Filters won't apply without handlers
3. **Forgetting TaskList updates** - Show/hide bulk checkboxes based on `bulkMode`
4. **Not handling empty states** - Show message when no tasks after filters
5. **Forgetting to pass `tags`** - Needed for FilterBar and TaskForm
6. **Not handling loading states** - Pass `loading` prop to disable inputs

---

## Estimated Integration Timeline

- **Setup & imports**: 15 minutes
- **Copy dashboard template**: 30 minutes
- **Wire handlers**: 45 minutes
- **Test all features**: 30 minutes
- **Fix responsive issues**: 15 minutes
- **Total**: ~2.5 hours

---

## Next Steps

1. Copy the dashboard template above
2. Import all 9 components
3. Wire up the handlers
4. Test each feature
5. Run Lighthouse (target >= 80)
6. Commit and deploy!

---

## Support Resources

- **Component Details**: `/PHASES_5_14_IMPLEMENTATION.md`
- **A11y Checklist**: `/frontend/ACCESSIBILITY_CHECKLIST.md`
- **Performance Guide**: `/frontend/PERFORMANCE_GUIDE.md`
- **Task Progress**: `/specs/2-frontend-dev/tasks.md`

All components are production-ready. Happy integrating! 🚀
