import { gambarBawaan } from "../gambarCMS";
import { useState } from "react";
import { BookOpen } from "lucide-react";
import { ikonProgram } from "../ikonProgram";

export default function ProgramMedia({ program, icon, warna = "biru", file }) {
  const Icon = ikonProgram[program.ikon] || icon || BookOpen;
  const [gagal, setGagal] = useState([]);
  const lokal = gambarBawaan(program, "gambar", file);
  const src = [program.gambar, lokal].find((url) => url && !gagal.includes(url));

  return (
    <div className="program-media" data-warna={warna}>
      {src
        ? <img key={src} src={src} alt={file ? program.nama : ""} loading="lazy" onError={() => setGagal((lama) => [...lama, src])} />
        : <span><Icon size={30} aria-hidden="true" /></span>}
    </div>
  );
}
