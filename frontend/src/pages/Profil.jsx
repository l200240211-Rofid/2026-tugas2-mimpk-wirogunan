import { gambarBawaan } from "../gambarCMS";
import { Link } from "react-router-dom";
import StrukturOrganisasi from "../components/StrukturOrganisasi";
import { useProfilPublik } from "../profilPublik";

export default function Profil() {
  const profil = useProfilPublik();
  const foto = profil?.gambar_utama || gambarBawaan(profil, "gambar_utama", "gedung-profil.png");
  return (
    <div className="profil-page">

      <section className="profil-banner">
        <div className="container">
          <h1>Profil Madrasah</h1>
          <p>{profil?.tagline || "Islami, Cerdas, dan Mandiri"}</p>

          <div className="profil-breadcrumb">
            <Link to="/">Beranda</Link>
            <span> / </span>
            <span>Profil</span>
          </div>
        </div>
      </section>

      <div className="profil-background">

        <section className="container profil-section">
        <div className="profil-heading">
            <span>MENGENAL MADRASAH</span>
            <h2>Sejarah {profil?.nama_singkat || "MIM PK Wirogunan"}</h2>
        </div>

        <div className="profil-sejarah-grid">
            <div className="profil-sejarah-foto">
            {foto && <img src={foto} alt="Gedung MIM PK Wirogunan" className="profil-sejarah-image" />}
            </div>

            <div className="profil-sejarah-text">
            {profil?.tentang && <p>{profil.tentang}</p>}
            {profil?.sejarah ? profil.sejarah.split(/\n+/).filter(Boolean).map((paragraf, i) => <p key={i}>{paragraf}</p>) : <>
            <p>
                MI Muhammadiyah Program Khusus Wirogunan
                (MIM PK Wirogunan) didirikan pada tahun {profil?.tahun_berdiri || 2015}
                atas inisiatif Pimpinan Ranting Muhammadiyah
                melalui musyawarah untuk mendirikan lembaga
                pendidikan bagi masyarakat Wirogunan.
            </p>

            <p>
                Pendirian madrasah dilatarbelakangi oleh
                kebutuhan masyarakat terhadap pendidikan
                yang tidak hanya mengutamakan ilmu pengetahuan,
                tetapi juga pendidikan agama Islam.
            </p>

            <p>
                Berawal dari tanah yang diwakafkan dan dua
                ruang kelas, MIM PK Wirogunan terus berkembang
                dengan tujuan mewujudkan generasi yang Islami,
                cerdas, dan mandiri.
            </p>
            </>}
            </div>
        </div>
        </section>

        <section className="container profil-section">
        <div className="profil-heading">
            <span>ARAH DAN TUJUAN</span>
            <h2>Visi dan Misi</h2>
        </div>

        <div className="profil-visi-misi">

            {/* Visi Madrasah */}
            <div className="profil-visi-card">
            <h3>VISI MADRASAH</h3>

            {profil?.visi ? <p style={{ whiteSpace: "pre-line" }}>{profil.visi}</p> : <p>
                Terwujudnya generasi idaman yaitu
                <br />
                Islami, cerdas, mandiri.
            </p>}
            </div>

            {/* Misi Madrasah */}
            <div className="profil-misi-card">
            <h3>MISI MADRASAH</h3>

            {profil?.misi ? <ul>{profil.misi.split(/\n+/).filter(Boolean).map((teks, i) => <li key={i}>{teks}</li>)}</ul> : <ul>
                <li>
                Menyiapkan generasi mandiri yang unggul
                di bidang dunia dan agama.
                </li>

                <li>
                Mewujudkan sumber daya manusia yang
                berprestasi sesuai dengan perkembangan zaman.
                </li>

                <li>
                Menumbuhkan penghayatan dan pemahaman
                ajaran agama yang sesuai dengan Al-Qur'an
                dan Sunnah sehingga terbentuk iman
                dan akhlak yang mulia.
                </li>

                <li>
                Menciptakan sekolah yang bersih,
                rapi, dan Islami.
                </li>
            </ul>}
            </div>

        </div>
        </section>

        <section className="container profil-section">
        <div className="profil-heading">
            <span>KELEMBAGAAN</span>
            <h2>Struktur Organisasi</h2>
        </div>

        <StrukturOrganisasi ringkas />

        </section>

      </div>
    </div>
  );
}