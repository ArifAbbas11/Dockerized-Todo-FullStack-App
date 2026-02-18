'use client';

/**
 * Enhanced TaskForm component with advanced features.
 * Supports due dates, priorities, categories, tags, and subtasks.
 */

import { useState, FormEvent } from 'react';
import { tasksApi, ApiError } from '@/lib/api';
import type { Task } from '@/lib/types';
import { useToast } from '@/lib/toast';

interface TaskFormProps {
  onTaskCreated?: (task: Task) => void;
  parentTask?: Task;
}

const PRIORITY_OPTIONS = [
  { value: '', label: 'No priority' },
  { value: 'low', label: 'Low', color: 'text-gray-600' },
  { value: 'medium', label: 'Medium', color: 'text-blue-600' },
  { value: 'high', label: 'High', color: 'text-orange-600' },
  { value: 'urgent', label: 'Urgent', color: 'text-red-600' }
];

export default function TaskForm({ onTaskCreated, parentTask }: TaskFormProps) {
  const { success, error: showErrorToast } = useToast();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    due_date: '',
    priority: '',
    category: '',
    tags: '',
    parent_task_id: parentTask?.id || ''
  });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isLoading, setIsLoading] = useState(false);

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.title || formData.title.trim() === '') {
      newErrors.title = 'Title is required';
    } else if (formData.title.trim().length < 3) {
      newErrors.title = 'Title must be at least 3 characters';
    } else if (formData.title.trim().length > 500) {
      newErrors.title = 'Title must not exceed 500 characters';
    }

    if (formData.description && formData.description.trim().length > 5000) {
      newErrors.description = 'Description must not exceed 5000 characters';
    }

    if (formData.category && formData.category.trim().length > 100) {
      newErrors.category = 'Category must not exceed 100 characters';
    }

    // Validate tags (max 10)
    if (formData.tags) {
      const tagArray = formData.tags.split(',').map(t => t.trim()).filter(t => t);
      if (tagArray.length > 10) {
        newErrors.tags = 'Maximum 10 tags allowed';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setIsLoading(true);

    try {
      // Prepare task data
      const taskData: any = {
        title: formData.title.trim(),
      };

      if (formData.description && formData.description.trim()) {
        taskData.description = formData.description.trim();
      }

      if (formData.due_date) {
        taskData.due_date = new Date(formData.due_date).toISOString();
      }

      if (formData.priority) {
        taskData.priority = formData.priority;
      }

      if (formData.category && formData.category.trim()) {
        taskData.category = formData.category.trim();
      }

      if (formData.tags) {
        taskData.tags = formData.tags.split(',').map(t => t.trim()).filter(t => t);
      }

      if (formData.parent_task_id) {
        taskData.parent_task_id = formData.parent_task_id;
      }

      await tasksApi.createTask(taskData);

      success('Task created successfully!');

      // Reset form
      setFormData({
        title: '',
        description: '',
        due_date: '',
        priority: '',
        category: '',
        tags: '',
        parent_task_id: parentTask?.id || ''
      });
      setErrors({});

      // Don't call onTaskCreated - task will be added via WebSocket event
      // This prevents duplicate tasks in the UI
    } catch (error) {
      if (error instanceof ApiError) {
        showErrorToast(error.message);
      } else {
        showErrorToast('An unexpected error occurred. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="w-full bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">
        {parentTask ? `Create Subtask for "${parentTask.title}"` : 'Create New Task'}
      </h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Title Field */}
        <div>
          <label htmlFor="title" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Title <span className="text-red-500">*</span>
          </label>
          <input
            id="title"
            type="text"
            required
            value={formData.title}
            onChange={(e) => {
              setFormData({ ...formData, title: e.target.value });
              setErrors({ ...errors, title: '' });
            }}
            className={`w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white ${
              errors.title ? 'border-red-500' : 'border-gray-300'
            }`}
            placeholder="Enter task title"
            disabled={isLoading}
            maxLength={500}
          />
          {errors.title && <p className="mt-1 text-sm text-red-600">{errors.title}</p>}
        </div>

        {/* Description Field */}
        <div>
          <label htmlFor="description" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Description
          </label>
          <textarea
            id="description"
            rows={3}
            value={formData.description}
            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            placeholder="Enter task description (optional)"
            disabled={isLoading}
            maxLength={5000}
          />
        </div>

        {/* Due Date and Priority Row */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Due Date */}
          <div>
            <label htmlFor="due_date" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Due Date
            </label>
            <input
              id="due_date"
              type="datetime-local"
              value={formData.due_date}
              onChange={(e) => setFormData({ ...formData, due_date: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
              disabled={isLoading}
            />
          </div>

          {/* Priority */}
          <div>
            <label htmlFor="priority" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Priority
            </label>
            <select
              id="priority"
              value={formData.priority}
              onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
              disabled={isLoading}
            >
              {PRIORITY_OPTIONS.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Category Field */}
        <div>
          <label htmlFor="category" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Category
          </label>
          <input
            id="category"
            type="text"
            value={formData.category}
            onChange={(e) => setFormData({ ...formData, category: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            placeholder="e.g., Work, Personal, Shopping"
            disabled={isLoading}
            maxLength={100}
          />
        </div>

        {/* Tags Field */}
        <div>
          <label htmlFor="tags" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Tags
          </label>
          <input
            id="tags"
            type="text"
            value={formData.tags}
            onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
            className={`w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white ${
              errors.tags ? 'border-red-500' : 'border-gray-300'
            }`}
            placeholder="Enter tags separated by commas (max 10)"
            disabled={isLoading}
          />
          {errors.tags && <p className="mt-1 text-sm text-red-600">{errors.tags}</p>}
          <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">
            Separate tags with commas (e.g., urgent, important, work)
          </p>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isLoading}
          className="w-full py-3 px-4 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? 'Creating...' : 'Create Task'}
        </button>
      </form>
    </div>
  );
}
