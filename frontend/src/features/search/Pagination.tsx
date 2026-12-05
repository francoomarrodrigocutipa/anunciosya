import {
  ChevronLeftIcon,
  ChevronRightIcon,
} from "../../components/ui/Icons";

interface PaginationProps {
  label?: string;
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
}

export function Pagination({
  label = "Paginación de anuncios",
  page,
  totalPages,
  onPageChange,
}: PaginationProps) {
  if (totalPages <= 1) {
    return null;
  }
  return (
    <nav
      aria-label={label}
      className="mt-10 flex flex-wrap items-center justify-center gap-3"
    >
      <button
        aria-label="Página anterior"
        className="ay-button-secondary !px-3 sm:!px-4"
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
        type="button"
      >
        <ChevronLeftIcon className="size-4" />
        <span className="hidden sm:inline">Página anterior</span>
        <span className="sm:hidden">Anterior</span>
      </button>
      <span
        aria-live="polite"
        className="rounded-xl bg-slate-200/70 px-4 py-2.5 text-sm font-bold text-slate-700"
      >
        Página {page} de {totalPages}
      </span>
      <button
        aria-label="Página siguiente"
        className="ay-button-secondary !px-3 sm:!px-4"
        disabled={page >= totalPages}
        onClick={() => onPageChange(page + 1)}
        type="button"
      >
        <span className="hidden sm:inline">Página siguiente</span>
        <span className="sm:hidden">Siguiente</span>
        <ChevronRightIcon className="size-4" />
      </button>
    </nav>
  );
}
