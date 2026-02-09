import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import AddTaskForm from '@/components/tasks/AddTaskForm'

describe('AddTaskForm Component', () => {
  const mockOnAdd = jest.fn()

  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders with default placeholder', () => {
    render(<AddTaskForm onAdd={mockOnAdd} />)
    expect(screen.getByPlaceholderText('Add a new task...')).toBeInTheDocument()
  })

  it('renders with custom placeholder', () => {
    render(<AddTaskForm onAdd={mockOnAdd} placeholder="Custom placeholder" />)
    expect(screen.getByPlaceholderText('Custom placeholder')).toBeInTheDocument()
  })

  it('submits task when form is submitted', async () => {
    const user = userEvent.setup()
    mockOnAdd.mockResolvedValue(undefined)

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    await user.type(input, 'New Task')

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    await waitFor(() => {
      expect(mockOnAdd).toHaveBeenCalledWith('New Task', null)
    })
  })

  it('clears input after successful submission', async () => {
    const user = userEvent.setup()
    mockOnAdd.mockResolvedValue(undefined)

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...') as HTMLInputElement
    await user.type(input, 'New Task')

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    await waitFor(() => {
      expect(input.value).toBe('')
    })
  })

  it('submits task when Enter key is pressed', async () => {
    const user = userEvent.setup()
    mockOnAdd.mockResolvedValue(undefined)

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    await user.type(input, 'New Task{Enter}')

    await waitFor(() => {
      expect(mockOnAdd).toHaveBeenCalledWith('New Task', null)
    })
  })

  it('does not submit empty task', async () => {
    const user = userEvent.setup()

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    expect(mockOnAdd).not.toHaveBeenCalled()
  })

  it('does not submit whitespace-only task', async () => {
    const user = userEvent.setup()

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    await user.type(input, '   ')

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    expect(mockOnAdd).not.toHaveBeenCalled()
  })

  it('trims whitespace from task title', async () => {
    const user = userEvent.setup()
    mockOnAdd.mockResolvedValue(undefined)

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    await user.type(input, '  New Task  ')

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    await waitFor(() => {
      expect(mockOnAdd).toHaveBeenCalledWith('New Task', null)
    })
  })

  it('disables submit button when input is empty', () => {
    render(<AddTaskForm onAdd={mockOnAdd} />)
    const submitButton = screen.getByRole('button', { name: /add task/i })
    expect(submitButton).toBeDisabled()
  })

  it('enables submit button when input has text', async () => {
    const user = userEvent.setup()

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    const submitButton = screen.getByRole('button', { name: /add task/i })

    expect(submitButton).toBeDisabled()

    await user.type(input, 'New Task')
    expect(submitButton).not.toBeDisabled()
  })

  it('shows date picker when showDatePicker is true', () => {
    render(<AddTaskForm onAdd={mockOnAdd} showDatePicker={true} />)
    const dateInput = screen.getAllByDisplayValue('').find(el => el.getAttribute('type') === 'date')
    expect(dateInput).toHaveAttribute('type', 'date')
  })

  it('does not show date picker by default', () => {
    render(<AddTaskForm onAdd={mockOnAdd} />)
    const dateInputs = screen.queryAllByDisplayValue('')
    const dateInput = dateInputs.find(input => input.getAttribute('type') === 'date')
    expect(dateInput).toBeUndefined()
  })

  it('submits task with scheduled date when date picker is shown', async () => {
    const user = userEvent.setup()
    mockOnAdd.mockResolvedValue(undefined)

    render(<AddTaskForm onAdd={mockOnAdd} showDatePicker={true} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    await user.type(input, 'New Task')

    const dateInput = screen.getAllByDisplayValue('').find(el => el.getAttribute('type') === 'date') as HTMLInputElement
    await user.type(dateInput, '2024-12-31')

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    await waitFor(() => {
      expect(mockOnAdd).toHaveBeenCalledWith('New Task', '2024-12-31')
    })
  })

  it('handles submission errors gracefully', async () => {
    const user = userEvent.setup()
    mockOnAdd.mockRejectedValue(new Error('Failed to add task'))

    render(<AddTaskForm onAdd={mockOnAdd} />)

    const input = screen.getByPlaceholderText('Add a new task...')
    await user.type(input, 'New Task')

    const submitButton = screen.getByRole('button', { name: /add task/i })
    await user.click(submitButton)

    // Should not clear input on error
    await waitFor(() => {
      expect(input).toHaveValue('New Task')
    })
  })
})
