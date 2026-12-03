import { SearchIcon } from "../../components/ui/Icons";

export function SearchEmptyState({
  hasFilters,
  onClear,
}: {
  hasFilters: boolean;
  onClear: () => void;
}) {
  return (
    <div className="ay-panel px-6 py-12 text-center sm:px-10">
      <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-slate-100 text-slate-500">
        <SearchIcon className="size-6" />
      </span>
      <h2 className="mt-5 text-xl font-bold text-slate-950">
        {hasFilters
          ? "No encontramos anuncios con esos filtros."
          : "Todavía no hay anuncios públicos disponibles."}
      </h2>
      <p className="mt-2 text-slate-600">
        {hasFilters
          ? "Prueba otra ubicación o categoría para ampliar la búsqueda."
          : "Vuelve más tarde para consultar nuevas oportunidades."}
      </p>
      {hasFilters && (
        <button
          className="ay-button-secondary mt-6"
          onClick={onClear}
          type="button"
        >
          Limpiar búsqueda
        </button>
      )}
    </div>
  );
}
