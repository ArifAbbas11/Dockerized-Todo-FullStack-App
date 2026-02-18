-- Migration: Add advanced task management columns
-- Date: 2026-02-13
-- Description: Add priority, category, tags, parent_task_id, recurrence_rule_id, due_date columns to tasks table

-- Add new columns to tasks table
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS due_date TIMESTAMP WITH TIME ZONE;
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS priority VARCHAR(20);
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS category VARCHAR(100);
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS tags JSONB DEFAULT '[]'::jsonb;
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS parent_task_id UUID;
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS recurrence_rule_id UUID;

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);
CREATE INDEX IF NOT EXISTS idx_tasks_category ON tasks(category);
CREATE INDEX IF NOT EXISTS idx_tasks_parent_task_id ON tasks(parent_task_id);
CREATE INDEX IF NOT EXISTS idx_tasks_recurrence_rule_id ON tasks(recurrence_rule_id);

-- Add check constraint for priority values
ALTER TABLE tasks ADD CONSTRAINT IF NOT EXISTS chk_tasks_priority
    CHECK (priority IS NULL OR priority IN ('low', 'medium', 'high', 'urgent'));

-- Add foreign key for parent_task_id (self-referential)
ALTER TABLE tasks ADD CONSTRAINT IF NOT EXISTS fk_tasks_parent_task_id
    FOREIGN KEY (parent_task_id) REFERENCES tasks(id) ON DELETE CASCADE;

-- Comments for documentation
COMMENT ON COLUMN tasks.due_date IS 'UTC timestamp when task is due';
COMMENT ON COLUMN tasks.priority IS 'Task priority: low, medium, high, urgent';
COMMENT ON COLUMN tasks.category IS 'User-defined category for task organization';
COMMENT ON COLUMN tasks.tags IS 'JSON array of tags (max 10)';
COMMENT ON COLUMN tasks.parent_task_id IS 'Parent task ID for subtasks';
COMMENT ON COLUMN tasks.recurrence_rule_id IS 'Foreign key to recurrence_rules table';
