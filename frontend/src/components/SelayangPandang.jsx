import { gambarBawaan } from "../gambarCMS";

import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";

export default function SelayangPandang({ profil }) {
  const foto = profil.foto_selayang || gambarBawaan(profil, "foto_selayang", profil.selayang_foto);
  return (
    <section className="selayang-section">
      <div className="container selayang-grid">

        <div className="selayang-content">
          <span className="selayang-label">
            Mengenal MIM PK Wirogunan
          </span>

          <h2>{profil.selayang_nama}</h2>

          <p>{profil.selayang_deskripsi}</p>

          <Link
            to="/profil"
            className="selayang-button"
          >
            Pelajari Selengkapnya
            <ArrowRight size={18} aria-hidden="true" />
          </Link>
        </div>

        <div className="selayang-image">
          {foto && <img src={foto} alt="Gedung MIM PK Wirogunan" loading="lazy" />}
        </div>

      </div>
    </section>
  );
}
