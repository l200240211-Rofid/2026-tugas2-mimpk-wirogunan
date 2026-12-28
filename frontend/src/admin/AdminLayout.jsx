import { Suspense, useEffect, useRef, useState } from "react";
import {
  Bell, ExternalLink, Globe, LogOut, Menu, ShieldCheck, X,
} from "lucide-react";
import { Link, Navigate, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { logoutAdmin, useAdminToken } from "./adminSession";
import useAdminQuery from "./useAdminQuery";
import { Feedback } from "./AdminParts";
import { boleh, kelompokMenu } from "./cmsConfig";
import "./Admin.css";

const adminUrl = import.meta.env.VITE_DJANGO_ADMIN_URL
  || new URL("/admin/", new URL(import.meta.env.VITE_API_URL || "/", window.location.origin)).href;

function Sidebar({ user, unread, onNavigate, onLogout, sending, drawer }) {
  return (
    <>
      <div className="admin-sidebar-heading">
        <Link className="admin-brand" to="/kelola" onClick={onNavigate}>
          <img src={`${import.meta.env.BASE_URL}logo hijau.png`} width="42" height="42" alt="" />
          <strong>MIM PK Wirogunan</strong>
        </Link>
        {drawer && (
          <button className="admin-icon-button" type="button" aria-label="Tutup menu pengurus" onClick={onNavigate}>
            <X size={22} aria-hidden="true" />
          </button>
        )}
      </div>
      <nav className="admin-sidebar-nav admin-sidebar-groups" aria-label="Navigasi pengurus">
        {kelompokMenu.map(([label, items]) => {
          const tersedia = items.filter(([path]) => !path || boleh(user, path));
          if (!tersedia.length) return null;
          return <div key={label} className="admin-sidebar-group">
            <span>{label}</span>
            {tersedia.map(([path, text, Icon]) => (
              <NavLink key={text} to={path ? "/kelola/" + path : "/kelola"} end={!path} onClick={onNavigate}>
                <Icon size={18} aria-hidden="true" /> {text}
                {path === "pesan" && unread > 0 && <span className="admin-menu-count" aria-label={`${unread} pesan belum dibaca`}>{unread}</span>}
              </NavLink>
            ))}
          </div>;
        })}
      </nav>
      <div className="admin-sidebar-nav admin-sidebar-end">
        {user.is_superuser && <a href={adminUrl} target="_blank" rel="noopener noreferrer">
          <ShieldCheck size={19} aria-hidden="true" /> Administrasi Teknis <ExternalLink size={14} aria-hidden="true" />
        </a>}
        <Link to="/" onClick={onNavigate}><Globe size={19} aria-hidden="true" /> Lihat Website</Link>
        <button type="button" onClick={onLogout} disabled={sending}>
          <LogOut size={19} aria-hidden="true" /> {sending ? "Sedang keluar…" : "Keluar"}
        </button>
      </div>
    </>
  );
}

function PanelPengurus({ user }) {
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const drawer = useRef(null);
  const [sidebar, setSidebar] = useState(true);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [sending, setSending] = useState(false);
  const aksesPesan = boleh(user, "pesan");
  const summary = useAdminQuery("/kelola/ringkasan/", { live: aksesPesan, refreshKey: aksesPesan ? pathname : undefined });
  const name = user.nama || user.username;
  const initials = name.trim().split(/\s+/).slice(0, 2).map((word) => word[0]).join("").toUpperCase();
  const unread = summary.data?.pesan_baru;

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);

  useEffect(() => {
    const mobile = window.matchMedia("(max-width: 850px)");
    function closeOnDesktop(event) {
      if (!event.matches) drawer.current?.close();
    }
    mobile.addEventListener("change", closeOnDesktop);
    return () => mobile.removeEventListener("change", closeOnDesktop);
  }, []);

  async function keluar() {
    if (sending) return;
    setSending(true);
    let warning;
    try {
      await logoutAdmin();
    } catch (error) {
      if (![401, 403].includes(error.response?.status)) {
        warning = "Sesi di perangkat ini telah ditutup. Pencabutan token di server belum terkonfirmasi.";
      }
    }
    navigate("/masuk", { replace: true, state: { warning } });
  }

  function openDrawer() {
    drawer.current.showModal();
    setDrawerOpen(true);
  }

  return (
    <div className="admin-ui admin-frame" data-sidebar={sidebar}>
      <aside id="admin-desktop-sidebar" className="admin-sidebar admin-desktop-sidebar">
        <Sidebar user={user} unread={unread} onLogout={keluar} sending={sending} />
      </aside>
      <dialog id="admin-mobile-sidebar" className="admin-sidebar admin-mobile-sidebar" ref={drawer}
        aria-label="Menu pengurus" onClose={() => setDrawerOpen(false)} onClick={(event) => {
          if (event.target === event.currentTarget) drawer.current.close();
        }}>
        <div className="admin-mobile-sidebar-inner">
          <Sidebar user={user} unread={unread} onLogout={keluar} sending={sending} drawer onNavigate={() => drawer.current.close()} />
        </div>
      </dialog>

      <div className="admin-workspace">
        <header className="admin-header">
          <div className="admin-header-brand">
            <button type="button" className="admin-icon-button admin-desktop-toggle" onClick={() => setSidebar(!sidebar)}
              aria-controls="admin-desktop-sidebar" aria-expanded={sidebar}
              aria-label={sidebar ? "Sembunyikan sidebar" : "Tampilkan sidebar"}><Menu size={22} aria-hidden="true" /></button>
            <button type="button" className="admin-icon-button admin-mobile-toggle" onClick={openDrawer}
              aria-controls="admin-mobile-sidebar" aria-expanded={drawerOpen} aria-label="Buka menu pengurus">
              <Menu size={22} aria-hidden="true" />
            </button>
            <strong>Panel Pengurus</strong>
          </div>
          <div className="admin-header-account">
            {aksesPesan && <Link className="admin-icon-button admin-notifications" to="/kelola/pesan?status=baru"
              aria-label={unread > 0 ? `Pesan masuk, ${unread} belum dibaca` : "Pesan masuk"}>
              <Bell size={20} aria-hidden="true" />
              {unread > 0 && <span className="admin-notification-dot" aria-hidden="true" />}
            </Link>}
            <span className="admin-avatar" aria-hidden="true">{initials}</span>
            <span className="admin-user-text"><strong>{name}</strong><small>{user.is_superuser ? "Administrator" : "Pengurus"}</small></span>
          </div>
        </header>
        <main className="admin-content">
          <Suspense fallback={<Feedback loading />}>
            <Outlet context={{ user, summary }} />
          </Suspense>
        </main>
      </div>
    </div>
  );
}

export default function AdminLayout() {
  const token = useAdminToken();
  const session = useAdminQuery(token ? "/auth/me/" : null);
  if (!token) return <Navigate to="/masuk" replace />;
  if (session.loading || session.error) return (
    <main className="admin-ui admin-session">
      <Feedback loading={session.loading} error={session.error && "Sesi pengurus belum dapat diverifikasi."} onRetry={session.reload} />
      <Link to="/">Kembali ke Beranda</Link>
    </main>
  );
  return <PanelPengurus user={session.data} />;
}
