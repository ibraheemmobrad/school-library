import { Link } from 'react-router';
import type { LinkProps } from 'react-router';

export function TextLink({ className = '', ...rest }: LinkProps) {
  return (
    <Link
      className={`font-semibold text-blue-800 underline underline-offset-4 hover:text-blue-950 ${className}`}
      {...rest}
    />
  );
}
