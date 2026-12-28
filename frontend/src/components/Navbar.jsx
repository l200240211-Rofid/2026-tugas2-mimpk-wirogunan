import { gambarBawaan } from "../gambarCMS";
import { useEffect, useRef, useState } from "react";
import { ChevronDown, Menu, X } from "lucide-react";
import { Link, NavLink, useMatch } from "react-router-dom";
import "./SiteHeader.css";
import { useProfilPublik } from "../profilPublik";

const menus = [
  { nama: "Program", path: "/layanan" },
  { nama: "Fasilitas", path: "/fasilitas" },
  { nama: "Berita", path: "/berita" },
  { nama: "Prestasi", path: "/prestasi" },
  { nama: "Agenda", path: "/agenda" },
  { nama: "Kontak", path: "/kontak" },
];

const submenuBeranda = [
  { nama: "Profil Madrasah", path: "/profil" },
  { nama: "Sambutan Kepala Madrasah", path: "/profil/sambutan" },
  { nama: "Struktur Organisasi", path: "/profil/struktur" },
  { nama: "Profil Guru dan Karyawan", path: "/profil/guru-karyawan" },
];

export default function Navbar() {
  const profil = useProfilPublik();
  const [open, setOpen] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const header = useRef(null);
  const dropdown = useRef(null);
  const menuToggle = useRef(null);
  const dropdownToggle = useRef(null);
  const profilAktif = useMatch("/profil/*");

  useEffect(() => {
    if (!open && !dropdownOpen) return;

    function closeOnOutsideClick(event) {
      if (!header.current.contains(event.target)) setOpen(false);
      if (!dropdown.current.contains(event.target)) setDropdownOpen(false);
    }

    document.addEventListener("pointerdown", closeOnOutsideClick);
    return () => document.removeEventListener("pointerdown", closeOnOutsideClick);
  }, [open, dropdownOpen]);

  function closeNavigation() {
    setOpen(false);
    setDropdownOpen(false);
  }

  function handleEscape(event) {
    if (event.key !== "Escape") return;

    if (dropdownOpen) {
      setDropdownOpen(false);
      dropdownToggle.current.focus();
    } else if (open) {
      setOpen(false);
      menuToggle.current.focus();
    }
  }

  const logo = profil?.logo || gambarBawaan(profil, "logo", "logo hijau.png");
  return (
    <header ref={header} className="navbar" onKeyDown={handleEscape}>
      <div className="container nav-inner">
        <Link to="/" className="site-brand" onClick={closeNavigation}>
          {logo && <img src={logo} alt="" width="52" height="52" />}
          <span>
            <strong>{profil?.nama_singkat || "MIM PK Wirogunan"}</strong>
            <small>MI Muhammadiyah Program Khusus</small>
          </span>
        </Link>

        <button
          ref={menuToggle}
          type="button"
          className="menu-toggle"
          onClick={() => {
            setOpen(!open);
            setDropdownOpen(false);
          }}
          aria-label={open ? "Tutup menu navigasi" : "Buka menu navigasi"}
          aria-expanded={open}
          aria-controls="navigasi-utama"
        >
          {open ? <X size={23} aria-hidden="true" /> : <Menu size={23} aria-hidden="true" />}
        </button>

        <nav id="navigasi-utama" className={open ? "nav-links open" : "nav-links"} aria-label="Navigasi utama">
          <div
            className="nav-dropdown"
            ref={dropdown}
            onBlur={(event) => {
              if (!event.currentTarget.contains(event.relatedTarget)) setDropdownOpen(false);
            }}
          >
            <div className="dropdown-trigger">
              <NavLink
                to="/"
                end
                className={profilAktif ? "site-nav-link section-active" : "site-nav-link"}
                onClick={closeNavigation}
              >
                Beranda
              </NavLink>
              <button
                ref={dropdownToggle}
                type="button"
                className="dropdown-toggle"
                onClick={() => setDropdownOpen(!dropdownOpen)}
                aria-expanded={dropdownOpen}
                aria-controls="submenu-beranda"
                aria-label={dropdownOpen ? "Tutup submenu Beranda" : "Buka submenu Beranda"}
              >
                <ChevronDown size={17} aria-hidden="true" />
              </button>
            </div>

            <div id="submenu-beranda" className="dropdown-menu" hidden={!dropdownOpen}>
              {submenuBeranda.map(({ nama, path }) => (
                <NavLink key={path} to={path} end onClick={closeNavigation}>
                  {nama}
                </NavLink>
              ))}
            </div>
          </div>

          {menus.map(({ nama, path }) => (
            <NavLink key={path} to={path} className="site-nav-link" onClick={closeNavigation}>
              {nama}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
