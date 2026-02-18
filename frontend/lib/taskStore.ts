/**
 * Task Store with Real-Time Updates
 *
 * Manages task state with support for real-time WebSocket updates.
 */

import { create } from 'zustand';
import { TaskEvent, TaskEventType } from './websocket';

export interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  is_completed: boolean;
  due_date: string | null;
  priority: 'low' | 'medium' | 'high' | 'urgent' | null;
  category: string | null;
  tags: string[] | null;
  parent_task_id: string | null;
  recurrence_rule_id?: string;
  created_at: string;
  updated_at: string;
}

interface TaskStore {
  tasks: Task[];
  isLoading: boolean;
  error: string | null;
  processedEventIds: Set<string>;

  // Actions
  setTasks: (tasks: Task[]) => void;
  addTask: (task: Task) => void;
  updateTask: (taskId: string, updates: Partial<Task>) => void;
  removeTask: (taskId: string) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;

  // Real-time event handlers
  handleTaskEvent: (event: TaskEvent) => void;
}

export const useTaskStore = create<TaskStore>((set, get) => ({
  tasks: [],
  isLoading: false,
  error: null,
  processedEventIds: new Set<string>(),

  setTasks: (tasks) => set({ tasks, error: null }),

  addTask: (task) => set((state) => ({
    tasks: [task, ...state.tasks],
  })),

  updateTask: (taskId, updates) => set((state) => ({
    tasks: state.tasks.map((task) =>
      task.id === taskId ? { ...task, ...updates } : task
    ),
  })),

  removeTask: (taskId) => set((state) => ({
    tasks: state.tasks.filter((task) => task.id !== taskId),
  })),

  setLoading: (loading) => set({ isLoading: loading }),

  setError: (error) => set({ error }),

  /**
   * Handle real-time task events from WebSocket
   */
  handleTaskEvent: (event: TaskEvent) => {
    const { event_type, data, event_id } = event;
    const state = get();

    // Deduplicate events by event_id
    if (state.processedEventIds.has(event_id)) {
      console.log('Skipping duplicate event:', event_id, event_type);
      return;
    }

    // Mark event as processed
    state.processedEventIds.add(event_id);

    // Clean up old event IDs (keep last 1000)
    if (state.processedEventIds.size > 1000) {
      const idsArray = Array.from(state.processedEventIds);
      state.processedEventIds = new Set(idsArray.slice(-1000));
      set({ processedEventIds: state.processedEventIds });
    }

    switch (event_type) {
      case 'task.created':
        // Add new task to the list
        get().addTask({
          id: data.task_id,
          user_id: data.user_id || '',
          title: data.title,
          description: data.description,
          is_completed: false,
          due_date: data.due_date,
          priority: data.priority,
          category: data.category,
          tags: data.tags || [],
          parent_task_id: data.parent_task_id,
          recurrence_rule_id: data.recurrence_rule_id,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        });
        console.log('Task created via WebSocket:', data.task_id, 'event_id:', event_id);
        break;

      case 'task.updated':
        // Update existing task
        const changes = data.changes || {};
        get().updateTask(data.task_id, {
          ...changes,
          updated_at: new Date().toISOString(),
        });
        console.log('Task updated via WebSocket:', data.task_id, 'event_id:', event_id);
        break;

      case 'task.completed':
        // Mark task as completed
        get().updateTask(data.task_id, {
          is_completed: true,
          updated_at: new Date().toISOString(),
        });
        console.log('Task completed via WebSocket:', data.task_id, 'event_id:', event_id);
        break;

      case 'task.deleted':
        // Remove task from list
        get().removeTask(data.task_id);
        console.log('Task deleted via WebSocket:', data.task_id, 'event_id:', event_id);
        break;

      default:
        console.warn('Unknown task event type:', event_type);
    }
  },
}));

/**
 * Fetch tasks from API
 */
export async function fetchTasks(filters?: {
  search?: string;
  priority?: string;
  category?: string;
  is_completed?: boolean;
  sort_by?: string;
  ascending?: boolean;
}): Promise<Task[]> {
  const { setTasks, setLoading, setError } = useTaskStore.getState();

  setLoading(true);
  setError(null);

  try {
    const token = localStorage.getItem('todo_auth_token');
    if (!token) {
      throw new Error('No authentication token found');
    }

    // Build query string
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, String(value));
        }
      });
    }

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
    const url = `${apiUrl}/tasks/${params.toString() ? `?${params.toString()}` : ''}`;

    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`Failed to fetch tasks: ${response.statusText}`);
    }

    const tasks = await response.json();
    setTasks(tasks);
    return tasks;
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to fetch tasks';
    setError(errorMessage);
    console.error('Error fetching tasks:', error);
    return [];
  } finally {
    setLoading(false);
  }
}

/**
 * Create a new task
 */
export async function createTask(taskData: Partial<Task>): Promise<Task | null> {
  const { setError } = useTaskStore.getState();

  try {
    const token = localStorage.getItem('todo_auth_token');
    if (!token) {
      throw new Error('No authentication token found');
    }

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
    const response = await fetch(`${apiUrl}/tasks/`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(taskData),
    });

    if (!response.ok) {
      throw new Error(`Failed to create task: ${response.statusText}`);
    }

    const task = await response.json();
    // Task will be added via WebSocket event
    return task;
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to create task';
    setError(errorMessage);
    console.error('Error creating task:', error);
    return null;
  }
}

/**
 * Update a task
 */
export async function updateTaskAPI(taskId: string, updates: Partial<Task>): Promise<Task | null> {
  const { setError } = useTaskStore.getState();

  try {
    const token = localStorage.getItem('todo_auth_token');
    if (!token) {
      throw new Error('No authentication token found');
    }

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
    const response = await fetch(`${apiUrl}/tasks/${taskId}/`, {
      method: 'PATCH',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(updates),
    });

    if (!response.ok) {
      throw new Error(`Failed to update task: ${response.statusText}`);
    }

    const task = await response.json();
    // Task will be updated via WebSocket event
    return task;
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to update task';
    setError(errorMessage);
    console.error('Error updating task:', error);
    return null;
  }
}

/**
 * Delete a task
 */
export async function deleteTask(taskId: string): Promise<boolean> {
  const { setError } = useTaskStore.getState();

  try {
    const token = localStorage.getItem('todo_auth_token');
    if (!token) {
      throw new Error('No authentication token found');
    }

    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
    const response = await fetch(`${apiUrl}/tasks/${taskId}/`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      throw new Error(`Failed to delete task: ${response.statusText}`);
    }

    // Task will be removed via WebSocket event
    return true;
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to delete task';
    setError(errorMessage);
    console.error('Error deleting task:', error);
    return false;
  }
}
