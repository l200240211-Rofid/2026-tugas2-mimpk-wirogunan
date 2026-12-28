import PersonelPhoto from "./PersonelPhoto";

export default function PersonelCard({ personel }) {
  return (
    <article className="personel-card" data-kategori={personel.kategori}>
      <PersonelPhoto foto={personel.foto} />
      <div className="personel-card-info">
        <span className="personel-role">{personel.jabatan}</span>
        <h3>{personel.nama}{personel.gelar ? ", " + personel.gelar : ""}</h3>
        <p>{personel.kategori === "guru" ? "Guru" : "Karyawan"}</p>
      </div>
    </article>
  );
}
