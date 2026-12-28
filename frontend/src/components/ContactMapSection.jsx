import { ArrowRight, School } from "lucide-react";
import { Link } from "react-router-dom";
import { kontakMadrasah, petaBeranda, petaDariTautan } from "../contactDetails";
import { useProfilPublik } from "../profilPublik";
import { ContactHeading, ContactInfo, ContactMap, ContactTitle } from "./ContactParts";
import "../pages/Kontak.css";

export default function ContactMapSection() {
  const profil = useProfilPublik();
  return (
    <section className="section kontak-home" aria-labelledby="kontak-beranda-heading">
      <div className="container">
        <ContactHeading id="kontak-beranda-heading" label="LOKASI &amp; KONTAK" title="Temukan Kami">
          Kunjungi dan kenali MIM PK Wirogunan lebih dekat.
        </ContactHeading>
        <div className="kontak-columns">
          <div className="kontak-card kontak-home-info">
            <ContactTitle icon={School}>{profil?.nama_singkat || kontakMadrasah.nama}</ContactTitle>
            <ContactInfo includeAddress data={profil} />
            <Link to="/kontak" className="kontak-button">
              Hubungi Kami <ArrowRight size={17} aria-hidden="true" />
            </Link>
          </div>
          <ContactMap src={petaDariTautan(profil?.peta_putri, petaBeranda)} title="Peta MIM PK Wirogunan" />
        </div>
      </div>
    </section>
  );
}
