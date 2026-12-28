import { gambarBawaan } from "../gambarCMS";
import { Link } from "react-router-dom";
import { ArrowRight, Clock, LockKeyhole, Mail, MapPin } from "lucide-react";
import { gedungMadrasah, kontakMadrasah, getMediaSosial } from "../contactDetails";
import { useProfilPublik } from "../profilPublik";
import icons from "../contactBrandIcons";
import useApiData from "../useApiData";
import "./Footer.css";

const navigasi = [
  ["Profil Madrasah", "/profil"],
  ["Program Madrasah", "/layanan"],
  ["Fasilitas", "/fasilitas"],
  ["Berita", "/berita"],
  ["Prestasi", "/prestasi"],
  ["Agenda", "/agenda"],
  ["Kontak", "/kontak"],
];

const tautanResmi = [
  ["PDM Kabupaten Sukoharjo", "https://pdmsukoharjo.or.id/"],
  ["Pimpinan Pusat Muhammadiyah", "https://muhammadiyah.or.id/"],
  ["Kementerian Agama RI", "https://kemenag.go.id/"],
];

const peta = `https://www.google.com/maps/search/?api=1&query=${gedungMadrasah[1].koordinat.join(",")}`;

export default function Footer() {
  const { data } = useApiData("/tautan/");
  const profil = useProfilPublik();
  const tautan = Array.isArray(data) ? data : tautanResmi.map(([nama, url]) => ({ nama, url }));
  const sosial = getMediaSosial(profil).filter(({ platform, url }) => platform !== "WhatsApp" && url);
  const namaMadrasah = profil?.nama_singkat || kontakMadrasah.nama;
  const email = profil?.email || kontakMadrasah.email;
  const alamat = profil?.alamat || kontakMadrasah.alamat;
  const [hari, jam] = (profil?.jam_layanan || `${kontakMadrasah.hariLayanan}, ${kontakMadrasah.jamLayanan}`).split(/,\s*|\r?\n/, 2);

  const logo = profil?.logo || gambarBawaan(profil, "logo", "logo hijau.png");
  return (
    <footer className="footer">
      <div className="container footer-grid">
        <div>
          <div className="footer-brand">
            {logo && <img src={logo} alt="" width="48" height="48" loading="lazy" />}
            <div>
              <h3>{namaMadrasah}</h3>
              <span>MI Muhammadiyah Program Khusus</span>
            </div>
          </div>
          <p>{profil?.deskripsi_footer || "Madrasah yang berkomitmen mewujudkan generasi Islami, cerdas, dan mandiri melalui pendidikan akademik, keislaman, dan pembentukan karakter."}</p>
          <ul className="footer-social" aria-label="Media sosial madrasah">
            {sosial.map(({ platform, url }) => (
              <li key={platform}>
                <a href={url} target="_blank" rel="noopener noreferrer" aria-label={platform}>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <path d={icons[platform]} />
                  </svg>
                </a>
              </li>
            ))}
          </ul>
        </div>

        <nav aria-label="Navigasi footer">
          <h3>Navigasi</h3>
          <ul className="footer-links">
            {navigasi.map(([nama, path]) => <li key={path}><Link to={path}>{nama}</Link></li>)}
          </ul>
        </nav>

        <div>
          <h3>Hubungi Kami</h3>
          <ul className="footer-contact">
            <li>
              <MapPin size={18} aria-hidden="true" />
              <a href={profil?.peta_putri || peta} target="_blank" rel="noopener noreferrer">{alamat}</a>
            </li>
            <li>
              <Mail size={18} aria-hidden="true" />
              <a href={`mailto:${email}`}>{email}</a>
            </li>
            <li>
              <Clock size={18} aria-hidden="true" />
              <span>{hari.replace(" - ", " – ")}{jam && <><br />{jam.replace(" - ", " – ")}.</>}</span>
            </li>
          </ul>
        </div>

        <div>
          <h3>Tautan Terkait</h3>
          <ul className="footer-links">
            {tautan.map(({ id, nama, url }) => (
              <li key={id || url}><a href={url} target="_blank" rel="noopener noreferrer">{nama}</a></li>
            ))}
          </ul>
          <Link className="footer-spmb" to="/kontak#informasi-spmb">
            Informasi SPMB <ArrowRight size={17} aria-hidden="true" />
          </Link>
        </div>
      </div>

      <div className="footer-bottom">
        <div className="container">
          <p>{profil?.copyright_footer || `© ${new Date().getFullYear()} ${namaMadrasah}. Proyek Tugas Pemrograman Web berbasis Framework.`}</p>
          <small>Website ini dikembangkan untuk keperluan akademik dan bukan website resmi madrasah.</small>
          {profil?.disclaimer_tambahan && <p>{profil.disclaimer_tambahan}</p>}
          <div>
            <Link to="/masuk" className="footer-login">
              <LockKeyhole size={14} aria-hidden="true" />
              Login Admin
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
