import { useState } from "react";
import { ArrowRight, CalendarDays, Newspaper } from "lucide-react";
import { Link } from "react-router-dom";

const dateFormatter = new Intl.DateTimeFormat("id-ID", {
  day: "numeric",
  month: "long",
  year: "numeric",
  timeZone: "Asia/Jakarta",
});

export function TanggalBerita({ tanggal, denganIkon = false }) {
  return (
    <time className="news-date" dateTime={tanggal}>
      {denganIkon && <CalendarDays size={18} aria-hidden="true" />}
      {dateFormatter.format(new Date(tanggal))}
    </time>
  );
}

export function SampulBerita({ src, alt = "", className, eager = false }) {
  const [failedSrc, setFailedSrc] = useState(null);

  return (
    <div className={className}>
      {src && failedSrc !== src ? (
        <img
          src={src}
          alt={alt}
          loading={eager ? "eager" : "lazy"}
          onError={() => setFailedSrc(src)}
        />
      ) : (
        <div className="news-placeholder" aria-hidden="true">
          <Newspaper strokeWidth={1.4} />
        </div>
      )}
    </div>
  );
}

export function StatusBerita({ children, onRetry }) {
  return (
    <div className="empty-state news-status" role={onRetry ? "alert" : "status"}>
      <p>{children}</p>
      {onRetry && (
        <button className="news-button" type="button" onClick={onRetry}>
          Coba Lagi
        </button>
      )}
    </div>
  );
}

export default function BeritaCard({ berita }) {
  const detailUrl = `/berita/${berita.slug}`;

  return (
    <article className="news-card">
      <Link to={detailUrl} className="news-cover-link" aria-label={berita.judul}>
        <SampulBerita src={berita.gambar_sampul} className="news-card-cover" />
      </Link>

      <div className="news-content">
        <TanggalBerita tanggal={berita.tanggal_terbit} />
        <h3><Link to={detailUrl}>{berita.judul}</Link></h3>
        <p>{berita.ringkasan}</p>
        <Link
          to={detailUrl}
          className="text-link news-read-more"
          aria-label={`Baca Selengkapnya: ${berita.judul}`}
        >
          Baca Selengkapnya <ArrowRight size={16} aria-hidden="true" />
        </Link>
      </div>
    </article>
  );
}
