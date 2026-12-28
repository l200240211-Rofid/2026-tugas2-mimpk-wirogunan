
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  GraduationCap,
  Users,
  School,
  Contact,
} from "lucide-react";
import api from "../api";
import PrestasiSection from "../components/PrestasiSection";
import HeroSlider from "../components/HeroSlider";
import ContactMapSection from "../components/ContactMapSection";
import SelayangPandang from "../components/SelayangPandang";
import FasilitasSection from "../components/FasilitasSection";
import BeritaCard, { StatusBerita } from "../components/BeritaCard";
import useBerita from "../useBerita";
import AgendaHome from "../components/AgendaHome";
import ProgramHome from "../components/ProgramHome";

export default function Home() {
  const [profil, setProfil] = useState(null);
  const [layanan, setLayanan] = useState([]);
  const berita = useBerita("/berita/");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      api.get("/profil/"),
      api.get("/layanan/"),
    ])
      .then(([p, l]) => {
        setProfil(p.data);
        setLayanan(l.data);
      })
      .catch(() => {
        setError("Gagal mengambil data dari server.");
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="status">Memuat data sekolah...</div>;
  }

  if (error) {
    return (
      <div className="status">
        <p>{error}</p>
        <button
          className="btn-primary"
          onClick={() => window.location.reload()}
        >
          Coba Lagi
        </button>
      </div>
    );
  }

  const statistik = [
  {
    label: profil.statistik_1_label,
    nilai: profil.statistik_1_label === "Tahun Berdiri" ? profil.tahun_berdiri ?? profil.statistik_1_nilai : profil.statistik_1_nilai,
    Icon: School,
  },
  {
    label: profil.statistik_2_label,
    nilai: profil.statistik_2_nilai,
    Icon: Users,
  },
  {
    label: profil.statistik_3_label,
    nilai: profil.statistik_3_nilai,
    Icon: GraduationCap,
  },
  {
    label: profil.statistik_4_label,
    nilai: profil.statistik_4_nilai,
    Icon: Contact,
  },
];

return (
  <>

    {/* HERO DAN STATISTIK */}
    <HeroSlider statistik={statistik} profil={profil} />

    {/* SELAYANG PANDANG */}
      <div className="home-pattern home-pattern-white">
        <SelayangPandang profil={profil} />
      </div>
      {/* PROGRAM SEKOLAH */}
      <div className="home-pattern home-pattern-blue">
        <ProgramHome layanan={layanan} />

      <div className="home-pattern home-pattern-white">
        <FasilitasSection />
      </div>

      {/* BERITA */}
      <section className="section home-pattern home-pattern-blue news-home">
        <div className="container">
          <div className="section-heading berita-heading">
            <div>
              <span className="eyebrow">INFORMASI</span>
              <h2>Berita Terkini</h2>
              <p>Informasi dan kegiatan MIM PK Wirogunan.</p>
            </div>

          </div>

          {berita.loading && <StatusBerita>Memuat berita...</StatusBerita>}
          {berita.error && (
            <StatusBerita onRetry={berita.retry}>Gagal memuat berita.</StatusBerita>
          )}
          {berita.data?.results.length === 0 && (
            <StatusBerita>Belum ada berita yang dipublikasikan.</StatusBerita>
          )}
          {berita.data?.results.length > 0 && (
            <div className="card-grid news-grid">
              {berita.data.results.slice(0, 3).map((item) => (
                <BeritaCard key={item.id} berita={item} />
              ))}
            </div>
          )}

          <div className="section-bottom-button">
            <Link to="/berita" className="view-all-button">
              Lihat Semua Berita <ArrowRight size={18} aria-hidden="true" />
            </Link>
          </div>
        </div>
      </section>

      {/* PRESTASI */}
      <div className="home-pattern home-pattern-white">
        <PrestasiSection />
      </div>

      <AgendaHome />
      </div>
      {/* PETA & KONTAK */}
      <div className="home-pattern home-pattern-white">
        <ContactMapSection />
      </div>

    </>
  );
}
