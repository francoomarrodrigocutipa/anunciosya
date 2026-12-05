const soles = new Intl.NumberFormat("es-PE", {
  style: "currency",
  currency: "PEN",
});

export function AdPrice({ price }: { price: string | null | undefined }) {
  if (price == null) return null;

  return (
    <p className="text-xl font-extrabold text-brand-900 tabular-nums">
      {soles.format(Number(price))}
    </p>
  );
}
