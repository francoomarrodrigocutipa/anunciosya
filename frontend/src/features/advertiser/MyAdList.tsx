import { MyAdCard } from "./MyAdCard";
import type { PrivateAd } from "./types";

interface MyAdListProps {
  ads: PrivateAd[];
  onDelete: (ad: PrivateAd) => void;
  onWithdraw: (ad: PrivateAd) => void;
}

export function MyAdList({ ads, onDelete, onWithdraw }: MyAdListProps) {
  return (
    <div className="grid min-w-0 gap-5 md:grid-cols-2" role="list">
      {ads.map((ad) => (
        <div className="min-w-0" key={ad.id} role="listitem">
          <MyAdCard ad={ad} onDelete={onDelete} onWithdraw={onWithdraw} />
        </div>
      ))}
    </div>
  );
}
