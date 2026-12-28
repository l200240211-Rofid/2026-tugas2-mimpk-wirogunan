import { useState } from "react";
import { ArrowRight, Trophy } from "lucide-react";
import { Link } from "react-router-dom";

const formatTanggal = new Intl.DateTimeFormat("id-ID", {
  day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
});

export function PrestasiTanggal({ prestasi }) {
  if (!prestasi.tanggal) return null;

  const mulai = new Date(`${prestasi.tanggal}T00:00:00Z`);
  const selesai = prestasi.tanggal_selesai && new Date(`${prestasi.tanggal_selesai}T00:00:00Z`);

  return (
    <span className="prestasi-date">
      <span>{prestasi.jenis_tanggal_label}</span>
      {selesai
        ? <span>{formatTanggal.formatRange(mulai, selesai)}</span>
        : <time dateTime={prestasi.tanggal}>{formatTanggal.format(mulai)}</time>}
    </span>
  );
}

export function PrestasiPeringkat({ children }) {
  return (
    <span className="prestasi-badge">
      <Trophy size={16} aria-hidden="true" /> {children}
    </span>
  );
}

export function PrestasiPoster({ prestasi, eager = false }) {
  const [failed, setFailed] = useState([]);
  const publik = prestasi.poster_publik && `${import.meta.env.BASE_URL}${prestasi.poster_publik}`;
  const src = [prestasi.gambar, publik].find((candidate) => candidate && !failed.includes(candidate));

  return (
    <div className="prestasi-image">
      {src ? (
        <img
          key={src}
          src={src}
          alt={`Poster ${prestasi.judul}`}
          loading={eager ? "eager" : "lazy"}
          onError={() => setFailed((previous) => [...previous, src])}
        />
      ) : (
        <div className="prestasi-poster">
          <Trophy size={44} strokeWidth={1.5} aria-hidden="true" />
          <span>Poster tidak tersedia</span>
        </div>
      )}
    </div>
  );
}

export function PrestasiFeedback({ children, onRetry }) {
  return (
    <div className="empty-state prestasi-feedback" role={onRetry ? "alert" : "status"}>
      <p>{children}</p>
      {onRetry && (
        <button type="button" className="prestasi-action" onClick={onRetry}>Coba Lagi</button>
      )}
    </div>
  );
}

export function PrestasiGrid({ data, search = "", tampilkanDeskripsi = false }) {
  return (
    <div className="prestasi-grid">
      {data.map((prestasi) => (
        <article key={prestasi.id} className="prestasi-card">
          <Link
            to={{ pathname: `/prestasi/${prestasi.id}`, search }}
            className="prestasi-card-link"
            aria-labelledby={`prestasi-card-${prestasi.id}`}
          >
            <PrestasiPoster prestasi={prestasi} />
            <div className="prestasi-content">
              <PrestasiPeringkat>{prestasi.peringkat}</PrestasiPeringkat>
              <h3 id={`prestasi-card-${prestasi.id}`}>{prestasi.judul}</h3>
              {tampilkanDeskripsi && prestasi.deskripsi && (
                <p className="prestasi-card-description">{prestasi.deskripsi}</p>
              )}
              <div className="prestasi-card-meta">
                {prestasi.tingkat && <span>Tingkat {prestasi.tingkat}</span>}
                <PrestasiTanggal prestasi={prestasi} />
              </div>
              <span className="prestasi-card-cta">
                Lihat Detail <ArrowRight size={16} aria-hidden="true" />
              </span>
            </div>
          </Link>
        </article>
      ))}
    </div>
  );
}
