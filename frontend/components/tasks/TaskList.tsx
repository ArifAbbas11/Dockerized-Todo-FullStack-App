'use client';

/**
 * TaskList component with real-time WebSocket updates.
 * Displays all user tasks with search, filter, and real-time synchronization.
 */

import { useState, useEffect } from 'react';
import { useTaskStore, fetchTasks } from '@/lib/taskStore';
import { useWebSocket } from '@/lib/websocket';
import type { Task } from '@/lib/taskStore';
import TaskItem from './TaskItem';
import SearchBar from './SearchBar';
import FilterControls, { type FilterOptions } from './FilterControls';
import SortControls, { type SortOptions } from './SortControls';

interface TaskListProps {
  refreshTrigger?: number;
}

export default function TaskList({ refreshTrigger }: TaskListProps) {
  const { tasks, isLoading, error, handleTaskEvent } = useTaskStore();
  const [searchQuery, setSearchQuery] = useState('');
  const [filterStatus, setFilterStatus] = useState<'all' | 'active' | 'completed' | 'today' | 'week' | 'overdue' | 'no-due-date' | 'high-priority'>('all');
  const [filters, setFilters] = useState<FilterOptions>({});
  const [sortOptions, setSortOptions] = useState<SortOptions>({ sort_by: 'created_at', ascending: false });
  const [wsConnected, setWsConnected] = useState(false);

  /**
   * Setup WebSocket connection for real-time updates
   */
  const { isConnected } = useWebSocket({
    enabled: true,
    onConnect: () => {
      console.log('WebSocket connected - real-time updates enabled');
      setWsConnected(true);
    },
    onDisconnect: () => {
      console.log('WebSocket disconnected');
      setWsConnected(false);
    },
    onTaskEvent: (event) => {
      console.log('Received task event:', event.event_type, event.data);
      handleTaskEvent(event);
    },
    onError: (error) => {
      console.error('WebSocket error:', error);
    },
  });

  /**
   * Fetch tasks on mount and when refreshTrigger changes
   */
  useEffect(() => {
    fetchTasks();
  }, [refreshTrigger]);

  /**
   * Filter and sort tasks based on all criteria
   */
  const filteredAndSortedTasks = (() => {
    let result = [...tasks];
    const now = new Date();
    const todayStart = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const todayEnd = new Date(todayStart.getTime() + 24 * 60 * 60 * 1000);
    const weekEnd = new Date(todayStart.getTime() + 7 * 24 * 60 * 60 * 1000);

    // Filter by status
    if (filterStatus === 'active') {
      result = result.filter(task => !task.is_completed);
    } else if (filterStatus === 'completed') {
      result = result.filter(task => task.is_completed);
    } else if (filterStatus === 'today') {
      result = result.filter(task =>
        !task.is_completed && task.due_date &&
        new Date(task.due_date) >= todayStart &&
        new Date(task.due_date) < todayEnd
      );
    } else if (filterStatus === 'week') {
      result = result.filter(task =>
        !task.is_completed && task.due_date &&
        new Date(task.due_date) >= todayStart &&
        new Date(task.due_date) < weekEnd
      );
    } else if (filterStatus === 'overdue') {
      result = result.filter(task =>
        !task.is_completed && task.due_date &&
        new Date(task.due_date) < now
      );
    } else if (filterStatus === 'no-due-date') {
      result = result.filter(task => !task.is_completed && !task.due_date);
    } else if (filterStatus === 'high-priority') {
      result = result.filter(task =>
        !task.is_completed && (task.priority === 'high' || task.priority === 'urgent')
      );
    }

    // Filter by search query
    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      result = result.filter(task =>
        task.title.toLowerCase().includes(query) ||
        task.description?.toLowerCase().includes(query) ||
        (task.tags && task.tags.some((tag) => tag.toLowerCase().includes(query)))
      );
    }

    // Apply advanced filters
    if (filters.priority) {
      result = result.filter(task => task.priority === filters.priority);
    }
    if (filters.category) {
      result = result.filter(task => task.category === filters.category);
    }
    if (filters.has_due_date) {
      result = result.filter(task => task.due_date != null);
    }
    if (filters.overdue) {
      const now = new Date();
      result = result.filter(task =>
        task.due_date && new Date(task.due_date) < now && !task.is_completed
      );
    }
    if (filters.upcoming_days) {
      const now = new Date();
      const futureDate = new Date(now.getTime() + filters.upcoming_days * 24 * 60 * 60 * 1000);
      result = result.filter(task =>
        task.due_date && new Date(task.due_date) >= now && new Date(task.due_date) <= futureDate
      );
    }

    // Sort tasks
    result.sort((a, b) => {
      let comparison = 0;

      switch (sortOptions.sort_by) {
        case 'title':
          comparison = a.title.localeCompare(b.title);
          break;
        case 'priority':
          const priorityOrder = { urgent: 4, high: 3, medium: 2, low: 1 };
          comparison = (priorityOrder[a.priority as keyof typeof priorityOrder] || 0) -
                      (priorityOrder[b.priority as keyof typeof priorityOrder] || 0);
          break;
        case 'due_date':
          if (!a.due_date && !b.due_date) comparison = 0;
          else if (!a.due_date) comparison = 1;
          else if (!b.due_date) comparison = -1;
          else comparison = new Date(a.due_date).getTime() - new Date(b.due_date).getTime();
          break;
        case 'importance':
          // Importance = priority + (has due date) + (overdue)
          const getImportance = (task: Task) => {
            const priorityOrder = { urgent: 4, high: 3, medium: 2, low: 1 };
            let score = priorityOrder[task.priority as keyof typeof priorityOrder] || 0;
            if (task.due_date) score += 1;
            if (task.due_date && new Date(task.due_date) < new Date() && !task.is_completed) score += 2;
            return score;
          };
          comparison = getImportance(b) - getImportance(a);
          break;
        case 'created_at':
          comparison = new Date(a.created_at).getTime() - new Date(b.created_at).getTime();
          break;
        case 'updated_at':
          comparison = new Date(a.updated_at).getTime() - new Date(b.updated_at).getTime();
          break;
      }

      return sortOptions.ascending ? comparison : -comparison;
    });

    return result;
  })();

  /**
   * Handle task update
   */
  const handleTaskUpdated = (updatedTask: Task) => {
    // Updates will come via WebSocket, but we can also update locally for immediate feedback
    useTaskStore.getState().updateTask(updatedTask.id, updatedTask);
  };

  /**
   * Handle task deletion
   */
  const handleTaskDeleted = (taskId: string) => {
    // Optimistic update: remove immediately for instant feedback
    useTaskStore.getState().removeTask(taskId);
    console.log('Task deleted:', taskId);
  };

  if (isLoading && tasks.length === 0) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading tasks...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">{error}</p>
        <button
          onClick={() => fetchTasks()}
          className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
        >
          Try again
        </button>
      </div>
    );
  }

  // Calculate task counts for filter buttons
  const now = new Date();
  const todayStart = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const todayEnd = new Date(todayStart.getTime() + 24 * 60 * 60 * 1000);
  const weekEnd = new Date(todayStart.getTime() + 7 * 24 * 60 * 60 * 1000);

  const allCount = tasks.length;
  const activeCount = tasks.filter(task => !task.is_completed).length;
  const completedCount = tasks.filter(task => task.is_completed).length;
  const todayCount = tasks.filter(task =>
    !task.is_completed && task.due_date &&
    new Date(task.due_date) >= todayStart &&
    new Date(task.due_date) < todayEnd
  ).length;
  const weekCount = tasks.filter(task =>
    !task.is_completed && task.due_date &&
    new Date(task.due_date) >= todayStart &&
    new Date(task.due_date) < weekEnd
  ).length;
  const overdueCount = tasks.filter(task =>
    !task.is_completed && task.due_date &&
    new Date(task.due_date) < now
  ).length;
  const noDueDateCount = tasks.filter(task => !task.is_completed && !task.due_date).length;
  const highPriorityCount = tasks.filter(task =>
    !task.is_completed && (task.priority === 'high' || task.priority === 'urgent')
  ).length;

  return (
    <div className="space-y-6">
      {/* WebSocket connection indicator */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div
            className={`w-2 h-2 rounded-full ${
              wsConnected ? 'bg-green-500' : 'bg-gray-400'
            }`}
          />
          <span className="text-sm text-gray-600 dark:text-gray-400">
            {wsConnected ? 'Real-time updates active' : 'Connecting...'}
          </span>
        </div>
      </div>

      {/* Search Bar */}
      <SearchBar
        onSearch={setSearchQuery}
        placeholder="Search tasks by title, description, or tags..."
      />

      {/* Modern Filter Cards */}
      <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4">
        <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
          </svg>
          Quick Filters
        </h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2">
          {/* All Tasks */}
          <button
            onClick={() => setFilterStatus('all')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'all'
                ? 'bg-gradient-to-br from-blue-500 to-blue-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
              <span className="text-xs font-medium">All</span>
              <span className={`text-lg font-bold ${filterStatus === 'all' ? 'text-white' : 'text-blue-600 dark:text-blue-400'}`}>
                {allCount}
              </span>
            </div>
          </button>

          {/* Active Tasks */}
          <button
            onClick={() => setFilterStatus('active')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'active'
                ? 'bg-gradient-to-br from-green-500 to-green-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="text-xs font-medium">Active</span>
              <span className={`text-lg font-bold ${filterStatus === 'active' ? 'text-white' : 'text-green-600 dark:text-green-400'}`}>
                {activeCount}
              </span>
            </div>
          </button>

          {/* Completed Tasks */}
          <button
            onClick={() => setFilterStatus('completed')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'completed'
                ? 'bg-gradient-to-br from-purple-500 to-purple-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="text-xs font-medium">Done</span>
              <span className={`text-lg font-bold ${filterStatus === 'completed' ? 'text-white' : 'text-purple-600 dark:text-purple-400'}`}>
                {completedCount}
              </span>
            </div>
          </button>

          {/* Due Today */}
          <button
            onClick={() => setFilterStatus('today')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'today'
                ? 'bg-gradient-to-br from-orange-500 to-orange-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <span className="text-xs font-medium">Today</span>
              <span className={`text-lg font-bold ${filterStatus === 'today' ? 'text-white' : 'text-orange-600 dark:text-orange-400'}`}>
                {todayCount}
              </span>
            </div>
          </button>

          {/* Due This Week */}
          <button
            onClick={() => setFilterStatus('week')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'week'
                ? 'bg-gradient-to-br from-cyan-500 to-cyan-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <span className="text-xs font-medium">Week</span>
              <span className={`text-lg font-bold ${filterStatus === 'week' ? 'text-white' : 'text-cyan-600 dark:text-cyan-400'}`}>
                {weekCount}
              </span>
            </div>
          </button>

          {/* Overdue */}
          <button
            onClick={() => setFilterStatus('overdue')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'overdue'
                ? 'bg-gradient-to-br from-red-500 to-red-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="text-xs font-medium">Overdue</span>
              <span className={`text-lg font-bold ${filterStatus === 'overdue' ? 'text-white' : 'text-red-600 dark:text-red-400'}`}>
                {overdueCount}
              </span>
            </div>
          </button>

          {/* No Due Date */}
          <button
            onClick={() => setFilterStatus('no-due-date')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'no-due-date'
                ? 'bg-gradient-to-br from-gray-500 to-gray-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
              <span className="text-xs font-medium">No Date</span>
              <span className={`text-lg font-bold ${filterStatus === 'no-due-date' ? 'text-white' : 'text-gray-600 dark:text-gray-400'}`}>
                {noDueDateCount}
              </span>
            </div>
          </button>

          {/* High Priority */}
          <button
            onClick={() => setFilterStatus('high-priority')}
            className={`group relative overflow-hidden rounded-lg p-3 transition-all duration-200 ${
              filterStatus === 'high-priority'
                ? 'bg-gradient-to-br from-pink-500 to-pink-600 text-white shadow-lg scale-105'
                : 'bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            }`}
          >
            <div className="flex flex-col items-center gap-1">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
              <span className="text-xs font-medium">Priority</span>
              <span className={`text-lg font-bold ${filterStatus === 'high-priority' ? 'text-white' : 'text-pink-600 dark:text-pink-400'}`}>
                {highPriorityCount}
              </span>
            </div>
          </button>
        </div>
      </div>

      {/* Advanced Filters and Sort Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <FilterControls onFilterChange={setFilters} />
        <SortControls onSortChange={setSortOptions} />
      </div>

      {/* Task list - 2 columns grid */}
      {filteredAndSortedTasks.length === 0 ? (
        <div className="text-center py-12 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700">
          <svg
            className="w-16 h-16 mx-auto text-gray-400 dark:text-gray-600 mb-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
            />
          </svg>
          <p className="text-gray-500 dark:text-gray-400 text-lg">
            {searchQuery || filterStatus !== 'all' || Object.keys(filters).length > 0
              ? 'No tasks match your filters'
              : 'No tasks yet. Create your first task!'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredAndSortedTasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onTaskUpdated={handleTaskUpdated}
              onTaskDeleted={handleTaskDeleted}
            />
          ))}
        </div>
      )}

      {/* Task count */}
      <div className="text-sm text-gray-600 dark:text-gray-400 text-center py-2">
        Showing {filteredAndSortedTasks.length} of {tasks.length} {tasks.length === 1 ? 'task' : 'tasks'}
        {(searchQuery || filterStatus !== 'all' || Object.keys(filters).length > 0) && ' (filtered)'}
      </div>
    </div>
  );
}
