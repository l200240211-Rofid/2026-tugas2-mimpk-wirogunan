import { Link } from "react-router-dom";
import StrukturOrganisasi from "../components/StrukturOrganisasi";

export default function Struktur() {
  return (
    <div className="profil-page">

      <section className="profil-banner">
        <div className="container">
          <h1>Struktur Organisasi</h1>
          <p>MIM PK Wirogunan</p>

          <div className="profil-breadcrumb">
            <Link to="/">Beranda</Link>
            <span> / </span>
            <Link to="/profil">Profil</Link>
            <span> / </span>
            <span>Struktur Organisasi</span>
          </div>
        </div>
      </section>

      <div className="profil-background">
        <section className="container profil-section">

          <div className="profil-heading">
            <span>KELEMBAGAAN</span>
            <h2>Struktur Organisasi MIM PK Wirogunan</h2>
          </div>

          <StrukturOrganisasi />

        </section>
      </div>

    </div>
  );
}