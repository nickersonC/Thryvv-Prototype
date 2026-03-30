# Frontend Unit Testing Guide

## Setup

```bash
cd frontend
npm install --save-dev vitest @testing-library/react @testing-library/jest-dom happy-dom
```

## Run Tests

```bash
npm run test              # watch mode
npm run test:run          # single run
npm run test -- --ui      # UI dashboard
```

## Test File Location

```
frontend/src/components/__tests__/ComponentName.test.tsx
frontend/src/services/__tests__/service.test.ts
```

## Basic Pattern

```typescript
import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import MyComponent from '../MyComponent';

describe('MyComponent', () => {
  it('renders text', () => {
    render(<MyComponent title="Hello" />);
    expect(screen.getByText('Hello')).toBeInTheDocument();
  });

  it('handles click', async () => {
    const { user } = render(<MyComponent />);
    await user.click(screen.getByRole('button'));
    // assert something changed
  });
});
```

## Common Testing Patterns

### Query Elements

```typescript
screen.getByText("text"); // exact match
screen.getByRole("button"); // find by role
screen.getByTestId("my-element"); // data-testid attr
screen.queryByText("text"); // returns null if not found
screen.findByText("text"); // async, for lazy results
```

### User Interactions

```typescript
import userEvent from "@testing-library/user-event";

const user = userEvent.setup();
await user.click(button);
await user.type(input, "text");
await user.keyboard("{Enter}");
```

### Assertions

```typescript
expect(element).toBeInTheDocument();
expect(element).toHaveClass("active");
expect(element).toHaveStyle({ color: "#22c55e" });
expect(element).toBeVisible();
expect(element).toBeDisabled();
expect(fn).toHaveBeenCalled();
expect(fn).toHaveBeenCalledWith("arg");
```

### Mocking

```typescript
import { vi } from 'vitest';

const mockFn = vi.fn();
const { rerender } = render(<Component />);

vi.spyOn(module, 'function').mockReturnValue('value');
vi.mocked(apiClient.requestJson).mockResolvedValue(data);
```

## Example: Component with Loading & Error

```typescript
describe('Dashboard', () => {
  it('shows spinner while loading', () => {
    render(<Dashboard loading={true} />);
    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });

  it('shows data when loaded', () => {
    render(<Dashboard data={{ value: 75 }} />);
    expect(screen.getByText('75')).toBeInTheDocument();
  });

  it('shows error message on failure', () => {
    render(<Dashboard error="Network error" />);
    expect(screen.getByText('Network error')).toBeInTheDocument();
  });
});
```

## Example: Component with User Input

```typescript
import userEvent from '@testing-library/user-event';

describe('LoginForm', () => {
  it('submits form with entered values', async () => {
    const mockSubmit = vi.fn();
    const user = userEvent.setup();

    render(<LoginForm onSubmit={mockSubmit} />);

    await user.type(screen.getByRole('textbox', { name: /email/i }), 'test@example.com');
    await user.click(screen.getByRole('button', { name: /submit/i }));

    expect(mockSubmit).toHaveBeenCalledWith({
      email: 'test@example.com'
    });
  });
});
```

## Tips

- Test behavior, not implementation details
- Use `getByRole` over `getByTestId` when possible
- Always `await` user interactions and async queries
- Mock only what you're not testing
- Keep tests focused (one behavior per test)
