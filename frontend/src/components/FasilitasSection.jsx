import { gambarFasilitas } from "../gambarCMS";
import { useEffect, useId, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Building2,
  Landmark,
  Monitor,
  Presentation,
  RotateCcw,
  RotateCw,
  School,
  Users,
} from "lucide-react";
import api from "../api";
import FotoFasilitas from "./FotoFasilitas";
import "./FasilitasSection.css";

const ikonFasilitas = {
  "ruang-kelas": School,
  "gedung-putra": Building2,
  "gedung-putri": Building2,
  "laboratorium-komputer": Monitor,
  masjid: Building2,
  "aula-sekolah": Presentation,
};

const ikonKatalog = { masjid: Landmark, "aula-sekolah": Users };

export function FasilitasCard({ item, katalog = false }) {
  const [terbuka, setTerbuka] = useState(false);
  const idDetail = useId();
  const Icon = (katalog && ikonKatalog[item.slug]) || ikonFasilitas[item.slug] || Building2;
  const deskripsi = (katalog && item.deskripsi_katalog) || item.deskripsi;
  const rincian = [
    ["Jumlah ruangan", item.jumlah],
    ["Kapasitas", item.kapasitas],
    ["Kelengkapan", item.kelengkapan],
  ].filter(([, nilai]) => nilai != null && nilai !== "");

  return (
    <article className={katalog ? "fasilitas-card fasilitas-katalog-card" : "fasilitas-card"}>
      <button
        className="fasilitas-toggle"
        type="button"
        aria-label={katalog && terbuka ? `Kembali ke foto ${item.nama}` : `Detail ${item.nama}`}
        aria-controls={idDetail}
        aria-describedby={terbuka ? idDetail : undefined}
        aria-expanded={terbuka}
        onClick={() => setTerbuka((sebelumnya) => !sebelumnya)}
      />

      <div className={terbuka ? "fasilitas-flip is-flipped" : "fasilitas-flip"}>
        <div className="fasilitas-face fasilitas-front" aria-hidden={terbuka}>
          <div className="fasilitas-media">
            <FotoFasilitas gambar={item.gambar} file={!item.gambar_disembunyikan?.includes("gambar") && gambarFasilitas(item)}>
              <div className="fasilitas-placeholder" aria-hidden="true">
                <Icon size={56} strokeWidth={katalog ? undefined : 1.5} aria-hidden="true" />
              </div>
            </FotoFasilitas>
            {katalog && (
              <>
                {item.kategori_label && <span className="fasilitas-kategori">{item.kategori_label}</span>}
                <h3 className="fasilitas-katalog-nama">{item.nama}</h3>
              </>
            )}
          </div>
          <div className="fasilitas-front-copy">
            {!katalog && <h3>{item.nama}</h3>}
            <span className="fasilitas-hint">
              <RotateCw size={16} aria-hidden="true" />
              {katalog ? "Lihat Detail" : "Klik untuk detail"}
            </span>
          </div>
        </div>

        <div className="fasilitas-face fasilitas-back" aria-hidden={!terbuka}>
          {katalog && <Icon size={38} aria-hidden="true" />}
          <h3>{item.nama}</h3>
          <div className="fasilitas-detail" id={idDetail}>
            {deskripsi && <p>{deskripsi}</p>}
            {!katalog && rincian.length > 0 && (
              <dl>
                {rincian.map(([label, nilai]) => (
                  <div key={label}>
                    <dt>{label}</dt>
                    <dd>{nilai}</dd>
                  </div>
                ))}
              </dl>
            )}
            {!deskripsi && (katalog || rincian.length === 0) && (
              <p>Rincian fasilitas belum dipublikasikan.</p>
            )}
          </div>
          <span className="fasilitas-hint">
            {katalog ? <RotateCcw size={16} aria-hidden="true" /> : <RotateCw size={16} aria-hidden="true" />}
            {katalog ? "Kembali ke foto" : "Klik untuk kembali"}
          </span>
        </div>
      </div>
    </article>
  );
}

export default function FasilitasSection({ tampilSemua = false }) {
  const [fasilitas, setFasilitas] = useState(null);
  const [error, setError] = useState(false);
  const idJudul = useId();
  const Heading = tampilSemua ? "h1" : "h2";

  useEffect(() => {
    if (tampilSemua) window.scrollTo(0, 0);
  }, [tampilSemua]);

  useEffect(() => {
    const controller = new AbortController();

    api.get(tampilSemua ? "/fasilitas/" : "/fasilitas/?beranda=1", { signal: controller.signal })
      .then(({ data }) => {
        if (Array.isArray(data)) {
          setFasilitas(data);
        } else {
          setError(true);
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) setError(true);
      });

    return () => controller.abort();
  }, [tampilSemua]);

  const kartu = fasilitas;

  return (
    <section className="section fasilitas-section" aria-labelledby={idJudul}>
      <div className="container">
        <div className="fasilitas-heading">
          <span className="eyebrow">SARANA DAN PRASARANA</span>
          <Heading id={idJudul}>Fasilitas Sekolah</Heading>
        </div>

        {error ? (
          <p className="status" role="status">Gagal memuat data fasilitas.</p>
        ) : !kartu ? (
          <p className="status" role="status">Memuat fasilitas...</p>
        ) : kartu.length === 0 ? (
          <p className="empty-state">Belum ada fasilitas yang dipublikasikan.</p>
        ) : (
          <div className="fasilitas-grid">
            {kartu.map((item) => <FasilitasCard key={item.id} item={item} />)}
          </div>
        )}

        {!tampilSemua && (
          <div className="section-bottom-button">
            <Link to="/fasilitas" className="view-all-button">
              Lihat Semua Fasilitas <ArrowRight size={18} aria-hidden="true" />
            </Link>
          </div>
        )}
      </div>
    </section>
  );
}
