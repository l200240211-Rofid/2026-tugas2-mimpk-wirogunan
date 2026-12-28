import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";
import AgendaCard from "../components/AgendaCard";
import { formatBulan, formatTanggal, hariIniWib, pekanDalamBulan, ubahBulan } from "../agendaDates";
import useApiData from "../useApiData";

const hariPekan = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"];

function KalenderAgenda({ bulan, hariIni, tanggalTerpilih, perTanggal, onBulan, onTanggal, onReset, allMonths }) {
  const pekan = pekanDalamBulan(bulan);
  const kategoriBulan = new Map();
  for (const [tanggal, kegiatan] of perTanggal) {
    if (!tanggal.startsWith(bulan)) continue;
    for (const agenda of kegiatan) {
      if (agenda.kategori) kategoriBulan.set(agenda.kategori, agenda.kategori_label);
    }
  }

  return (
    <section className="agenda-calendar" aria-labelledby="agenda-calendar-title">
      <div className="agenda-calendar-header">
        <button className="agenda-control" type="button" onClick={() => onBulan(-1)} aria-label="Bulan sebelumnya">
          <ChevronLeft size={20} aria-hidden="true" />
        </button>
        <h3 id="agenda-calendar-title" aria-live="polite">{formatBulan(bulan)}</h3>
        <button className="agenda-control" type="button" onClick={() => onBulan(1)} aria-label="Bulan berikutnya">
          <ChevronRight size={20} aria-hidden="true" />
        </button>
      </div>

      <table aria-labelledby="agenda-calendar-title">
        <thead>
          <tr>
            {hariPekan.map((hari) => (
              <th key={hari} scope="col" abbr={hari}>{hari.slice(0, 3)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {pekan.map((minggu, indeks) => (
            <tr key={indeks}>
              {minggu.map((tanggal, kolom) => {
                if (!tanggal) return <td key={kolom} />;
                const kegiatan = perTanggal.get(tanggal) || [];
                const kategori = new Set(kegiatan.map((agenda) => agenda.kategori));
                const label = formatTanggal(tanggal);
                return (
                  <td key={kolom}>
                    <button
                      className="agenda-calendar-day"
                      type="button"
                      data-tanggal={tanggal}
                      aria-label={kegiatan.length ? `${label}, ${kegiatan.length} agenda` : label}
                      aria-current={tanggal === hariIni ? "date" : undefined}
                      aria-pressed={tanggal === tanggalTerpilih}
                      onClick={() => onTanggal(tanggal)}
                    >
                      {Number(tanggal.slice(-2))}
                      <span className="agenda-calendar-dots" aria-hidden="true">
                        {[...kategori].map((kode) => <span key={kode} data-kategori={kode} />)}
                      </span>
                    </button>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>

      {kategoriBulan.size > 0 && (
        <ul className="agenda-calendar-legend" aria-label="Kategori agenda bulan ini">
          {[...kategoriBulan].map(([kode, nama]) => (
            <li key={kode}><span data-kategori={kode} aria-hidden="true" /> {nama}</li>
          ))}
        </ul>
      )}

      <button
        className="agenda-control agenda-reset"
        type="button"
        onClick={onReset}
        disabled={!tanggalTerpilih && !allMonths}
      >
        Semua Agenda Bulan Ini
      </button>
    </section>
  );
}

function KelompokAgenda({ judul, agenda, children, kosong }) {
  if (!agenda.length && !kosong) return null;
  return (
    <section className="agenda-group">
      <div className="agenda-group-header">
        <h3>{judul}</h3>
        {children}
      </div>
      {agenda.length
        ? agenda.map((item) => <AgendaCard key={item.id} agenda={item} />)
        : <p className="empty-state agenda-feedback" role="status">{kosong}</p>}
    </section>
  );
}

function JadwalMadrasah({ data }) {
  const hariIni = hariIniWib();
  const [bulan, setBulan] = useState(() => hariIni.slice(0, 7));
  const [tanggalTerpilih, setTanggalTerpilih] = useState(null);
  const [allMonths, setAllMonths] = useState(true);

  const perTanggal = new Map();
  const berlangsung = [];
  const tentatif = [];
  const terjadwal = [];
  const tanggalBulan = pekanDalamBulan(bulan).flat().filter(Boolean);
  const dalamBulan = [];

  for (const agenda of data) {
    const tanggal = agenda.tanggal_pelaksanaan;
    if (tanggal && agenda.status !== "tentatif") {
      const akhir = agenda.tanggal_akhir || tanggal;
      const cocok = tanggalBulan.filter((hari) => hari >= tanggal && hari <= akhir);
      for (const hari of cocok) {
        const kegiatan = perTanggal.get(hari) || [];
        kegiatan.push(agenda);
        perTanggal.set(hari, kegiatan);
      }
      if (cocok.length && agenda.status !== "berlangsung") dalamBulan.push(agenda);
    }

    if (agenda.status === "berlangsung") berlangsung.push(agenda);
    else if (agenda.status === "tentatif" || !tanggal) tentatif.push(agenda);
    else terjadwal.push(agenda);
  }

  const agendaHarian = perTanggal.get(tanggalTerpilih) || [];
  const jadwal = tanggalTerpilih ? agendaHarian : allMonths ? terjadwal : dalamBulan;
  const agendaBerlangsung = tanggalTerpilih
    ? berlangsung.filter((agenda) => !agendaHarian.includes(agenda))
    : berlangsung;
  const labelJadwal = tanggalTerpilih
    ? formatTanggal(tanggalTerpilih)
    : allMonths ? "" : formatBulan(bulan);

  function pilihBulan(selisih) {
    setBulan((sebelumnya) => ubahBulan(sebelumnya, selisih));
    setTanggalTerpilih(null);
    setAllMonths(false);
  }

  function semuaAgendaBulanIni() {
    setTanggalTerpilih(null);
    setAllMonths(false);
  }

  return (
    <div className="agenda-layout">
      <KalenderAgenda
        bulan={bulan}
        hariIni={hariIni}
        tanggalTerpilih={tanggalTerpilih}
        perTanggal={perTanggal}
        onBulan={pilihBulan}
        onTanggal={setTanggalTerpilih}
        onReset={semuaAgendaBulanIni}
        allMonths={allMonths}
      />
      <div className="agenda-list">
        <KelompokAgenda
          judul={tanggalTerpilih ? "Agenda pada Tanggal Terpilih" : "Agenda Terjadwal"}
          agenda={jadwal}
          kosong={tanggalTerpilih ? "Tidak ada agenda bertanggal pasti pada tanggal ini." : "Belum ada agenda terjadwal untuk ditampilkan."}
        >
          {labelJadwal && <p className="agenda-scope" aria-live="polite">{labelJadwal}</p>}
          {(tanggalTerpilih || (!allMonths && terjadwal.length > dalamBulan.length)) && (
            <button className="agenda-control" type="button" onClick={() => {
              setTanggalTerpilih(null);
              setAllMonths(true);
            }}>
              Lihat Semua Bulan
            </button>
          )}
        </KelompokAgenda>
        <KelompokAgenda judul="Sedang Berlangsung" agenda={agendaBerlangsung} />
        <KelompokAgenda judul="Jadwal Tentatif" agenda={tentatif} />
      </div>
    </div>
  );
}

export default function Agenda() {
  const { data, loading, error, retry } = useApiData("/agenda/");

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  return (
    <div className="agenda-page">
      <section className="profil-banner">
        <div className="container">
          <h1>Agenda Madrasah</h1>
          <p>Informasi jadwal kegiatan MIM PK Wirogunan.</p>
          <nav className="profil-breadcrumb" aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link>
            <span aria-hidden="true"> / </span>
            <span aria-current="page">Agenda</span>
          </nav>
        </div>
      </section>

      <div className="profil-background">
        <section className="container section" aria-labelledby="agenda-jadwal">
          <div className="section-heading agenda-heading">
            <span className="eyebrow">KALENDER KEGIATAN</span>
            <h2 id="agenda-jadwal">Jadwal Madrasah</h2>
          </div>
          {loading && <p className="empty-state agenda-feedback" role="status">Memuat agenda...</p>}
          {error && (
            <div className="empty-state agenda-feedback" role="alert">
              <p>Gagal memuat agenda.</p>
              <button className="agenda-control" type="button" onClick={retry}>Coba Lagi</button>
            </div>
          )}
          {data && <JadwalMadrasah data={data} />}
        </section>
      </div>
    </div>
  );
}
