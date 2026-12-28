
import {
  BrowserRouter,
  Routes,
  Navigate,
  Route,
  Link,
  Outlet,
} from "react-router-dom";
import Sambutan from "./pages/Sambutan";
import Struktur from "./pages/Struktur";
import Profil from "./pages/Profil";
import GuruKaryawan from "./pages/GuruKaryawan";
import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import Home from "./pages/Home";
import Program from "./pages/Program";
import Kontak from "./pages/Kontak";
import Berita from "./pages/Berita";
import DetailBerita from "./pages/DetailBerita";
import Agenda from "./pages/Agenda";
import "./agenda.css";
import Topbar from "./components/Topbar";
import Prestasi from "./pages/Prestasi";
import DetailPrestasi from "./pages/DetailPrestasi";
import Fasilitas from "./pages/Fasilitas";
import usePageMetadata from "./usePageMetadata";
import LoginAdmin from "./admin/LoginAdmin";
import AdminLayout from "./admin/AdminLayout";
import Dashboard from "./admin/Dashboard";
import KelolaBerita from "./admin/KelolaBerita";
import PesanMasuk, { DetailPesan } from "./admin/PesanMasuk";
import { lazy, useEffect } from "react";
import useApiData from "./useApiData";
import { ProfilPublikContext } from "./profilPublik";
import { gambarBawaan } from "./gambarCMS";

const FormBerita = lazy(() => import("./admin/FormBerita"));
const KelolaCMS = lazy(() => import("./admin/KelolaCMS"));

function HalamanMetadata({ halaman, children }) {
  usePageMetadata(halaman);
  return children;
}

function HalamanSementara({ judul }) {
  return (
    <section className="container section">
      <h1>{judul}</h1>
      <p>Halaman sedang dalam pengembangan.</p>
      <Link to="/" className="text-link">
        Kembali ke Beranda
      </Link>
    </section>
  );
}

function LayoutPublik() {
  const { data } = useApiData("/profil/");
  const faviconHidden = data?.gambar_disembunyikan?.includes("favicon");
  const logoHidden = data?.gambar_disembunyikan?.includes("logo");
  const favicon = data?.favicon || (!faviconHidden && !logoHidden
    && (data?.logo || gambarBawaan(data, "favicon", "logo%20hijau.png")));
  useEffect(() => {
    const link = document.querySelector('link[rel="icon"]');
    if (!link || !favicon) return;
    const href = link.getAttribute("href");
    link.href = favicon;
    return () => {
      if (href === null) link.removeAttribute("href");
      else link.setAttribute("href", href);
    };
  }, [favicon]);
  return (
    <ProfilPublikContext.Provider value={data}>
      <Topbar />
      <Navbar />
      <main><Outlet /></main>
      <Footer />
    </ProfilPublikContext.Provider>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/masuk" element={<LoginAdmin />} />
        <Route path="/kelola" element={<AdminLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="berita" element={<KelolaBerita />} />
          <Route path="berita/tambah" element={<FormBerita />} />
          <Route path="berita/:id/edit" element={<FormBerita />} />
          <Route path="pesan" element={<PesanMasuk />} />
          <Route path="pesan/:id" element={<DetailPesan />} />
          <Route path=":modul" element={<KelolaCMS />} />
          <Route path=":modul/tambah" element={<KelolaCMS tambah />} />
          <Route path=":modul/:id/edit" element={<KelolaCMS />} />
          <Route path="*" element={<Navigate to="/kelola" replace />} />
        </Route>
        <Route element={<LayoutPublik />}>
          <Route path="/prestasi" element={<HalamanMetadata halaman="prestasi"><Prestasi /></HalamanMetadata>} />
          <Route path="/prestasi/:id" element={<DetailPrestasi />} />
          <Route path="/" element={<HalamanMetadata halaman="beranda"><Home /></HalamanMetadata>} />

        <Route
          path="/profil/sambutan"
          element={<HalamanMetadata halaman="sambutan"><Sambutan /></HalamanMetadata>}
        />

          <Route
            path="/profil/struktur"
          element={<HalamanMetadata halaman="struktur"><Struktur /></HalamanMetadata>}
          />

          <Route
            path="/profil/guru-karyawan"
          element={<HalamanMetadata halaman="guru"><GuruKaryawan /></HalamanMetadata>}
          />

        <Route path="/profil" element={<HalamanMetadata halaman="profil"><Profil /></HalamanMetadata>} />

          <Route path="/layanan" element={<Program />} />
          <Route path="/program" element={<Navigate to="/layanan" replace />} />

          <Route path="/fasilitas" element={<HalamanMetadata halaman="fasilitas"><Fasilitas /></HalamanMetadata>} />

          <Route path="/layanan/:slug" element={<Program />} />

          <Route path="/berita" element={<HalamanMetadata halaman="berita"><Berita /></HalamanMetadata>} />
          <Route path="/berita/:slug" element={<DetailBerita />} />

          <Route path="/agenda" element={<HalamanMetadata halaman="agenda"><Agenda /></HalamanMetadata>} />

          <Route path="/kontak" element={<HalamanMetadata halaman="kontak"><Kontak /></HalamanMetadata>} />

          <Route path="*" element={
            <HalamanMetadata halaman="tidakDitemukan"><HalamanSementara judul="404 - Halaman Tidak Ditemukan" /></HalamanMetadata>
          } />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
