import { MapPin, ShieldCheck } from "lucide-react";
import icons from "../contactBrandIcons";
import { getMediaSosial } from "../contactDetails";
import useApiData from "../useApiData";
import "./SiteHeader.css";
import { useProfilPublik } from "../profilPublik";

export default function Topbar() {
  const { data } = useApiData("/kontak/");
  const profil = useProfilPublik();

  return (
    <div className="topbar">
      <div className="container topbar-inner">
        <div className="topbar-location">
          <MapPin size={16} aria-hidden="true" />
          <span>{data?.lokasi_singkat || "Wirogunan, Kartasura, Sukoharjo"}</span>
        </div>

        <div className="topbar-actions">
          <ul className="topbar-socials" aria-label="Media sosial madrasah">
            {getMediaSosial(data).map(({ platform, url }) => (
              <li key={platform}>
                <a href={url} target="_blank" rel="noopener noreferrer" aria-label={platform} title={platform}>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <path d={icons[platform]} />
                  </svg>
                </a>
              </li>
            ))}
          </ul>
          <span className="topbar-accreditation">
            <ShieldCheck size={15} aria-hidden="true" />
            {profil?.akreditasi && profil?.bukti_akreditasi ? profil.akreditasi : "Akreditasi A"}
          </span>
        </div>
      </div>
    </div>
  );
}
