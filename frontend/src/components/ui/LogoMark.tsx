import type { ImgHTMLAttributes } from "react";

export function LogoMark({
  alt = "",
  className = "",
  ...props
}: ImgHTMLAttributes<HTMLImageElement>) {
  return (
    <img
      alt={alt}
      className={`block object-contain ${className}`}
      src="/anunciosya-logo.svg"
      {...props}
    />
  );
}
