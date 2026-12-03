export function LoadingState({ message }: { message: string }) {
  return (
    <div className="ay-panel flex items-center gap-4 p-5" role="status">
      <span
        aria-hidden="true"
        className="size-5 shrink-0 animate-spin rounded-full border-2 border-brand-200 border-t-brand-600"
      />
      <span className="text-sm font-semibold text-slate-600">{message}</span>
    </div>
  );
}
