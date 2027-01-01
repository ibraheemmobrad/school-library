interface LoadingStateProps {
  label: string;
}

export function LoadingState({ label }: LoadingStateProps) {
  return (
    <p role="status" className="py-8 text-center text-base text-slate-700">
      {label}
    </p>
  );
}
