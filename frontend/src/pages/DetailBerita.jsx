import { useEffect } from "react";
import { ArrowLeft } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { SampulBerita, StatusBerita, TanggalBerita } from "../components/BeritaCard";
import useBerita from "../useBerita";
import usePageMetadata from "../usePageMetadata";

function KembaliKeBerita() {
  return (
    <Link to="/berita" className="news-button">
      <ArrowLeft size={18} aria-hidden="true" /> Kembali ke Berita
    </Link>
  );
}

function BeritaLainnya({ slug }) {
  const { data, error, loading, retry } = useBerita("/berita/");
  const beritaLainnya = data?.results.filter((berita) => berita.slug !== slug).slice(0, 5);

  return (
    <aside className="news-sidebar" aria-labelledby="berita-lainnya">
      <h2 id="berita-lainnya">Berita Lainnya</h2>
      {loading && <StatusBerita>Memuat berita lainnya...</StatusBerita>}
      {error && <StatusBerita onRetry={retry}>Gagal memuat berita lainnya.</StatusBerita>}
      {beritaLainnya?.length === 0 && <p className="news-sidebar-empty">Belum ada berita lain.</p>}
      {beritaLainnya?.length > 0 && (
        <ul>
          {beritaLainnya.map((berita) => (
            <li key={berita.id}>
              <Link to={`/berita/${berita.slug}`}>
                <SampulBerita src={berita.gambar_sampul} className="news-thumbnail" />
                <div>
                  <h3>{berita.judul}</h3>
                  <TanggalBerita tanggal={berita.tanggal_terbit} />
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}

function IsiBerita({ isi }) {
  // Sumber pada data lama ditulis sebagai baris penutup di kolom isi.
  const sumber = /(?:^|\r?\n)Sumber(?: berita)?[ \t]*:[ \t]*(?:([^\r\n]*?)\r?\n[ \t]*)?(https?:\/\/[^\s]+)[ \t\r\n]*$/i.exec(isi);
  const teks = (sumber ? isi.slice(0, sumber.index) : isi).trim();

  return (
    <>
      <div className="news-article-body">
        {teks.split(/\r?\n(?:[ \t]*\r?\n)+/).filter(Boolean).map((paragraf, index) => (
          <p key={index}>{paragraf}</p>
        ))}
      </div>
      {sumber && (
        <p className="news-article-source">
          <a href={sumber[2]} target="_blank" rel="noopener noreferrer">
            {sumber[1]?.trim() || "Sumber berita"}
          </a>
        </p>
      )}
    </>
  );
}

function ArtikelBerita({ slug }) {
  const { data, error, loading, retry } = useBerita(`/berita/${encodeURIComponent(slug)}/`);
  usePageMetadata("berita", data?.judul, data?.ringkasan || data?.isi);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  if (loading) return <StatusBerita>Memuat artikel...</StatusBerita>;

  if (error) {
    const notFound = error.response?.status === 404;
    return (
      <div className="news-detail-status">
        <StatusBerita onRetry={notFound ? undefined : retry}>
          {notFound ? "Berita tidak ditemukan." : "Gagal memuat artikel."}
        </StatusBerita>
        <KembaliKeBerita />
      </div>
    );
  }

  return (
    <div className="news-detail-grid">
      <article className="news-article">
        <h1>{data.judul}</h1>
        <TanggalBerita tanggal={data.tanggal_terbit} denganIkon />
        <SampulBerita
          src={data.gambar_sampul}
          alt={data.judul}
          className="news-article-cover"
          eager
        />
        <IsiBerita isi={data.isi} />
        <KembaliKeBerita />
      </article>

      <BeritaLainnya slug={slug} />
    </div>
  );
}

export default function DetailBerita() {
  const { slug } = useParams();

  return (
    <div className="berita-page profil-background">
      <div className="container section">
        <nav className="news-detail-breadcrumb" aria-label="Jejak navigasi">
          <Link to="/">Beranda</Link>
          <span aria-hidden="true"> / </span>
          <Link to="/berita">Berita</Link>
        </nav>
        <ArtikelBerita key={slug} slug={slug} />
      </div>
    </div>
  );
}
