import { useEffect } from "react";
import { ArrowLeft, ArrowUpRight, ChevronRight } from "lucide-react";
import { Link, useLocation, useParams } from "react-router-dom";
import {
  PrestasiFeedback,
  PrestasiGrid,
  PrestasiPeringkat,
  PrestasiPoster,
  PrestasiTanggal,
} from "../components/PrestasiCard";
import useApiData from "../useApiData";
import usePageMetadata from "../usePageMetadata";
import "./Prestasi.css";

function PrestasiLainnya({ aktif, search }) {
  const { data, loading, error, retry } = useApiData("/prestasi/");
  const daftar = (Array.isArray(data) ? data : data?.results || [])
    .filter((prestasi) => prestasi.id !== aktif)
    .slice(0, 3);

  if (!loading && !error && daftar.length === 0) return null;

  return (
    <section className="prestasi-related" aria-labelledby="prestasi-lainnya">
      <h2 id="prestasi-lainnya">Prestasi Lainnya</h2>
      {loading && <PrestasiFeedback>Memuat prestasi lainnya...</PrestasiFeedback>}
      {error && (
        <PrestasiFeedback onRetry={retry}>Gagal memuat prestasi lainnya.</PrestasiFeedback>
      )}
      {daftar.length > 0 && <PrestasiGrid data={daftar} search={search} tampilkanDeskripsi />}
    </section>
  );
}

function IsiPrestasi({ id, search }) {
  const { data, loading, error, retry } = useApiData(`/prestasi/${encodeURIComponent(id)}/`);
  usePageMetadata("prestasi", data?.judul, data?.deskripsi);
  const daftar = { pathname: "/prestasi", search };

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  return (
    <div className="prestasi-page prestasi-archive">
      <div className="container section">
        <nav className="prestasi-breadcrumb" aria-label="Jejak navigasi">
          <Link to="/">Beranda</Link>
          <ChevronRight size={16} aria-hidden="true" />
          <Link to={daftar}>Prestasi</Link>
          <ChevronRight size={16} aria-hidden="true" />
          <span aria-current="page">Detail</span>
        </nav>

        <Link to={daftar} className="prestasi-action prestasi-back">
          <ArrowLeft size={18} aria-hidden="true" /> Kembali ke Prestasi
        </Link>

        {loading && <PrestasiFeedback>Memuat detail prestasi...</PrestasiFeedback>}
        {error?.response?.status === 404 && <PrestasiFeedback>Prestasi tidak ditemukan.</PrestasiFeedback>}
        {error && error.response?.status !== 404 && (
          <PrestasiFeedback onRetry={retry}>Gagal memuat detail prestasi.</PrestasiFeedback>
        )}
        {data && (
          <>
            <article className="prestasi-detail">
              <PrestasiPoster prestasi={data} eager />
              <div className="prestasi-detail-content">
                <PrestasiPeringkat>{data.peringkat}</PrestasiPeringkat>
                <h1>{data.judul}</h1>
                <div className="prestasi-detail-meta">
                  {data.kategori_label && <span>{data.kategori_label}</span>}
                  {data.tingkat && <span>Tingkat {data.tingkat}</span>}
                  <PrestasiTanggal prestasi={data} />
                </div>
                {data.deskripsi && <p className="prestasi-description">{data.deskripsi}</p>}
                {data.sumber && (
                  <a
                    className="prestasi-card-cta"
                    href={data.sumber}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Lihat Sumber <ArrowUpRight size={16} aria-hidden="true" />
                  </a>
                )}
              </div>
            </article>

            <PrestasiLainnya aktif={data.id} search={search} />
          </>
        )}
      </div>
    </div>
  );
}

export default function DetailPrestasi() {
  const { id } = useParams();
  const { search } = useLocation();

  return <IsiPrestasi key={id} id={id} search={search} />;
}
