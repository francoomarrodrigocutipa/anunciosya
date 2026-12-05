import { useEffect, useState, type KeyboardEvent } from "react";

import { SearchIcon } from "../../components/ui/Icons";

const keywordSuggestions = [
  "Departamento en alquiler",
  "Bicicleta",
  "Atención al cliente",
  "Técnico electricista",
  "Terreno",
  "Reparación de electrodomésticos",
];

function normalize(value: string): string {
  return value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

export function KeywordSearch({
  value,
  onChange,
}: {
  value: string;
  onChange: (value: string) => void;
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const query = normalize(value.trim());
  const suggestions = keywordSuggestions.filter((suggestion) => normalize(suggestion).includes(query));
  const showSuggestions = isOpen && suggestions.length > 0;
  const activeSuggestion = showSuggestions ? suggestions[activeIndex] : undefined;
  const activeOptionId = activeSuggestion ? `keyword-suggestion-${activeIndex}` : undefined;

  useEffect(() => {
    if (activeOptionId) {
      document.getElementById(activeOptionId)?.scrollIntoView?.({ block: "nearest" });
    }
  }, [activeOptionId]);

  function closeSuggestions() {
    setIsOpen(false);
    setActiveIndex(-1);
  }

  function selectSuggestion(suggestion: string) {
    onChange(suggestion);
    closeSuggestions();
  }

  function navigateSuggestions(event: KeyboardEvent<HTMLInputElement>) {
    if (event.nativeEvent.isComposing) return;

    if (event.key === "Escape" && showSuggestions) {
      event.preventDefault();
      closeSuggestions();
    } else if (event.key === "Enter") {
      if (activeSuggestion) {
        event.preventDefault();
        selectSuggestion(activeSuggestion);
      } else {
        closeSuggestions();
      }
    } else if (suggestions.length && (event.key === "ArrowDown" || event.key === "ArrowUp")) {
      event.preventDefault();
      setIsOpen(true);
      const lastIndex = suggestions.length - 1;
      const nextIndex = event.key === "ArrowDown"
        ? Math.min(activeIndex + 1, lastIndex)
        : activeIndex <= 0 ? lastIndex : activeIndex - 1;
      setActiveIndex(nextIndex);
    }
  }

  return (
    <div className="min-w-0 min-[360px]:col-span-2 md:relative md:col-span-1">
      <div className="flex min-h-[3.75rem] items-center gap-3 rounded-[1.15rem] px-3 focus-within:bg-brand-50 focus-within:ring-2 focus-within:ring-brand-500 focus-within:ring-inset sm:px-4">
        <SearchIcon className="size-5 shrink-0 text-brand-700" />
        <div className="min-w-0 flex-1 py-2">
          <label className="block text-xs font-extrabold text-brand-950" htmlFor="keywords">
            ¿Qué buscas?
          </label>
          <input
            aria-activedescendant={activeOptionId}
            aria-autocomplete="list"
            aria-controls={showSuggestions ? "keyword-suggestions" : undefined}
            aria-expanded={showSuggestions}
            autoComplete="off"
            className="w-full bg-transparent text-base leading-6 text-ink-950 placeholder:text-slate-500 focus-visible:outline-none!"
            enterKeyHint="search"
            id="keywords"
            maxLength={120}
            onBlur={closeSuggestions}
            onChange={(event) => {
              onChange(event.target.value);
              setIsOpen(true);
              setActiveIndex(-1);
            }}
            onClick={() => setIsOpen(true)}
            onFocus={() => setIsOpen(true)}
            onKeyDown={navigateSuggestions}
            placeholder="Ej. bicicleta, alquiler o servicios"
            role="combobox"
            type="text"
            value={value}
          />
        </div>
      </div>
      {showSuggestions && (
        <div
          className="ay-panel absolute inset-x-0 top-full z-20 mt-2 p-2 shadow-xl shadow-brand-950/15"
          onMouseDown={(event) => event.preventDefault()}
        >
          <p className="px-3 pt-2 pb-1.5 text-xs font-extrabold tracking-wide text-brand-800" id="keyword-suggestions-title">
            Sugerencias de búsqueda
          </p>
          <ul aria-labelledby="keyword-suggestions-title" id="keyword-suggestions" role="listbox">
            {suggestions.map((suggestion, index) => (
              <li
                aria-selected={activeIndex === index}
                className="flex min-h-10 cursor-pointer items-center gap-3 rounded-xl px-3 py-2 text-sm font-semibold text-ink-950 hover:bg-brand-50 aria-selected:bg-brand-100"
                id={`keyword-suggestion-${index}`}
                key={suggestion}
                onClick={() => selectSuggestion(suggestion)}
                role="option"
              >
                <SearchIcon className="size-4 shrink-0 text-brand-700" />
                {suggestion}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
