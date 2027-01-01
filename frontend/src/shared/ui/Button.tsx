import type { ButtonHTMLAttributes, MouseEvent } from 'react';

type ButtonVariant = 'primary' | 'secondary';

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary: 'bg-blue-700 text-white hover:bg-blue-800 aria-disabled:bg-blue-700/70',
  secondary:
    'border border-slate-400 bg-white text-slate-900 hover:bg-slate-100 aria-disabled:text-slate-600',
};

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  /** While true the button stays focusable but inert, and shows `loadingLabel`. */
  isLoading?: boolean;
  loadingLabel?: string;
}

export function Button({
  variant = 'primary',
  isLoading = false,
  loadingLabel,
  type = 'button',
  className = '',
  onClick,
  children,
  ...rest
}: ButtonProps) {
  function handleClick(event: MouseEvent<HTMLButtonElement>) {
    if (isLoading) {
      event.preventDefault();
      return;
    }
    onClick?.(event);
  }

  return (
    <button
      type={type}
      aria-disabled={isLoading || undefined}
      onClick={handleClick}
      className={`inline-flex min-h-11 items-center justify-center rounded-md px-5 py-2 text-base font-semibold transition-colors aria-disabled:cursor-not-allowed ${VARIANT_CLASSES[variant]} ${className}`}
      {...rest}
    >
      {isLoading && loadingLabel !== undefined ? loadingLabel : children}
    </button>
  );
}
