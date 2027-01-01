import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

import { findAccessibilityViolations } from '@/test/axe';

import { Button } from './Button';
import { ErrorSummary } from './ErrorSummary';
import { Field } from './Field';
import { Input } from './Input';

describe('Field', () => {
  it('links label, hint and error to the control', async () => {
    const { container } = render(
      <Field
        id="email"
        label="البريد الإلكتروني"
        hint="بريد المدرسة"
        error="البريد مطلوب"
        isRequired
      >
        {(props) => <Input type="email" {...props} />}
      </Field>,
    );

    const input = screen.getByRole('textbox', { name: /البريد الإلكتروني/ });
    expect(input).toHaveAccessibleDescription('البريد مطلوب بريد المدرسة');
    expect(input).toBeInvalid();
    expect(input).toBeRequired();
    expect(await findAccessibilityViolations(container)).toEqual([]);
  });

  it('is valid and undescribed without hint or error', () => {
    render(
      <Field id="name" label="الاسم">
        {(props) => <Input {...props} />}
      </Field>,
    );

    const input = screen.getByRole('textbox', { name: 'الاسم' });
    expect(input).toBeValid();
    expect(input).not.toHaveAttribute('aria-describedby');
  });
});

describe('ErrorSummary', () => {
  it('takes focus after a submit and moves focus to the field when an item is activated', async () => {
    const user = userEvent.setup();
    render(
      <>
        <ErrorSummary
          title="يوجد خطأ"
          errors={[{ fieldId: 'code', message: 'الرمز مطلوب' }]}
          focusKey={1}
        />
        <label htmlFor="code">الرمز</label>
        <input id="code" />
      </>,
    );

    expect(screen.getByRole('heading', { name: 'يوجد خطأ' }).parentElement).toHaveFocus();

    await user.click(screen.getByRole('link', { name: 'الرمز مطلوب' }));

    expect(screen.getByRole('textbox', { name: 'الرمز' })).toHaveFocus();
  });

  it('does not steal focus when errors change between submits', () => {
    const errors = [{ fieldId: 'code', message: 'الرمز مطلوب' }];
    const { rerender } = render(<ErrorSummary title="يوجد خطأ" errors={errors} focusKey={1} />);
    screen.getByRole('heading').parentElement?.blur();

    rerender(<ErrorSummary title="يوجد خطأ" errors={[...errors]} focusKey={1} />);

    expect(screen.getByRole('heading').parentElement).not.toHaveFocus();
  });

  it('renders nothing without errors', () => {
    const { container } = render(<ErrorSummary title="يوجد خطأ" errors={[]} focusKey={0} />);

    expect(container).toBeEmptyDOMElement();
  });
});

describe('Button', () => {
  it('stays focusable but ignores clicks while loading', async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();
    render(
      <Button isLoading loadingLabel="جارٍ الإرسال…" onClick={onClick}>
        إرسال
      </Button>,
    );

    const button = screen.getByRole('button', { name: 'جارٍ الإرسال…' });
    await user.tab();
    expect(button).toHaveFocus();

    await user.click(button);
    await user.keyboard('{Enter}');

    expect(onClick).not.toHaveBeenCalled();
    expect(button).toHaveAttribute('aria-disabled', 'true');
  });
});
