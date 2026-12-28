import { useEffect } from "react";
import {
  ArrowRight, BookMarked, BookOpen, Calendar, Check, ClipboardCheck, FlaskConical,
  Goal, GraduationCap, HeartHandshake, HeartPulse, Languages, Mic, Music, Palette,
  PencilLine, School, Scissors, Shield, Tent, Trophy,
} from "lucide-react";
import { Link, useParams } from "react-router-dom";
import ProgramMedia from "../components/ProgramMedia";
import useApiData from "../useApiData";
import usePageMetadata from "../usePageMetadata";
import "./Program.css";

const tahapan = [
  ["Halaqah", BookOpen, "Pembelajaran hafalan dalam kelompok melingkar sekitar 10 siswa."],
  ["Ujian Juz'iyah", ClipboardCheck, "Evaluasi kelancaran dan ketepatan hafalan sesuai ketentuan madrasah."],
  ["Qur'an Camp", Tent, "Penguatan hafalan dan karakter Qur'ani."],
  ["Wisuda Tahfidz", GraduationCap, "Apresiasi atas pencapaian hafalan Al-Qur'an."],
];

const lainnya = [
  ["islamic-full-day-school", School, "hijau"],
  ["hafalan-hadis-arbain", BookMarked, "biru"],
  ["sekolah-ramah-anak", HeartHandshake, "kuning"],
  ["sekolah-sehat", HeartPulse, "hijau"],
];

const wajib = [
  ["hizbul-wathan", Tent, "hijau", "Jumat"],
  ["tapak-suci", Shield, "merah", "Sabtu"],
];

const pilihan = [
  ["futsal", Goal, "hijau"],
  ["badminton", Trophy, "kuning"],
  ["handmade", Scissors, "biru"],
  ["pildacil", Mic, "hijau"],
  ["melukis", Palette, "merah"],
  ["tari", Music, "kuning"],
  ["english-club", Languages, "biru"],
  ["mipa", FlaskConical, "hijau"],
];

function Heading({ id, label, title, children }) {
  return (
    <header className="program-page-heading">
      {label && <span className="eyebrow">{label}</span>}
      <h2 id={id}>{title}</h2>
      {children && <p>{children}</p>}
    </header>
  );
}

function Feature({ program, file, label, icon, reverse = false, children }) {
  return (
    <article id={program.slug} className={`program-page-card program-feature${reverse ? " program-feature-reverse" : ""}`}>
      <ProgramMedia program={program} file={file} icon={icon} />
      <div className="program-feature-content">
        <span className="program-feature-label">{label}</span>
        <h3>{program.nama}</h3>
        <p>{program.deskripsi}</p>
        {children}
      </div>
    </article>
  );
}

function KartuProgram({ program, icon, warna, jadwal, ringkas = false }) {
  const Judul = jadwal || ringkas ? "h4" : "h3";
  return (
    <article id={program.slug} className="program-page-card program-page-item">
      <ProgramMedia program={program} icon={icon} warna={warna} />
      <div>
        <Judul>{program.nama}</Judul>
        {!ringkas && <p>{program.deskripsi}</p>}
        {jadwal && <span className="program-jadwal"><Calendar size={17} aria-hidden="true" /> {jadwal}</span>}
      </div>
    </article>
  );
}

function KumpulanKartu({ program, konfigurasi, ringkas, className }) {
  return (
    <div className={className}>
      {konfigurasi.map(([slug, Icon, warna, jadwal]) => (
        program.has(slug) && (
          <KartuProgram key={slug} program={program.get(slug)} icon={Icon} warna={warna} jadwal={jadwal} ringkas={ringkas} />
        )
      ))}
    </div>
  );
}

function kartuKategori(data, kategori, bawaan) {
  const styles = new Map(bawaan.map(([slug, ...attrs]) => [slug, attrs]));
  return data.filter((item) => item.kategori === kategori)
    .map(({ slug }) => [slug, ...(styles.get(slug) || [BookOpen, "biru"])]);
}

function PembelajaranDasar({ program }) {
  const pelajaran = [
    ["membaca-menulis-berhitung", "Calistung", PencilLine, "biru"],
    ["iqra", "Iqra", BookOpen, "hijau"],
  ];

  return (
    <section aria-labelledby="program-dasar">
      <Heading id="program-dasar" title="Pembelajaran Dasar Kelas 1-2" />
      <div className="program-page-card program-dasar">
        {pelajaran.map(([slug, nama, Icon, warna]) => (
          program.has(slug) && (
            <article key={slug} id={slug}>
              <ProgramMedia program={program.get(slug)} icon={Icon} warna={warna} />
              <div><h3>{nama}</h3><p>{program.get(slug).deskripsi}</p></div>
            </article>
          )
        ))}
      </div>
    </section>
  );
}

