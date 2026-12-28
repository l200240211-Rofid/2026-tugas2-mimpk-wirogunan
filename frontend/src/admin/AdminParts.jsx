import { useEffect, useId, useState } from "react";
import { ArrowLeft, ChevronLeft, ChevronRight, Image, X } from "lucide-react";
import { Link } from "react-router-dom";
import usePageMetadata from "../usePageMetadata";

export function AdminPage({ title, subtitle, actions, section, children }) {
  usePageMetadata("kelola", title);
  return (
    <>
      <nav className="admin-breadcrumb" aria-label="Jejak navigasi admin">
        <Link to="/kelola">Admin</Link>
        <ChevronRight size={15} aria-hidden="true" />
        {section && <><Link to={section.to}>{section.label}</Link><ChevronRight size={15} aria-hidden="true" /></>}
        <span aria-current="page">{title}</span>
      </nav>
      <header className="admin-page-heading">
        <div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>
        {actions}
      </header>
      {children}
    </>
  );
}

export function Feedback({ loading, error, empty, onRetry }) {
  if (loading) return <div className="admin-feedback" role="status">Memuat data…</div>;
  if (error) return (
    <div className="admin-feedback" role="alert">
      <p>{typeof error === "string" ? error : "Data gagal dimuat."}</p>
      {onRetry && <button type="button" className="admin-button admin-button-secondary" onClick={onRetry}>Coba Lagi</button>}
    </div>
  );
  return empty && <p className="admin-feedback">{empty}</p>;
}

export function AdminNotice({ message }) {
  const [visible, setVisible] = useState(true);
  useEffect(() => {
    const timer = setTimeout(() => setVisible(false), 7000);
    return () => clearTimeout(timer);
  }, []);
  if (!visible) return null;
  return (
    <div className="admin-alert admin-toast success">
      <p role="status">{message}</p>
      <button className="admin-icon-button" type="button" aria-label="Tutup notifikasi" onClick={() => setVisible(false)}>
        <X size={15} aria-hidden="true" />
      </button>
    </div>
  );
}

export function ConfirmDelete({ dialog, title, children, error, sending, onDelete, confirmLabel = "Hapus" }) {
  const id = useId();
  return (
    <dialog className="admin-confirm" ref={dialog} aria-labelledby={id} onCancel={(event) => {
      if (sending) event.preventDefault();
    }}>
      <h2 id={id}>{title}</h2>
      <p>{children}</p>
      {error && <p className="admin-alert" role="alert">{error}</p>}
      <div className="admin-form-actions">
        <button type="button" className="admin-button admin-button-secondary" disabled={sending}
          onClick={() => dialog.current.close()} autoFocus>Batal</button>
        <button type="button" className="admin-button admin-button-danger" disabled={sending} onClick={onDelete}>
          {sending ? "Menghapus…" : confirmLabel}
        </button>
      </div>
    </dialog>
  );
}

export function BeritaStatus({ item }) {
  const [now] = useState(Date.now);
  const terbit = item.status === "terbit";
  const terjadwal = terbit && Date.parse(item.tanggal_terbit) > now;
  return <span className={terbit && !terjadwal ? "admin-badge success" : "admin-badge warning"}>
    {terjadwal ? "Terjadwal" : terbit ? "Terbit" : "Draf"}
  </span>;
}

export function PesanStatus({ dibaca }) {
  return <span className={dibaca ? "admin-badge" : "admin-badge new"}>{dibaca ? "Dibaca" : "Baru"}</span>;
}

export function AdminThumbnail({ src }) {
  return <span className="admin-thumbnail">
    {src ? <img src={src} alt="" loading="lazy" /> : <Image size={20} aria-hidden="true" />}
  </span>;
}

export function Pagination({ page, data, setPage }) {
  if (!data || (!data.previous && !data.next)) return null;
  return (
    <nav className="admin-pagination" aria-label="Paginasi">
      <span>{data.count} hasil</span>
      <button type="button" className="admin-button admin-button-secondary" aria-label="Halaman sebelumnya"
        disabled={!data.previous} onClick={() => setPage(page - 1)}><ChevronLeft size={18} aria-hidden="true" /></button>
      <span aria-current="page">Halaman {page}</span>
      <button type="button" className="admin-button admin-button-secondary" aria-label="Halaman berikutnya"
        disabled={!data.next} onClick={() => setPage(page + 1)}><ChevronRight size={18} aria-hidden="true" /></button>
    </nav>
  );
}

export function BackLink({ to, children }) {
  return <Link to={to} className="admin-button admin-button-secondary"><ArrowLeft size={17} aria-hidden="true" /> {children}</Link>;
}
