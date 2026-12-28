import { gambarBawaan } from "../gambarCMS";
import { useEffect } from "react";
import { Info, MapPin } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import ContactForm from "../components/ContactForm";
import ContactBrandCard from "../components/ContactBrandCard";
import ContactBrochure from "../components/ContactBrochure";
import { ContactHeading, ContactInfo, ContactMap, ContactTitle } from "../components/ContactParts";
import { gedungMadrasah, getMediaSosial, kontakMadrasah, petaKontak, petaDariTautan, petunjukArah, whatsappUrl } from "../contactDetails";
import useApiData from "../useApiData";
import "./Kontak.css";

function InformasiKontak({ data, tahun }) {
  return (
    <div className="kontak-card">
      <ContactTitle icon={Info}>Informasi Kontak</ContactTitle>
      <ContactInfo data={data} />

      <div className="kontak-spmb" id="informasi-spmb" tabIndex={-1}>
        <h4>Informasi SPMB</h4>
        <p className="kontak-spmb-year">Tahun Ajaran {tahun}</p>
        <div className="kontak-wa-list">
          {[1, 2].map((urutan) => {
            const nama = "Petugas SPMB " + urutan;
            const telepon = data?.["whatsapp_spmb_" + urutan] || "";
            return (
              <ContactBrandCard
                key={nama}
                platform="WhatsApp"
                title={data?.[`petugas_spmb_${urutan}`] || nama}
                subtitle={telepon}
                url={whatsappUrl(telepon)}
                color="#008D39"
                spmb
              />
            );
          })}
        </div>
      </div>
    </div>
  );
}

function MediaSosial({ data }) {
  return (
    <section className="kontak-section" aria-labelledby="kontak-media-heading">
      <ContactHeading id="kontak-media-heading" label="TETAP TERHUBUNG" title="Media Sosial Kami">
        Ikuti kegiatan dan informasi terbaru madrasah.
      </ContactHeading>
      <div className="kontak-social-grid">
        {getMediaSosial(data).filter(({ platform }) => platform !== "WhatsApp").map(({ platform, akun, url, warna }) => (
          <ContactBrandCard
            key={platform}
            platform={platform}
            title={platform}
            subtitle={akun}
            url={url}
            color={warna}
          />
        ))}
      </div>
    </section>
  );
}

function LokasiMadrasah({ data }) {
  return (
    <section className="kontak-section kontak-lokasi" id="lokasi-madrasah" tabIndex={-1} aria-labelledby="kontak-lokasi-heading">
      <ContactHeading id="kontak-lokasi-heading" label="LOKASI MADRASAH" title="Temukan Kami">
        Dua gedung, satu semangat pendidikan.
      </ContactHeading>
      <ContactMap src={petaDariTautan(data?.peta_putra || data?.peta_putri, petaKontak)} title="Peta kawasan Gedung Putra dan Gedung Putri MIM PK Wirogunan" />
      <div className="kontak-columns kontak-gedung-grid">
        {gedungMadrasah.map(({ nomor, nama, foto, koordinat }) => {
          const field = nomor === "I" ? "foto_putra" : "foto_putri";
          const src = data?.[field] || gambarBawaan(data, field, foto);
          return (
          <article key={nomor} className="kontak-card kontak-gedung">
            <div className="kontak-gedung-foto">
              {src && <img src={src} alt={nama + " MIM PK Wirogunan"} loading="lazy" />}
            </div>
            <div className="kontak-gedung-detail">
              <h3>{nama.replace("Gedung", `Gedung ${nomor}`)}</h3>
              <a
                className="kontak-button"
                href={data?.[nomor === "I" ? "peta_putra" : "peta_putri"] || petunjukArah(koordinat)}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`Buka Lokasi ${nama}`}
              >
                <MapPin size={17} aria-hidden="true" /> Buka Lokasi
              </a>
            </div>
          </article>
          );
        })}
      </div>
    </section>
  );
}

export default function Kontak() {
  const { hash, key } = useLocation();
  const { data } = useApiData("/kontak/");
  const tahun = data?.tahun_spmb || kontakMadrasah.tahunSpmb;

  useEffect(() => {
    if (["#spmb", "#informasi-spmb", "#lokasi-madrasah"].includes(hash)) {
      const tujuan = document.getElementById(hash.slice(1));
      tujuan?.scrollIntoView({ behavior: "instant" });
      tujuan?.focus({ preventScroll: true });
      return;
    }
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [hash, key]);

  return (
    <div className="kontak-page">
      <section className="kontak-banner">
        <div className="container">
          <h1>Hubungi Kami</h1>
          <p>Terhubung Lebih Dekat dengan MIM PK Wirogunan.</p>
          <nav aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link>
            <span aria-hidden="true">/</span>
            <span aria-current="page">Kontak</span>
          </nav>
        </div>
      </section>

      <div className="kontak-background">
        <div className="container kontak-content">
          <section className="kontak-section" aria-labelledby="kontak-madrasah-heading">
            <ContactHeading id="kontak-madrasah-heading" label="KONTAK MADRASAH" title="Kami Siap Membantu">
              Hubungi kami untuk informasi pendidikan dan penerimaan murid baru.
            </ContactHeading>
            <div className="kontak-columns kontak-utama">
              <ContactForm />
              <InformasiKontak data={data} tahun={tahun} />
            </div>
          </section>
          <ContactBrochure data={data} tahun={tahun} />
          <MediaSosial data={data} />
          <LokasiMadrasah data={data} />
        </div>
      </div>
    </div>
  );
}
