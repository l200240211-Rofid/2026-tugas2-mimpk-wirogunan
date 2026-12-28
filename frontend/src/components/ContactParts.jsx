import { Clock3, Mail, MapPin } from "lucide-react";
import { kontakMadrasah } from "../contactDetails";

export function ContactHeading({ id, label, title, children }) {
  return (
    <header className="kontak-heading">
      <span className="eyebrow">{label}</span>
      <h2 id={id}>{title}</h2>
      {children && <p>{children}</p>}
    </header>
  );
}

export function ContactTitle({ icon: Icon, children }) {
  return (
    <h3 className="kontak-card-title">
      <span className="kontak-icon"><Icon size={22} aria-hidden="true" /></span>
      {children}
    </h3>
  );
}

function ContactItem({ icon: Icon, label, children }) {
  return (
    <div className="kontak-info-item">
      <span className="kontak-icon"><Icon size={20} aria-hidden="true" /></span>
      <div>
        <dt>{label}</dt>
        <dd>{children}</dd>
      </div>
    </div>
  );
}

export function ContactInfo({ includeAddress = false, data }) {
  const email = data?.email || kontakMadrasah.email;
  const jamLayanan = data?.jam_layanan || (includeAddress
    ? `${kontakMadrasah.hariLayanan}, ${kontakMadrasah.jamLayanan}`
    : "Senin–Kamis, 07.00–15.00 WIB");
  const [hari, ...jam] = jamLayanan.split(/,\s*|\r?\n/);

  return (
    <dl className="kontak-info-list">
      {includeAddress && (
        <ContactItem icon={MapPin} label="Alamat">
          {data?.alamat || kontakMadrasah.alamat}
        </ContactItem>
      )}
      <ContactItem icon={Mail} label="Email Madrasah">
        <a href={`mailto:${email}`}>{email}</a>
      </ContactItem>
      <ContactItem icon={Clock3} label="Jam Operasional">
        {hari}
        {jam.length > 0 && (
          <>
            {includeAddress ? ", " : <br />}
            {jam.join(", ")}
          </>
        )}
      </ContactItem>
    </dl>
  );
}

export function ContactMap({ src, title }) {
  return (
    <div className="kontak-map">
      <iframe
        title={title}
        src={src}
        loading="lazy"
        allowFullScreen
        referrerPolicy="strict-origin-when-cross-origin"
      />
    </div>
  );
}
