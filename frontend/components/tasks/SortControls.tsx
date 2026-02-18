'use client';

/**
 * SortControls component for sorting tasks.
 * Supports sorting by due_date, priority, created_at, updated_at, and title.
 */

import { useState } from 'react';

export interface SortOptions {
  sort_by: 'due_date' | 'priority' | 'created_at' | 'updated_at' | 'title' | 'importance';
  ascending: boolean;
}

interface SortControlsProps {
  onSortChange: (sort: SortOptions) => void;
  className?: string;
}

const SORT_OPTIONS = [
  { value: 'importance', label: 'Importance', icon: '⭐' },
  { value: 'due_date', label: 'Due Date', icon: '📅' },
  { value: 'priority', label: 'Priority', icon: '🔥' },
  { value: 'created_at', label: 'Created Date', icon: '🆕' },
  { value: 'updated_at', label: 'Updated Date', icon: '🔄' },
  { value: 'title', label: 'Title', icon: '🔤' }
];

export default function SortControls({ onSortChange, className = "" }: SortControlsProps) {
  const [sortBy, setSortBy] = useState<SortOptions['sort_by']>('created_at');
  const [ascending, setAscending] = useState(false);

  const handleSortChange = (newSortBy: SortOptions['sort_by']) => {
    setSortBy(newSortBy);
    onSortChange({ sort_by: newSortBy, ascending });
  };

  const handleOrderChange = () => {
    const newAscending = !ascending;
    setAscending(newAscending);
    onSortChange({ sort_by: sortBy, ascending: newAscending });
  };

  return (
    <div className={`bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 ${className}`}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <svg className="w-5 h-5 text-gray-600 dark:text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4h13M3 8h9m-9 4h6m4 0l4-4m0 0l4 4m-4-4v12" />
          </svg>
          <span className="font-medium text-gray-900 dark:text-white">Sort By</span>
        </div>

        {/* Sort Order Toggle */}
        <button
          onClick={handleOrderChange}
          className="flex items-center gap-1 px-3 py-1.5 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 rounded-lg transition-colors"
          title={ascending ? 'Ascending' : 'Descending'}
        >
          <svg
            className={`w-4 h-4 text-gray-700 dark:text-gray-300 transition-transform ${ascending ? 'rotate-180' : ''}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
          <span className="text-xs font-medium text-gray-700 dark:text-gray-300">
            {ascending ? 'Asc' : 'Desc'}
          </span>
        </button>
      </div>

      {/* Sort Options Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
        {SORT_OPTIONS.map(option => (
          <button
            key={option.value}
            onClick={() => handleSortChange(option.value as SortOptions['sort_by'])}
            className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
              sortBy === option.value
                ? 'bg-blue-100 dark:bg-blue-900/50 text-blue-700 dark:text-blue-300 border-2 border-blue-500 dark:border-blue-400'
                : 'bg-gray-50 dark:bg-gray-700/50 text-gray-700 dark:text-gray-300 border-2 border-transparent hover:bg-gray-100 dark:hover:bg-gray-700'
            }`}
          >
            <span className="text-base">{option.icon}</span>
            <span className="truncate">{option.label}</span>
          </button>
        ))}
      </div>

      {/* Active Sort Info */}
      <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
        <p className="text-xs text-gray-600 dark:text-gray-400">
          Sorting by <span className="font-semibold text-gray-900 dark:text-white">{SORT_OPTIONS.find(o => o.value === sortBy)?.label}</span>
          {' '}in <span className="font-semibold text-gray-900 dark:text-white">{ascending ? 'ascending' : 'descending'}</span> order
        </p>
      </div>
    </div>
  );
}
