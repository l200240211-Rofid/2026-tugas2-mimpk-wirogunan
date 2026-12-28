import { useId, useState } from "react";
import { CalendarDays, ChevronDown, Clock, MapPin } from "lucide-react";
import { formatJam, formatTanggal } from "../agendaDates";

export function AgendaStatus({ agenda }) {
  return (
    <span className="agenda-status-badge" data-status={agenda.status}>
      {agenda.status_label}
    </span>
  );
}

export function JadwalAgenda({ agenda }) {
  const tanggal = agenda.status === "tentatif" ? null : agenda.tanggal_pelaksanaan;

  return (
    <span className="agenda-metadata">
      {tanggal ? (
        <>
          <span>
            <CalendarDays size={16} aria-hidden="true" />
            <time dateTime={tanggal}>{formatTanggal(tanggal)}</time>
            {agenda.tanggal_akhir && agenda.tanggal_akhir !== tanggal && <time dateTime={agenda.tanggal_akhir}>– {formatTanggal(agenda.tanggal_akhir)}</time>}
          </span>
          {agenda.waktu_mulai && (
            <span>
              <Clock size={16} aria-hidden="true" />
              <time dateTime={agenda.waktu_mulai}>{formatJam(agenda.waktu_mulai)}</time>
              {agenda.waktu_selesai && <time dateTime={agenda.waktu_selesai}>– {formatJam(agenda.waktu_selesai)}</time>}
            </span>
          )}
        </>
      ) : (
        <span>
          <Clock size={16} aria-hidden="true" />
          {agenda.periode || (agenda.status === "berlangsung" ? agenda.status_label : "Tanggal belum ditentukan")}
        </span>
      )}
      {agenda.tempat && (
        <span><MapPin size={16} aria-hidden="true" /> {agenda.tempat}</span>
      )}
    </span>
  );
}

export default function AgendaCard({ agenda }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  const hasDetails = Boolean(agenda.gambar || (agenda.keterangan && agenda.keterangan !== agenda.ringkasan));
  const tags = (
    <span className="agenda-card-tags">
      {agenda.kategori_label && <span className="agenda-category">{agenda.kategori_label}</span>}
      {agenda.status !== "terjadwal" && <AgendaStatus agenda={agenda} />}
    </span>
  );

  return (
    <article className="agenda-record" data-kategori={agenda.kategori}>
      {hasDetails ? (
        <h4 className="agenda-record-heading" aria-labelledby={`${id}-name`}>
          <button
            className="agenda-record-summary"
            type="button"
            aria-expanded={open}
            aria-controls={`${id}-details`}
            aria-labelledby={`${id}-name`}
            onClick={() => setOpen((previous) => !previous)}
          >
            <span className="agenda-record-title">
              <span id={`${id}-name`}>{agenda.nama_kegiatan}</span>
              <ChevronDown size={18} aria-hidden="true" />
            </span>
            <JadwalAgenda agenda={agenda} />
            {agenda.ringkasan && <span className="agenda-record-excerpt">{agenda.ringkasan}</span>}
            {tags}
          </button>
        </h4>
      ) : (
        <div className="agenda-record-summary">
          <h4 className="agenda-record-title">{agenda.nama_kegiatan}</h4>
          <JadwalAgenda agenda={agenda} />
          {(agenda.ringkasan || agenda.keterangan) && (
            <p className="agenda-record-excerpt">{agenda.ringkasan || agenda.keterangan}</p>
          )}
          {tags}
        </div>
      )}

      {hasDetails && (
        <div className="agenda-record-detail" id={`${id}-details`} inert={!open} data-open={open}>
          <div>
            {agenda.gambar && <img src={agenda.gambar} alt={agenda.nama_kegiatan} loading="lazy" />}
            {agenda.keterangan && <p>{agenda.keterangan}</p>}
          </div>
        </div>
      )}
    </article>
  );
}
