import { useEffect, useState } from "react";
import { BriefcaseBusiness, GraduationCap, Search, Users } from "lucide-react";
import { Link } from "react-router-dom";
import PersonelCard from "../components/PersonelCard";
import PersonelPhoto from "../components/PersonelPhoto";
import useApiData from "../useApiData";
import "./GuruKaryawan.css";

const filters = [
  ["semua", "Semua"],
  ["guru", "Guru"],
  ["karyawan", "Karyawan"],
  ["pimpinan", "Pimpinan"],
];

function KepalaMadrasah({ personel }) {
  return (
    <article className="personel-kepala">
      <PersonelPhoto foto={personel.foto} />
      <div>
        <span>KEPALA MADRASAH</span>
        <h2>{personel.nama}{personel.gelar ? ", " + personel.gelar : ""}</h2>
        <p>{personel.jabatan}</p>
        <p className="personel-slogan">Islami, Cerdas, dan Mandiri.</p>
      </div>
    </article>
  );
}

function StatistikPersonel({ guru, karyawan, kepala }) {
  const statistik = [
    { label: "Guru", nilai: guru, Icon: GraduationCap, warna: "biru" },
    { label: "Karyawan", nilai: karyawan, Icon: BriefcaseBusiness, warna: "hijau" },
    { label: "Total Personel", nilai: guru + karyawan + kepala, Icon: Users, warna: "kuning" },
  ];

  return (
    <section className="personel-statistik" aria-label="Statistik personel aktif">
      <dl>
        {statistik.map(({ label, nilai, Icon, warna }) => (
          <div key={label} data-warna={warna}>
            <Icon size={24} aria-hidden="true" />
            <dt>{label}</dt>
            <dd>{nilai}</dd>
          </div>
        ))}
      </dl>
      {kepala > 0 && <p>Total personel termasuk {kepala} Kepala Madrasah.</p>}
    </section>
  );
}

function KelompokPersonel({ judul, daftar, karyawan = false }) {
  if (!daftar.length) return null;
  return (
    <section className="personel-kelompok" aria-label={judul}>
      <h2>{judul}</h2>
      <div className={karyawan ? "personel-grid personel-grid-karyawan" : "personel-grid"}>
        {daftar.map((personel) => <PersonelCard key={personel.id} personel={personel} />)}
      </div>
    </section>
  );
}

function DirektoriPersonel({ data }) {
  const [kataKunci, setKataKunci] = useState("");
  const [filter, setFilter] = useState("semua");
  const kepala = data.find((orang) => orang.kepala_madrasah);
  const staf = data.filter((orang) => !orang.kepala_madrasah);
  const cari = kataKunci.trim().toLocaleLowerCase("id-ID");
  const hasil = staf.filter((orang) => {
    const cocokFilter = filter === "semua" || (filter === "pimpinan" ? orang.pimpinan : orang.kategori === filter);
    const teks = `${orang.nama} ${orang.jabatan}`.toLocaleLowerCase("id-ID");
    return cocokFilter && teks.includes(cari);
  });
  const guru = hasil.filter((orang) => orang.kategori === "guru");
  const karyawan = hasil.filter((orang) => orang.kategori === "karyawan");

  return (
    <>
      {kepala && <KepalaMadrasah personel={kepala} />}
      <StatistikPersonel
        guru={staf.filter((orang) => orang.kategori === "guru").length}
        karyawan={staf.filter((orang) => orang.kategori === "karyawan").length}
        kepala={kepala ? 1 : 0}
      />
      <div className="personel-controls" role="search" aria-label="Cari dan filter personel">
        <label className="personel-search">
          <Search size={19} aria-hidden="true" />
          <input
            type="search"
            aria-label="Cari nama guru atau jabatan"
            placeholder="Cari nama guru atau jabatan..."
            value={kataKunci}
            onChange={(event) => setKataKunci(event.target.value)}
          />
        </label>
        <div className="personel-filters" role="group" aria-label="Kategori personel">
          {filters.map(([nilai, label]) => (
            <button
              key={nilai}
              type="button"
              aria-pressed={filter === nilai}
              onClick={() => setFilter(nilai)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>
      {hasil.length === 0 && (
        <p className="empty-state personel-status" role="status">Tidak ada personel yang cocok dengan pencarian dan filter.</p>
      )}
      <KelompokPersonel judul="Guru Madrasah" daftar={guru} />
      <KelompokPersonel judul="Karyawan Madrasah" daftar={karyawan} karyawan />
    </>
  );
}

export default function GuruKaryawan() {
  const { data, loading, error, retry } = useApiData("/pengurus/?direktori=1");

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  return (
    <div className="profil-page personel-page">
      <section className="profil-banner personel-banner">
        <div className="container">
          <h1>Guru &amp; Karyawan</h1>
          <p>Tenaga Pendidik dan Kependidikan MIM PK Wirogunan.</p>
          <nav className="profil-breadcrumb" aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link> <span aria-hidden="true">/</span>{" "}
            <Link to="/profil">Profil</Link> <span aria-hidden="true">/</span>{" "}
            <span aria-current="page">Guru &amp; Karyawan</span>
          </nav>
        </div>
      </section>

      <div className="personel-background">
        <div className="container section">
          <header className="profil-heading personel-heading">
            <span>TENAGA PENDIDIK DAN KEPENDIDIKAN</span>
            <h2>Guru &amp; Karyawan MIM PK Wirogunan</h2>
            <p>Bersama mendidik, membimbing, dan melayani dengan amanah untuk mewujudkan generasi Islami, cerdas, dan mandiri.</p>
          </header>
          {loading && <p className="empty-state personel-status" role="status">Memuat personel...</p>}
          {error && (
            <div className="empty-state personel-status" role="alert">
              <p>Gagal memuat personel.</p>
              <button className="personel-retry" type="button" onClick={retry}>Coba Lagi</button>
            </div>
          )}
          {data && <DirektoriPersonel data={data} />}
        </div>
      </div>
    </div>
  );
}
