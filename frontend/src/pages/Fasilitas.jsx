import { useEffect, useState } from "react";
import { ArrowRight, BookOpen, Landmark, MapPin, Users } from "lucide-react";
import { Link } from "react-router-dom";
import { FasilitasCard } from "../components/FasilitasSection";
import GaleriFasilitas from "../components/GaleriFasilitas";
import { gedungMadrasah } from "../contactDetails";
import useApiData from "../useApiData";
import "./Fasilitas.css";

const kategori = [
  ["semua", "Semua"],
  ["gedung", "Gedung"],
  ["pembelajaran", "Pembelajaran"],
  ["keagamaan", "Keagamaan"],
  ["kegiatan", "Kegiatan"],
];

function Heading({ id, label, title, children }) {
  return (
    <header className="fasilitas-page-heading">
      <span className="eyebrow">{label}</span>
      <h2 id={id}>{title}</h2>
      {children && <p>{children}</p>}
    </header>
  );
}

function LingkunganMadrasah() {
  const sarana = [
    ["Sarana Pembelajaran", BookOpen],
    ["Sarana Keagamaan", Landmark],
    ["Pengembangan Siswa", Users],
  ];
  return (
    <section aria-labelledby="fasilitas-gedung">
      <Heading id="fasilitas-gedung" label="LINGKUNGAN MADRASAH" title="Dua Gedung, Satu Semangat Pendidikan" />
      <div className="fasilitas-page-gedung">
        {gedungMadrasah.map(({ nomor, nama, foto }) => {
          const judul = nama.replace("Gedung ", `Gedung ${nomor} `);
          return (
            <figure key={nomor}>
              <img src={import.meta.env.BASE_URL + foto} alt={judul} loading="lazy" />
              <figcaption>{judul}</figcaption>
            </figure>
          );
        })}
      </div>
      <p className="fasilitas-gedung-caption">Dua gedung madrasah yang berdekatan, dengan satu tujuan mewujudkan generasi Islami, cerdas, dan mandiri.</p>
      <ul className="fasilitas-page-sarana">
        {sarana.map(([label, Icon]) => (
          <li key={label}><span><Icon size={23} aria-hidden="true" /></span>{label}</li>
        ))}
      </ul>
    </section>
  );
}

function StatusFasilitas({ loading, error, retry, children }) {
  if (loading) return <p className="empty-state fasilitas-page-status" role="status">Memuat data...</p>;
  if (error) {
    return (
      <div className="empty-state fasilitas-page-status" role="alert">
        <p>Gagal memuat data.</p>
        <button className="fasilitas-page-button" type="button" onClick={retry}>Coba Lagi</button>
      </div>
    );
  }
  return children;
}

function KatalogFasilitas() {
  const [filter, setFilter] = useState("semua");
  const { data, error, loading, retry } = useApiData("/fasilitas/");
  const hasil = data?.filter((item) => filter === "semua" || item.kategori === filter) ?? [];

  return (
    <section aria-labelledby="fasilitas-katalog">
      <Heading id="fasilitas-katalog" label="JELAJAHI MADRASAH" title="Fasilitas Kami">
        Kenali berbagai fasilitas yang mendukung kegiatan pendidikan di madrasah.
      </Heading>
      <div className="fasilitas-page-filter" role="group" aria-label="Kategori fasilitas">
        {kategori.map(([nilai, nama]) => (
          <button key={nilai} type="button" aria-pressed={filter === nilai} onClick={() => setFilter(nilai)}>{nama}</button>
        ))}
      </div>
      <StatusFasilitas loading={loading} error={error} retry={retry}>
        {hasil.length ? (
          <>
            <div className="fasilitas-grid">
              {hasil.map((item) => <FasilitasCard key={item.id} item={item} katalog />)}
            </div>
            <p className="fasilitas-page-hint">Klik kartu untuk melihat penjelasan fasilitas.</p>
          </>
        ) : <p className="empty-state fasilitas-page-status" role="status">Belum ada fasilitas pada kategori ini.</p>}
      </StatusFasilitas>
    </section>
  );
}

function BagianGaleri() {
  const { data, error, loading, retry } = useApiData("/galeri-fasilitas/");
  return (
    <section className="fasilitas-galeri" aria-labelledby="fasilitas-galeri">
      <Heading id="fasilitas-galeri" label="GALERI MADRASAH" title="Lebih Dekat dengan Lingkungan Kami">
        Dokumentasi lingkungan dan kegiatan peserta didik MIM PK Wirogunan.
      </Heading>
      <StatusFasilitas loading={loading} error={error} retry={retry}>
        {data?.length ? <GaleriFasilitas foto={data} /> : <p className="empty-state fasilitas-page-status">Belum ada foto galeri.</p>}
      </StatusFasilitas>
    </section>
  );
}

export default function Fasilitas() {
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  return (
    <div className="fasilitas-page">
      <section className="fasilitas-page-banner">
        <div className="container">
          <h1>Fasilitas Madrasah</h1>
          <p>Lingkungan Nyaman, Mendukung Pendidikan Berkualitas.</p>
          <nav aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link><span aria-hidden="true">/</span><span aria-current="page">Fasilitas</span>
          </nav>
        </div>
      </section>
      <div className="fasilitas-page-background">
        <div className="container fasilitas-page-content">
          <Heading label="SARANA DAN PRASARANA" title="Lingkungan Belajar yang Mendukung Potensi Siswa">
            MIM PK Wirogunan menyediakan sarana pendidikan untuk mendukung kegiatan akademik, keagamaan, dan pengembangan karakter peserta didik.
          </Heading>
          <LingkunganMadrasah />
          <KatalogFasilitas />
          <BagianGaleri />
          <section className="fasilitas-page-cta">
            <MapPin size={27} aria-hidden="true" />
            <h2>Ingin Mengenal Madrasah Lebih Dekat?</h2>
            <p>Temukan lokasi dan informasi kontak MIM PK Wirogunan.</p>
            <Link className="fasilitas-page-button" to="/kontak#lokasi-madrasah">
              Kunjungi Madrasah <ArrowRight size={18} aria-hidden="true" />
            </Link>
          </section>
        </div>
      </div>
    </div>
  );
}
