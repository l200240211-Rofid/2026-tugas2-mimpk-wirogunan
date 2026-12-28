import { gambarBawaan } from "../gambarCMS";
import { useEffect, useRef, useState } from "react";
import { Download, Maximize2, X, ZoomIn, ZoomOut } from "lucide-react";
import api from "../api";

const sisiBrosur = [
  { id: "depan", label: "Sisi Depan" },
  { id: "belakang", label: "Sisi Belakang" },
];

const tanggalIndonesia = new Intl.DateTimeFormat("id-ID", {
  day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
});

function BrosurLightbox({ brosur, sisiAwal, tahun, onClose, opener }) {
  const dialogRef = useRef(null);
  const viewerRef = useRef(null);
  const [sisi, setSisi] = useState(sisiAwal);
  const [zoom, setZoom] = useState(100);
  const aktif = brosur.find(({ id }) => id === sisi);

  useEffect(() => {
    const dialog = dialogRef.current;
    const overflow = document.body.style.overflow;
    dialog.showModal();
    document.body.style.overflow = "hidden";

    return () => {
      dialog.close();
      document.body.style.overflow = overflow;
      opener?.focus({ preventScroll: true });
    };
  }, [opener]);

  function pilihSisi(id) {
    if (id === sisi) return;
    setSisi(id);
    setZoom(100);
    viewerRef.current.scrollTo({ top: 0, left: 0 });
  }

  return (
    <dialog
      ref={dialogRef}
      className="kontak-lightbox"
      aria-labelledby="kontak-lightbox-title"
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
    >
      <header className="kontak-lightbox-header">
        <h2 id="kontak-lightbox-title">Brosur SPMB {tahun}</h2>
        <button type="button" aria-label="Tutup brosur" onClick={onClose} autoFocus>
          <X size={22} aria-hidden="true" />
        </button>
      </header>
      <div className="kontak-lightbox-tools">
        <div className="kontak-lightbox-sides" role="group" aria-label="Sisi brosur">
          {brosur.map(({ id, label }) => (
            <button key={id} type="button" aria-pressed={id === sisi} onClick={() => pilihSisi(id)}>
              {label}
            </button>
          ))}
        </div>
        <div className="kontak-lightbox-actions" role="group" aria-label="Tampilan dan unduhan">
          <button type="button" aria-label="Perkecil brosur" disabled={zoom <= 50} onClick={() => setZoom(zoom - 25)}>
            <ZoomOut size={19} aria-hidden="true" />
          </button>
          <output aria-label="Perbesaran">{zoom}%</output>
          <button type="button" aria-label="Perbesar brosur" disabled={zoom >= 300} onClick={() => setZoom(zoom + 25)}>
            <ZoomIn size={19} aria-hidden="true" />
          </button>
          <a className="kontak-button" href={aktif.unduh} download={aktif.namaFile}>
            <Download size={17} aria-hidden="true" /> Unduh Brosur
          </a>
        </div>
      </div>
      <div className="kontak-lightbox-viewer" ref={viewerRef} tabIndex={0} role="region" aria-label="Gambar brosur">
        <img src={aktif.src} alt={`Brosur SPMB ${tahun} – ${aktif.label}`} style={{ "--zoom": zoom / 100 }} />
      </div>
    </dialog>
  );
}

export default function ContactBrochure({ data, tahun }) {
  const [lightbox, setLightbox] = useState(null);
  const tanggal = data ? data.tanggal_buka_spmb : "2026-08-26";
  const tanggalBuka = tanggal ? tanggalIndonesia.format(new Date(tanggal)) : null;
  const labelStatus = {
    dibuka: tanggalBuka ? `Pendaftaran dibuka sejak ${tanggalBuka}.` : "Pendaftaran dibuka.",
    ditutup: "Pendaftaran ditutup.",
    informasi: "Informasi pendaftaran.",
  };
  const brosur = sisiBrosur.map(({ id, label }) => {
    const unggahan = data?.[`brosur_${id}`];
    const namaFile = `brosur-spmb-${id}.jpg`;
    const filePublik = gambarBawaan(data, "brosur_" + id, namaFile);
    return {
      id, label, namaFile: unggahan ? undefined : namaFile,
      src: unggahan || filePublik,
      unduh: unggahan ? api.getUri({ url: `/kontak/brosur/${id}/` }) : filePublik,
    };
  });
  const brosurTersedia = brosur.filter(({ src }) => src);

  function bukaBrosur(event, sisi) {
    setLightbox({ sisi, opener: event.currentTarget });
  }

  return (
    <section id="spmb" className="kontak-section kontak-brosur" tabIndex={-1} aria-labelledby="kontak-brosur-heading">
      <header className="kontak-brosur-header">
        <h2 id="kontak-brosur-heading">{data?.judul_spmb || "Brosur SPMB"} {tahun}</h2>
        <p>{data?.deskripsi_spmb || "Informasi pendaftaran, persyaratan, biaya masuk, program dan fasilitas."}</p>
        <span>{labelStatus[data?.status_spmb || "dibuka"]}</span>
        {data?.catatan_spmb && <p>{data.catatan_spmb}</p>}
      </header>
      <div className="kontak-columns kontak-brosur-grid">
        {brosur.map(({ id, label, src }) => (
          <article key={id} className="kontak-card kontak-brosur-card">
            {src ? <button type="button" className="kontak-brosur-preview" aria-label={`Perbesar brosur ${label}`} onClick={(event) => bukaBrosur(event, id)}>
              <img src={src} alt={`Brosur SPMB ${tahun} – ${label}`} loading="lazy" />
              <span><Maximize2 size={19} aria-hidden="true" /></span>
            </button> : <div className="kontak-brosur-preview" />}
            <div className="kontak-brosur-details">
              <h3>{label}</h3>
              {src ? <button type="button" className="kontak-button" aria-label={`Lihat Brosur ${label}`} onClick={(event) => bukaBrosur(event, id)}>
                Lihat Brosur
              </button> : <p>Brosur belum tersedia.</p>}
            </div>
          </article>
        ))}
      </div>
      {lightbox && brosurTersedia.some(({ id }) => id === lightbox.sisi) && (
        <BrosurLightbox
          brosur={brosurTersedia}
          sisiAwal={lightbox.sisi}
          tahun={tahun}
          opener={lightbox.opener}
          onClose={() => setLightbox(null)}
        />
      )}
    </section>
  );
}
