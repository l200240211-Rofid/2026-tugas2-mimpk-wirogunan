import { ArrowUpRight } from "lucide-react";
import icons from "../contactBrandIcons";

export default function ContactBrandCard({ platform, title, subtitle, url, color, spmb = false }) {
  const className = spmb ? "kontak-brand-card kontak-wa-card" : "kontak-brand-card kontak-social-card";
  const style = { "--kontak-brand": color };
  const body = (
    <>
      <span className="kontak-brand-icon">
        <svg viewBox="0 0 24 24" width="25" height="25" fill="currentColor" aria-hidden="true">
          <path d={icons[platform]} />
        </svg>
      </span>
      <span className="kontak-brand-label">
        <strong>{title}</strong>
        <span>{subtitle}</span>
        {!url && <small>Nomor belum tersedia</small>}
      </span>
      <ArrowUpRight size={19} className="kontak-brand-external" aria-hidden="true" />
    </>
  );

  return url ? (
    <a className={className} style={style} href={url} target="_blank" rel="noopener noreferrer">
      {body}
    </a>
  ) : (
    <div className={className} style={style} aria-disabled="true">{body}</div>
  );
}
