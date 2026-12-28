import { useState } from "react";
import { UserRound } from "lucide-react";
import "./PersonelPhoto.css";

function fotoCms(value) {
  if (typeof value !== "string" || !URL.canParse(value, "http://localhost")) return null;
  const { protocol, pathname } = new URL(value, "http://localhost");
  return (protocol === "http:" || protocol === "https:") && pathname.startsWith("/media/potret-cms/")
    ? value
    : null;
}

export default function PersonelPhoto({ foto, className = "personel-photo" }) {
  const [fotoGagal, setFotoGagal] = useState(null);
  const sumber = fotoCms(foto);
  return (
    <div className={className + " personel-portrait"}>
      {sumber && sumber !== fotoGagal ? (
        <img src={sumber} alt="" loading="lazy" onError={() => setFotoGagal(sumber)} />
      ) : (
        <div className="personel-portrait-placeholder">
          <UserRound aria-hidden="true" />
          <span>Foto belum tersedia</span>
        </div>
      )}
    </div>
  );
}