function KontenProgram({ data }) {
  const program = new Map(data.map((item) => [item.slug, item]));
  const tahfidz = program.get("tahfidz-al-quran");
  const camp = program.get("quran-camp");
  const bagianKhusus = new Set(["tahfidz-al-quran", "quran-camp", "membaca-menulis-berhitung", "iqra"]);
  const reguler = data.filter(({ slug }) => !bagianKhusus.has(slug));

  return (
    <>
      <section aria-labelledby="program-unggulan">
        <Heading id="program-unggulan" label="PENDIDIKAN DAN PENGEMBANGAN KARAKTER" title="Program Unggulan Madrasah">
          Mengintegrasikan pendidikan akademik, keislaman, dan pembentukan karakter peserta didik.
        </Heading>
        {tahfidz && (
          <Feature program={tahfidz} file="program-tahfidz.png" label="PROGRAM UTAMA" icon={BookOpen}>
            <ul className="program-checklist">
              {["Hafalan terstruktur", "Pembinaan melalui halaqah", "Evaluasi kemampuan hafalan"].map((teks) => (
                <li key={teks}><Check size={19} aria-hidden="true" /> {teks}</li>
              ))}
            </ul>
          </Feature>
        )}
      </section>

      {tahfidz && <section aria-labelledby="program-tahapan">
        <Heading id="program-tahapan" title="Perjalanan Menuju Wisuda Tahfidz" />
        <ol className="program-stages">
          {tahapan.map(([judul, Icon, deskripsi], indeks) => (
            <li key={judul} className="program-page-card">
              <div><span>{indeks + 1}</span><Icon size={24} aria-hidden="true" /></div>
              <h3>{judul}</h3>
              <p>{deskripsi}</p>
            </li>
          ))}
        </ol>
      </section>}

      {camp && <Feature program={camp} file="program-quran-camp.png" label="PENGUATAN KARAKTER QUR'ANI" icon={Tent} reverse />}

      <section aria-labelledby="program-lainnya">
        <Heading id="program-lainnya" title="Program Pendidikan Lainnya" />
        <KumpulanKartu program={program} konfigurasi={kartuKategori(reguler, "utama", lainnya)} className="program-page-grid" />
      </section>

      <PembelajaranDasar program={program} />

      <section aria-labelledby="program-ekstra">
        <Heading id="program-ekstra" label="PENGEMBANGAN MINAT DAN BAKAT" title="Ekstrakurikuler">
          Mengembangkan kreativitas, kedisiplinan, kemandirian, dan potensi peserta didik.
        </Heading>
        <div className="program-ekstra-heading"><h3>Ekstrakurikuler Wajib</h3></div>
        <KumpulanKartu program={program} konfigurasi={kartuKategori(data, "wajib", wajib)} className="program-page-grid" />
        <div className="program-ekstra-heading program-ekstra-pilihan">
          <h3>Ekstrakurikuler Pilihan</h3>
          <p>Pilihan kegiatan pengembangan bakat mulai kelas 3.</p>
        </div>
        <KumpulanKartu program={program} konfigurasi={kartuKategori(data, "pilihan", pilihan)} className="program-page-grid program-page-grid-pilihan" ringkas />
      </section>
    </>
  );
}

export default function Program() {
  const { slug } = useParams();
  const { data, loading, error, retry } = useApiData("/layanan/");
  const program = Array.isArray(data) ? data.find((item) => item.slug === slug) : undefined;
  usePageMetadata("program", program?.nama, program?.ringkasan || program?.deskripsi);

  useEffect(() => {
    if (!slug) {
      window.scrollTo({ top: 0, behavior: "instant" });
    } else if (data) {
      document.getElementById(slug)?.scrollIntoView({ behavior: "instant" });
    }
  }, [slug, data]);

  return (
    <div className="program-page">
      <section className="program-page-banner">
        <div className="container">
          <h1>Program Madrasah</h1>
          <p>Mengembangkan Potensi, Membangun Generasi Islami</p>
          <nav aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link><span aria-hidden="true">/</span><span aria-current="page">Program</span>
          </nav>
        </div>
      </section>

      <div className="program-page-background">
        <div className="container program-page-content">
          {loading && <p className="empty-state program-page-status" role="status">Memuat program...</p>}
          {error && (
            <div className="empty-state program-page-status" role="alert">
              <p>Gagal memuat program.</p>
              <button className="program-page-button" type="button" onClick={retry}>Coba Lagi</button>
            </div>
          )}
          {data?.length === 0 && <p className="empty-state program-page-status">Belum ada program yang dipublikasikan.</p>}
          {data?.length > 0 && <KontenProgram data={data} />}
          <section className="program-page-cta">
            <h2>Bersama Mewujudkan Generasi Idaman</h2>
            <p>Islami, Cerdas, dan Mandiri</p>
            <Link to="/kontak#spmb" className="program-page-button">
              Informasi Pendaftaran <ArrowRight size={18} aria-hidden="true" />
            </Link>
          </section>
        </div>
      </div>
    </div>
  );
}
