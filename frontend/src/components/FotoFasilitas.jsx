import { useState } from "react";
import { asetGambar } from "../gambarCMS";

function GambarDenganFallback({ gambar, lokal, alt, eager, children }) {
  const [posisi, setPosisi] = useState(0);
  const sumber = [...new Set([gambar, lokal].filter(Boolean))];
  const src = sumber[posisi];

  return src ? (
    <img key={src} src={src} alt={alt} loading={eager ? "eager" : "lazy"} onError={() => setPosisi(posisi + 1)} />
  ) : children;
}

export default function FotoFasilitas({ gambar, file, alt = "", eager = false, children }) {
  const lokal = asetGambar(file);
  return (
    <GambarDenganFallback key={JSON.stringify([gambar, lokal])} gambar={gambar} lokal={lokal} alt={alt} eager={eager}>
      {children}
    </GambarDenganFallback>
  );
}
