import { useRef, useState } from "react";
import { ChevronLeft, ChevronRight, ImageOff, Maximize2, X } from "lucide-react";
import FotoFasilitas from "./FotoFasilitas";
import { gambarGaleri } from "../gambarCMS";

function GambarGaleri({ item, eager = false }) {
  return (
    <FotoFasilitas gambar={gambarGaleri(item)} file={item.file_publik} alt={eager ? item.caption : ""} eager={eager}>
      <span className="galeri-placeholder"><ImageOff size={25} aria-hidden="true" /> Foto tidak tersedia</span>
    </FotoFasilitas>
  );
}

export default function GaleriFasilitas({ foto }) {
  const dialog = useRef(null);
  const [aktif, setAktif] = useState(0);
  const item = foto[aktif] ?? foto[0];

  function buka(index) {
    setAktif(index);
    dialog.current.showModal();
  }

  function pindah(arah) {
    setAktif((index) => (index + arah + foto.length) % foto.length);
  }

  function navigasiKeyboard(event) {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    pindah(event.key === "ArrowLeft" ? -1 : 1);
  }

  return (
    <>
      <div className="galeri-bento">
        {foto.map((gambar, index) => (
          <button type="button" key={gambar.id} className="galeri-tile" onClick={() => buka(index)}>
            <GambarGaleri item={gambar} />
            <span className="galeri-caption">
              {gambar.caption}
              {gambar.ilustrasi && <small>Ilustrasi berbasis dokumentasi</small>}
            </span>
            <span className="galeri-maximize"><Maximize2 size={18} aria-hidden="true" /></span>
          </button>
        ))}
      </div>
      {foto.some((gambar) => gambar.ilustrasi) && (
        <p className="galeri-catatan">Foto berlabel ilustrasi direkonstruksi dengan AI berdasarkan dokumentasi madrasah.</p>
      )}

      <dialog
        className="galeri-dialog"
        ref={dialog}
        aria-labelledby="galeri-caption-dialog"
        onKeyDown={navigasiKeyboard}
        onClick={(event) => {
          if (event.target === event.currentTarget) dialog.current.close();
        }}
      >
        <div className="galeri-dialog-panel">
          <button autoFocus type="button" className="galeri-close" aria-label="Tutup galeri" onClick={() => dialog.current.close()}>
            <X size={22} aria-hidden="true" />
          </button>
          <div className="galeri-dialog-picture"><GambarGaleri key={item.id} item={item} eager /></div>
          <div className="galeri-dialog-controls">
            <button type="button" aria-label="Foto sebelumnya" onClick={() => pindah(-1)} disabled={foto.length < 2}>
              <ChevronLeft size={22} aria-hidden="true" />
            </button>
            <div id="galeri-caption-dialog" aria-live="polite">
              <strong>{item.caption}</strong>
              {item.ilustrasi && <small>Ilustrasi berbasis dokumentasi</small>}
            </div>
            <button type="button" aria-label="Foto berikutnya" onClick={() => pindah(1)} disabled={foto.length < 2}>
              <ChevronRight size={22} aria-hidden="true" />
            </button>
          </div>
        </div>
      </dialog>
    </>
  );
}
