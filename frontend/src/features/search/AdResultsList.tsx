import { AdCard } from "./AdCard";
import type { PublicAdSummary } from "./types";

export function AdResultsList({ ads }: { ads: PublicAdSummary[] }) {
  return (
    <div className="grid min-w-0 gap-5 sm:grid-cols-2 xl:grid-cols-3" role="list">
      {ads.map((ad) => (
        <div className="min-w-0" key={ad.id} role="listitem">
          <AdCard ad={ad} />
        </div>
      ))}
    </div>
  );
}
