'use client';

/**
 * Tasks page - displays user's task list (protected route).
 * Integrates CreateTaskForm and TaskList components for full task management.
 */

import { useEffect, useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { isAuthenticated } from '@/lib/auth';
import TaskForm from '@/components/tasks/TaskForm';
import TaskList from '@/components/tasks/TaskList';
import type { Task } from '@/lib/types';
import { useWebSocket } from '@/lib/websocket';
import { requestNotificationPermission, showNotification, areNotificationsEnabled } from '@/lib/notifications';

export default function TasksPage() {
  const router = useRouter();
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [isMounted, setIsMounted] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const taskListRef = useRef<HTMLDivElement>(null);

  // Track when component has mounted (client-side only)
  useEffect(() => {
    setIsMounted(true);
  }, []);

  // Request notification permission on mount
  useEffect(() => {
    if (isMounted) {
      requestNotificationPermission().then((permission) => {
        if (permission === 'granted') {
          console.log('Browser notifications enabled');
        } else {
          console.warn('Browser notifications denied');
        }
      });
    }
  }, [isMounted]);

  // WebSocket connection for real-time updates and notifications
  useWebSocket({
    enabled: isMounted && isAuthenticated(),
    onMessage: (message) => {
      console.log('WebSocket message received:', message);

      // Handle notification messages
      if (message.type === 'notification' && message.data) {
        const { title, message: body, data } = message.data;

        // Show browser notification
        if (areNotificationsEnabled()) {
          showNotification({
            title: title || 'Task Reminder',
            body: body || 'You have a task reminder',
            data: data,
          });
        }

        // Also refresh task list
        setRefreshTrigger((prev) => prev + 1);
      }

      // Handle task events
      if (message.type === 'task_event') {
        setRefreshTrigger((prev) => prev + 1);
      }
    },
    onConnect: () => {
      console.log('WebSocket connected - notifications enabled');
    },
    onDisconnect: () => {
      console.log('WebSocket disconnected');
    },
  });

  // Client-side route protection
  useEffect(() => {
    if (isMounted && !isAuthenticated()) {
      router.push('/signin');
    }
  }, [isMounted, router]);

  /**
   * Handle task creation - refresh the task list
   */
  const handleTaskCreated = (task: Task) => {
    // Trigger task list refresh
    setRefreshTrigger((prev) => prev + 1);

    // Scroll to task list to show the new task
    if (taskListRef.current) {
      taskListRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  /**
   * Handle manual refresh with rotation animation
   */
  const handleRefresh = () => {
    setIsRefreshing(true);
    setRefreshTrigger((prev) => prev + 1);

    // Reset animation after 600ms (rotation duration)
    setTimeout(() => {
      setIsRefreshing(false);
    }, 600);
  };

  // Show loading state until component is mounted and we can check auth
  if (!isMounted || !isAuthenticated()) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <p className="mt-4 text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                Your Tasks
              </h1>
              <p className="mt-2 text-gray-600 dark:text-gray-400">
                Manage your tasks with AI-powered features
              </p>
            </div>
            {/* Refresh Button */}
            <button
              onClick={handleRefresh}
              className="flex items-center gap-2 px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors shadow-sm"
              title="Refresh tasks"
              disabled={isRefreshing}
            >
              <svg
                className={`w-5 h-5 text-gray-600 dark:text-gray-400 transition-transform duration-600 ${
                  isRefreshing ? 'animate-spin' : ''
                }`}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                />
              </svg>
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                Refresh
              </span>
            </button>
          </div>
        </div>

        {/* Main Content - Responsive Layout */}
        <div className="space-y-8">
          {/* Create Task Form */}
          <div className="w-full">
            <TaskForm onTaskCreated={handleTaskCreated} />
          </div>

          {/* Task List */}
          <div ref={taskListRef} className="w-full">
            <TaskList refreshTrigger={refreshTrigger} />
          </div>
        </div>
      </div>
    </div>
  );
}
