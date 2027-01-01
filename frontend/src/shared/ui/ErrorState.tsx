import { Button } from './Button';

interface ErrorStateProps {
  message: string;
  retryLabel?: string;
  onRetry?: () => void;
}

export function ErrorState({ message, retryLabel, onRetry }: ErrorStateProps) {
  return (
    <div role="alert" className="space-y-4 py-8 text-center">
      <p className="text-base text-red-900">{message}</p>
      {onRetry !== undefined && retryLabel !== undefined && (
        <Button variant="secondary" onClick={onRetry}>
          {retryLabel}
        </Button>
      )}
    </div>
  );
}
