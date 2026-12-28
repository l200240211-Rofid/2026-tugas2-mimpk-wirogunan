
import { Link, useSearchParams } from "react-router-dom";
import { ArrowRight, Search } from "lucide-react";
import { PrestasiFeedback, PrestasiGrid } from "./PrestasiCard";
import useApiData from "../useApiData";

export default function PrestasiSection({ tampilSemua = false }) {
  const [params, setParams] = useSearchParams();
  const { data, loading, error, retry } = useApiData("/prestasi/");
  const prestasi = Array.isArray(data) ? data : data?.results || [];
  const kataKunci = tampilSemua ? params.get("q") || "" : "";
  const tahun = tampilSemua ? params.get("tahun") || "" : "";
  const kategori = tampilSemua ? params.get("kategori") || "" : "";
  const opsiTahun = [...new Set(prestasi.map((item) => item.tanggal?.slice(0, 4)).filter(Boolean))];
  const kata = kataKunci.trim().toLocaleLowerCase("id-ID").split(/\s+/).filter(Boolean);
  const hasil = tampilSemua ? prestasi.filter((item) => {
    const isi = [item.judul, item.peringkat, item.tingkat, item.deskripsi].join(" ").toLocaleLowerCase("id-ID");
    return (!tahun || item.tanggal?.startsWith(tahun + "-"))
      && (!kategori || item.kategori === kategori)
      && kata.every((istilah) => isi.includes(istilah));
  }) : prestasi.slice(0, 3);

  function ubahFilter(nama, nilai) {
    setParams((sebelumnya) => {
      const berikutnya = new URLSearchParams(sebelumnya);
      if (nilai) berikutnya.set(nama, nilai);
      else berikutnya.delete(nama);
      return berikutnya;
    }, { replace: true });
  }

  return (
    <section
      className={tampilSemua ? "prestasi-section prestasi-archive" : "prestasi-section"}
      id="prestasi"
      aria-label={tampilSemua ? "Daftar Prestasi" : undefined}
      aria-labelledby={tampilSemua ? undefined : "prestasi-heading"}
    >
      <div className="container">
        {!tampilSemua && (
          <div className="prestasi-heading">
            <h2 id="prestasi-heading">Prestasi Madrasah</h2>
          </div>
        )}

        {tampilSemua && (
          <div className="prestasi-filters" role="search" aria-label="Pencarian dan filter prestasi">
            <label>
              Cari prestasi
              <span className="prestasi-search">
                <Search size={18} aria-hidden="true" />
                <input
                  type="search"
                  placeholder="Nama lomba atau peserta"
                  value={kataKunci}
                  onChange={(event) => ubahFilter("q", event.target.value)}
                />
              </span>
            </label>
            <label>
              Tahun
              <select value={tahun} onChange={(event) => ubahFilter("tahun", event.target.value)}>
                <option value="">Semua Tahun</option>
                {opsiTahun.map((opsi) => <option key={opsi}>{opsi}</option>)}
              </select>
            </label>
            <label>
              Kategori
              <select value={kategori} onChange={(event) => ubahFilter("kategori", event.target.value)}>
                <option value="">Semua Kategori</option>
                <option value="akademik">Akademik</option>
                <option value="nonakademik">Nonakademik</option>
              </select>
            </label>
          </div>
        )}

        {loading && <PrestasiFeedback>Memuat prestasi...</PrestasiFeedback>}
        {error && <PrestasiFeedback onRetry={retry}>Gagal memuat prestasi.</PrestasiFeedback>}
        {data && hasil.length === 0 && (
          <PrestasiFeedback>
            {prestasi.length ? "Tidak ada prestasi yang sesuai dengan pencarian dan filter." : "Belum ada prestasi yang dipublikasikan."}
          </PrestasiFeedback>
        )}
        {hasil.length > 0 && (
          <PrestasiGrid
            data={hasil}
            search={tampilSemua ? params.toString() : ""}
            tampilkanDeskripsi={tampilSemua}
          />
        )}

        {!tampilSemua && (
          <div className="section-bottom-button">
            <Link to="/prestasi" className="view-all-button">
              Lihat Semua Prestasi <ArrowRight size={18} aria-hidden="true" />
            </Link>
          </div>
        )}
      </div>
    </section>
  );
}
