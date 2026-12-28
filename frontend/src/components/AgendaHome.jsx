import { ArrowRight, CalendarDays, Clock } from "lucide-react";
import { Link } from "react-router-dom";
import { AgendaStatus, JadwalAgenda } from "./AgendaCard";
import useApiData from "../useApiData";
import { bagianTanggal } from "../agendaDates";

export default function AgendaHome() {
  const { data, loading, error, retry } = useApiData("/agenda/?waktu=beranda");

  return (
    <div className="home-pattern home-pattern-blue agenda-home">
      <section className="container section" aria-labelledby="agenda-mendatang">
        <div className="section-heading agenda-heading">
          <span className="eyebrow">KEGIATAN</span>
          <h2 id="agenda-mendatang">Agenda Mendatang</h2>
        </div>

        {loading && <p className="empty-state agenda-feedback" role="status">Memuat agenda...</p>}
        {error && (
          <div className="empty-state agenda-feedback" role="alert">
            <p>Gagal memuat agenda.</p>
            <button className="agenda-control" type="button" onClick={retry}>Coba Lagi</button>
          </div>
        )}
        {data?.length === 0 && (
          <p className="empty-state agenda-feedback">Belum ada agenda mendatang yang dipublikasikan.</p>
        )}
        {data?.length > 0 && (
          <div className="agenda-home-grid">
            {data.slice(0, 3).map((agenda) => (
              <AgendaHomeCard key={agenda.id} agenda={agenda} />
            ))}
          </div>
        )}

        <div className="section-bottom-button">
          <Link to="/agenda" className="view-all-button">
            Lihat Semua Agenda <ArrowRight size={18} aria-hidden="true" />
          </Link>
        </div>
      </section>
    </div>
  );
}

function AgendaHomeCard({ agenda }) {
  const tanggal = agenda.tanggal_pelaksanaan && agenda.status !== "tentatif"
    ? bagianTanggal(agenda.tanggal_pelaksanaan)
    : null;
  const WaktuIcon = agenda.status === "berlangsung" ? Clock : CalendarDays;

  return (
    <article className="agenda-home-card" data-kategori={agenda.kategori}>
      <div className="agenda-home-card-top">
        {tanggal ? (
          <div className="agenda-date-tile" aria-hidden="true">
            <strong>{tanggal.day}</strong>
            <span>{tanggal.month}</span>
            <small>{tanggal.year}</small>
          </div>
        ) : (
          <div className="agenda-date-tile agenda-icon-tile" aria-hidden="true">
            <WaktuIcon size={28} />
          </div>
        )}
        {agenda.status === "berlangsung" && <AgendaStatus agenda={agenda} />}
      </div>
      <h3>{agenda.nama_kegiatan}</h3>
      {(agenda.status !== "berlangsung" || agenda.tanggal_pelaksanaan || agenda.periode || agenda.tempat) && (
        <JadwalAgenda agenda={agenda} />
      )}
    </article>
  );
}
