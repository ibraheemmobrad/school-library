import { render, screen } from '@testing-library/react';

import { findAccessibilityViolations } from '@/test/axe';

import { App } from './App';

describe('App', () => {
  it('renders the library title as the main heading', () => {
    render(<App />);

    expect(screen.getByRole('heading', { level: 1, name: 'المكتبة المدرسية' })).toBeInTheDocument();
    expect(screen.getByRole('main')).toBeInTheDocument();
  });

  it('has no detectable accessibility violations', async () => {
    const { container } = render(<App />);

    expect(await findAccessibilityViolations(container)).toEqual([]);
  });
});
