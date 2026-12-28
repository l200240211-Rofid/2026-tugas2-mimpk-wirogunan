import { useState } from "react";
import { ArrowLeft, ArrowRight, Eye, EyeOff, LockKeyhole, Shield, ShieldCheck } from "lucide-react";
import { Link, Navigate, useLocation } from "react-router-dom";
import { loginAdmin, useAdminToken } from "./adminSession";
import usePageMetadata from "../usePageMetadata";
import "./Admin.css";

export default function LoginAdmin() {
  usePageMetadata("masuk");
  const token = useAdminToken();
  const { state } = useLocation();
  const [visible, setVisible] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  if (token) return <Navigate to="/kelola" replace />;

  async function masuk(event) {
    event.preventDefault();
    if (sending) return;
    const form = new FormData(event.currentTarget);
    const username = form.get("username").trim();
    const password = form.get("password");
    if (!username || !password) {
      setError("Masukkan username dan kata sandi.");
      return;
    }
    setSending(true);
    setError("");
    try {
      await loginAdmin(username, password);
    } catch (requestError) {
      const status = requestError.response?.status;
      if (status === 403) setError("Akses hanya diberikan kepada akun staf.");
      else if (status === 400 || status === 401) setError("Username atau kata sandi salah, atau akun tidak aktif.");
      else if (status === 429) setError("Terlalu banyak percobaan. Coba lagi nanti.");
      else setError("Server tidak dapat dihubungi. Coba lagi.");
    } finally {
      setSending(false);
    }
  }

  return (
    <main className="admin-ui admin-login">
      <aside className="admin-login-brand">
        <div className="admin-brand">
          <img src={`${import.meta.env.BASE_URL}logo hijau.png`} alt="" width="54" height="54" />
          <span><strong>MIM PK Wirogunan</strong><small>MI Muhammadiyah Program Khusus</small></span>
        </div>
        <div className="admin-login-story">
          <div className="admin-shield-art" aria-hidden="true">
            <Shield size={144} strokeWidth={1} />
            <LockKeyhole size={52} strokeWidth={1.5} />
          </div>
          <h2>Portal Pengurus Madrasah</h2>
          <p>Kelola informasi madrasah dan komunikasi dengan masyarakat.</p>
          <strong className="admin-login-tagline">Islami, Cerdas, Mandiri.</strong>
        </div>
        <small className="admin-login-copyright">© {new Date().getFullYear()} MIM PK Wirogunan</small>
      </aside>
      <div className="admin-login-main">
        <div className="admin-login-form">
          <span className="admin-login-icon"><ShieldCheck size={30} aria-hidden="true" /></span>
          <h1>Login Admin</h1>
          <p>Silakan masuk menggunakan akun pengurus.</p>
          {(error || state?.warning) && <div className="admin-alert" role="alert">{error || state.warning}</div>}
          <form onSubmit={masuk}>
            <fieldset disabled={sending} aria-busy={sending}>
              <label htmlFor="admin-username">Username</label>
              <input id="admin-username" name="username" autoComplete="username" placeholder="Masukkan username" required />
              <label htmlFor="admin-password">Kata sandi</label>
              <div className="admin-password">
                <input id="admin-password" name="password" type={visible ? "text" : "password"}
                  autoComplete="current-password" placeholder="Masukkan kata sandi" required />
                <button type="button" className="admin-icon-button" onClick={() => setVisible(!visible)}
                  aria-label={visible ? "Sembunyikan kata sandi" : "Tampilkan kata sandi"}>
                  {visible ? <EyeOff size={20} aria-hidden="true" /> : <Eye size={20} aria-hidden="true" />}
                </button>
              </div>
              <button className="admin-button" type="submit">
                {sending ? "Sedang masuk…" : "Masuk"} <ArrowRight size={18} aria-hidden="true" />
              </button>
            </fieldset>
          </form>
          <div className="admin-login-links">
            <Link to="/"><ArrowLeft size={17} aria-hidden="true" /> Kembali ke Beranda</Link>
            <small><LockKeyhole size={14} aria-hidden="true" /> Khusus pengurus madrasah</small>
          </div>
        </div>
      </div>
    </main>
  );
}
