import { useEffect, useRef } from "react";
import { ChevronLeft, ChevronRight, Search } from "lucide-react";
import { Link, useSearchParams } from "react-router-dom";
import BeritaCard, { StatusBerita } from "../components/BeritaCard";
import useBerita from "../useBerita";

const PAGE_SIZE = 6;

function queryBerita(search, page) {
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (page > 1) params.set("page", page);
  return params.size ? `?${params}` : "";
}

function DaftarBerita({ search, page, scrollToHeading }) {
  const { data, error, loading, retry } = useBerita(`/berita/${queryBerita(search, page)}`);

  if (loading) return <StatusBerita>Memuat berita...</StatusBerita>;

  if (error?.response?.status === 404 && page > 1) {
    return (
      <div className="empty-state news-status">
        <p>Halaman berita ini tidak tersedia.</p>
        <Link to={`/berita${queryBerita(search, 1)}`} className="news-button">
          Ke Halaman Pertama
        </Link>
      </div>
    );
  }

  if (error) return <StatusBerita onRetry={retry}>Gagal memuat berita.</StatusBerita>;

  if (data.results.length === 0) {
    return (
      <StatusBerita>
        {search ? `Tidak ada berita yang cocok dengan “${search}”.` : "Belum ada berita yang dipublikasikan."}
      </StatusBerita>
    );
  }

  return (
    <>
      <div className="card-grid news-grid">
        {data.results.map((berita) => <BeritaCard key={berita.id} berita={berita} />)}
      </div>

      {(data.previous || data.next) && (
        <nav className="news-pagination" aria-label="Navigasi halaman berita">
          {data.previous && (
            <Link
              to={`/berita${queryBerita(search, page - 1)}`}
              rel="prev"
              onClick={scrollToHeading}
            >
              <ChevronLeft size={18} aria-hidden="true" /> Sebelumnya
            </Link>
          )}
          <span aria-current="page">Halaman {page} dari {Math.ceil(data.count / PAGE_SIZE)}</span>
          {data.next && (
            <Link
              to={`/berita${queryBerita(search, page + 1)}`}
              rel="next"
              onClick={scrollToHeading}
            >
              Berikutnya <ChevronRight size={18} aria-hidden="true" />
            </Link>
          )}
        </nav>
      )}
    </>
  );
}

export default function Berita() {
  const [params, setParams] = useSearchParams();
  const search = params.get("search")?.trim() || "";
  const requestedPage = Number(params.get("page"));
  const page = Number.isSafeInteger(requestedPage) && requestedPage > 0 ? requestedPage : 1;
  const heading = useRef(null);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  function cariBerita(event) {
    event.preventDefault();
    const kataKunci = new FormData(event.currentTarget).get("search").trim();
    setParams(queryBerita(kataKunci, 1));
  }

  return (
    <div className="berita-page">
      <section className="profil-banner">
        <div className="container">
          <h1>Berita Madrasah</h1>
          <p>Informasi dan kegiatan MIM PK Wirogunan.</p>
          <nav className="profil-breadcrumb" aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link>
            <span aria-hidden="true"> / </span>
            <span aria-current="page">Berita</span>
          </nav>
        </div>
      </section>

      <div className="profil-background">
        <section className="container section" aria-labelledby="berita-terkini">
          <div className="section-heading berita-heading">
            <h2 id="berita-terkini" className="news-list-heading" ref={heading}>
              Berita Terkini
            </h2>
          </div>

          <form className="news-search" role="search" onSubmit={cariBerita}>
            <input
              key={search}
              type="search"
              name="search"
              aria-label="Cari berita berdasarkan judul atau isi"
              placeholder="Cari judul atau isi berita"
              defaultValue={search}
            />
            <button className="news-button" type="submit">
              <Search size={18} aria-hidden="true" /> Cari
            </button>
          </form>

          <DaftarBerita
            key={queryBerita(search, page)}
            search={search}
            page={page}
            scrollToHeading={() => heading.current?.scrollIntoView({ behavior: "instant" })}
          />
        </section>
      </div>
    </div>
  );
}
