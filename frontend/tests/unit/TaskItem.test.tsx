import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import TaskItem from '@/components/tasks/TaskItem'
import { Task } from '@/types/task'

const mockTask: Task = {
  id: '1',
  user_id: 'user-1',
  title: 'Test Task',
  description: null,
  completed: false,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
}

describe('TaskItem Component', () => {
  const mockOnToggleComplete = jest.fn()
  const mockOnDelete = jest.fn()
  const mockOnUpdate = jest.fn()

  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders task title', () => {
    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )
    expect(screen.getByText('Test Task')).toBeInTheDocument()
  })

  it('shows completed styling when task is completed', () => {
    const completedTask = { ...mockTask, completed: true }
    render(
      <TaskItem
        task={completedTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )
    const title = screen.getByText('Test Task')
    expect(title).toHaveClass('line-through')
  })

  it('toggles completion when checkbox is clicked', async () => {
    const user = userEvent.setup()
    mockOnToggleComplete.mockResolvedValue(undefined)

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    const checkbox = screen.getByRole('button', { name: /mark as complete/i })
    await user.click(checkbox)

    expect(mockOnToggleComplete).toHaveBeenCalledWith('1')
  })

  it('enters edit mode when edit button is clicked', async () => {
    const user = userEvent.setup()

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    const editButton = screen.getByRole('button', { name: /edit task/i })
    await user.click(editButton)

    expect(screen.getByDisplayValue('Test Task')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /save changes/i })).toBeInTheDocument()
  })

  it('saves edited task when save button is clicked', async () => {
    const user = userEvent.setup()
    mockOnUpdate.mockResolvedValue(undefined)

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    // Enter edit mode
    const editButton = screen.getByRole('button', { name: /edit task/i })
    await user.click(editButton)

    // Edit the title
    const input = screen.getByDisplayValue('Test Task')
    await user.clear(input)
    await user.type(input, 'Updated Task')

    // Save
    const saveButton = screen.getByRole('button', { name: /save changes/i })
    await user.click(saveButton)

    await waitFor(() => {
      expect(mockOnUpdate).toHaveBeenCalledWith('1', 'Updated Task')
    })
  })

  it('cancels edit when cancel button is clicked', async () => {
    const user = userEvent.setup()

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    // Enter edit mode
    const editButton = screen.getByRole('button', { name: /edit task/i })
    await user.click(editButton)

    // Edit the title
    const input = screen.getByDisplayValue('Test Task')
    await user.clear(input)
    await user.type(input, 'Updated Task')

    // Cancel
    const cancelButton = screen.getByRole('button', { name: /cancel edit/i })
    await user.click(cancelButton)

    // Should show original title
    expect(screen.getByText('Test Task')).toBeInTheDocument()
    expect(mockOnUpdate).not.toHaveBeenCalled()
  })

  it('saves edit when Enter key is pressed', async () => {
    const user = userEvent.setup()
    mockOnUpdate.mockResolvedValue(undefined)

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    // Enter edit mode
    const editButton = screen.getByRole('button', { name: /edit task/i })
    await user.click(editButton)

    // Edit and press Enter
    const input = screen.getByDisplayValue('Test Task')
    await user.clear(input)
    await user.type(input, 'Updated Task{Enter}')

    await waitFor(() => {
      expect(mockOnUpdate).toHaveBeenCalledWith('1', 'Updated Task')
    })
  })

  it('cancels edit when Escape key is pressed', async () => {
    const user = userEvent.setup()

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    // Enter edit mode
    const editButton = screen.getByRole('button', { name: /edit task/i })
    await user.click(editButton)

    // Edit and press Escape
    const input = screen.getByDisplayValue('Test Task')
    await user.clear(input)
    await user.type(input, 'Updated Task{Escape}')

    // Should show original title
    expect(screen.getByText('Test Task')).toBeInTheDocument()
    expect(mockOnUpdate).not.toHaveBeenCalled()
  })

  it('deletes task when delete button is clicked', async () => {
    const user = userEvent.setup()
    mockOnDelete.mockResolvedValue(undefined)

    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    const deleteButton = screen.getByRole('button', { name: /delete task/i })
    await user.click(deleteButton)

    expect(mockOnDelete).toHaveBeenCalledWith('1')
  })

  it('has proper accessibility labels', () => {
    render(
      <TaskItem
        task={mockTask}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    )

    expect(screen.getByRole('button', { name: /mark as complete/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /edit task/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /delete task/i })).toBeInTheDocument()
  })
})
