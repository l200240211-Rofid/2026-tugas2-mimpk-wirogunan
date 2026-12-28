import { Link } from "react-router-dom";
import PersonelPhoto from "../components/PersonelPhoto";
import { useProfilPublik } from "../profilPublik";
import useApiData from "../useApiData";

function TeksSambutan({ teks }) {
  const paragraf = teks?.split(/\n+/).map((baris) => baris.trim()).filter(Boolean) || [];
  return paragraf.length ? paragraf.map((baris, index) => (
    <p key={index} className={/^(Assalamu|Wassalamu)/.test(baris) ? "sambutan-salam" : undefined}>{baris}</p>
  )) : <p>Sambutan belum tersedia.</p>;
}

export default function Sambutan() {
  const profil = useProfilPublik();
  const { data } = useApiData("/pengurus/?direktori=1");
  const kepala = data?.find((item) => item.kepala_madrasah);
  const namaKepala = kepala?.nama || "Kepala Madrasah";
  const namaPrm = profil?.nama_ketua_prm || "Ketua PRM";
  return (
    <div className="profil-page">

      {/* Banner */}
      <section className="profil-banner">
        <div className="container">
          <h1>Sambutan</h1>
          <p>MIM PK Wirogunan</p>

          <div className="profil-breadcrumb">
            <Link to="/">Beranda</Link>
            <span> / </span>
            <Link to="/profil">Profil</Link>
            <span> / </span>
            <span>Sambutan</span>
          </div>
        </div>
      </section>

      <div className="profil-background">

        {/* SAMBUTAN KEPALA MADRASAH */}

        <section className="container profil-section">

          <div className="profil-heading">
            <span>SAPA KEPALA MADRASAH</span>
            <h2>Sambutan Kepala Madrasah</h2>
          </div>

          <div className="sambutan-grid">

            <div className="sambutan-foto-card">
              <PersonelPhoto foto={kepala?.foto} className="sambutan-foto" />

              <div className="sambutan-identitas">
                <h3>{namaKepala}{kepala?.gelar ? ", " + kepala.gelar : ""}</h3>
                <p>{kepala?.jabatan || "Kepala Madrasah"}</p>
              </div>
            </div>

            <div className="sambutan-text">
              <TeksSambutan teks={profil?.sambutan_kepala} />
            </div>

          </div>
        </section>

        {/* SAMBUTAN KETUA PRM */}

        <section className="container profil-section">

          <div className="profil-heading">
            <span>SAPA KETUA PRM</span>
            <h2>Sambutan Ketua PRM Wirogunan</h2>
          </div>

          <div className="sambutan-grid">

            <div className="sambutan-foto-card">
              <PersonelPhoto foto={profil?.foto_ketua_prm} className="sambutan-foto" />

              <div className="sambutan-identitas">
                <h3>{namaPrm}</h3>
                <p>Ketua PRM Wirogunan</p>
              </div>
            </div>

            <div className="sambutan-text">
              <TeksSambutan teks={profil?.sambutan_prm} />
            </div>

          </div>
        </section>

      </div>
    </div>
  );
}
