
import { useEffect } from "react";
import { Link } from "react-router-dom";
import PrestasiSection from "../components/PrestasiSection";
import "./Prestasi.css";

export default function Prestasi() {
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  return (
    <div className="prestasi-page">
      <section className="prestasi-page-banner">
        <div className="container">
          <h1>Prestasi Madrasah</h1>
          <nav className="prestasi-breadcrumb" aria-label="Jejak navigasi">
            <Link to="/">Beranda</Link>
            <span aria-hidden="true">/</span>
            <span aria-current="page">Prestasi</span>
          </nav>
        </div>
      </section>

      <PrestasiSection tampilSemua />
    </div>
  );
}
