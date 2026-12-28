import { useState } from "react";
import { FileText, Send } from "lucide-react";
import { Link, useNavigate, useOutletContext, useParams } from "react-router-dom";
import { AdminPage, BackLink, Feedback } from "./AdminParts";
import { adminApi } from "./adminSession";
import useAdminQuery from "./useAdminQuery";
import { boleh } from "./cmsConfig";
import AdminImageField from "./AdminImageField";

const bagian = { label: "Kelola Berita", to: "/kelola/berita" };
const waktuWib = new Intl.DateTimeFormat("sv-SE", {
  timeZone: "Asia/Jakarta", year: "numeric", month: "2-digit", day: "2-digit",
  hour: "2-digit", minute: "2-digit", hourCycle: "h23",
});

function FormEditor({ berita, endpoint }) {
  const { summary } = useOutletContext();
  const navigate = useNavigate();
  const [sending, setSending] = useState(false);
  const [errors, setErrors] = useState([]);
  const [tanggalAwal] = useState(() => waktuWib.format(berita ? new Date(berita.tanggal_terbit) : new Date()).replace(" ", "T"));

  async function simpan(event) {
    event.preventDefault();
    if (sending) return;
    const form = new FormData(event.currentTarget);
    const status = event.nativeEvent.submitter?.value || "draf";
    const tanggal = form.get("tanggal_terbit");
    form.set("status", status);
    if (!berita || tanggal !== tanggalAwal) form.set("tanggal_terbit", `${tanggal}:00+07:00`);
    else form.delete("tanggal_terbit");
    if (form.has("hapus_gambar_sampul")) form.set("gambar_sampul", "");
    else if (!form.get("gambar_sampul")?.size) form.delete("gambar_sampul");
    form.delete("hapus_gambar_sampul");

    setSending(true);
    setErrors([]);
    try {
      if (berita) await adminApi.patch(endpoint, form);
      else await adminApi.post("/kelola/berita/", form);
      summary.reload();
      const terjadwal = status === "terbit" && Date.parse(`${tanggal}:00+07:00`) > Date.now();
      const notice = status === "draf" ? "Berita disimpan sebagai draf."
        : terjadwal ? "Berita dijadwalkan untuk terbit." : "Berita berhasil diterbitkan.";
      navigate(bagian.to, { replace: true, state: { notice } });
    } catch (requestError) {
      const labels = {
        judul: "Judul", ringkasan: "Ringkasan", isi: "Isi berita",
        gambar_sampul: "Gambar sampul", tanggal_terbit: "Tanggal publikasi",
      };
      const data = requestError.response?.data;
      const validation = Object.entries(labels)
        .flatMap(([field, label]) => Array.isArray(data?.[field]) ? data[field].map((message) => `${label}: ${message}`) : []);
      if (typeof data?.detail === "string") validation.push(data.detail);
      setErrors(validation.length ? validation : ["Berita gagal disimpan. Coba lagi."]);
    } finally {
      setSending(false);
    }
  }

  return (
    <form onSubmit={simpan}>
      {errors.length > 0 && <ul className="admin-alert" role="alert">{errors.map((error) => <li key={error}>{error}</li>)}</ul>}
      <fieldset className="admin-editor" disabled={sending} aria-busy={sending}>
        <section className="admin-card admin-editor-section">
          <h2>Isi Berita</h2>
          <label htmlFor="berita-judul">Judul</label>
          <input id="berita-judul" name="judul" defaultValue={berita?.judul} required maxLength={200} />
          <label htmlFor="berita-slug">Slug</label>
          <input id="berita-slug" value={berita?.slug || ""} placeholder="Dibuat otomatis dari judul" readOnly />
          <label htmlFor="berita-ringkasan">Ringkasan</label>
          <textarea id="berita-ringkasan" name="ringkasan" defaultValue={berita?.ringkasan} rows={3} required />
          <label htmlFor="berita-isi">Isi berita</label>
          <textarea id="berita-isi" name="isi" defaultValue={berita?.isi} rows={11} required />
        </section>
        <section className="admin-card admin-editor-section">
          <h2>Publikasi</h2>
          <label htmlFor="berita-tanggal">Tanggal publikasi (WIB)</label>
          <input id="berita-tanggal" type="datetime-local" name="tanggal_terbit" defaultValue={tanggalAwal} required />
          <label htmlFor="berita-status">Status</label>
          <output id="berita-status" className="admin-editor-status">{berita?.status === "terbit" ? "Terbit" : "Draf"}</output>
          <label htmlFor="berita-gambar">Gambar sampul</label>
          <AdminImageField id="berita-gambar" name="gambar_sampul" value={berita?.gambar_sampul} />
        </section>
        <div className="admin-form-actions admin-editor-actions">
          <Link to={bagian.to} className="admin-button admin-button-secondary">Batal</Link>
          <button type="submit" value="draf" className="admin-button admin-button-secondary">
            <FileText size={17} aria-hidden="true" /> Simpan Draf
          </button>
          <button type="submit" value="terbit" className="admin-button">
            <Send size={17} aria-hidden="true" /> {sending ? "Menyimpan…" : "Terbitkan"}
          </button>
        </div>
      </fieldset>
    </form>
  );
}

export default function FormBerita() {
  const { user } = useOutletContext();
  const { id } = useParams();
  const endpoint = id ? `/kelola/berita/${encodeURIComponent(id)}/` : null;
  const query = useAdminQuery(endpoint);
  if (!boleh(user, "berita", id ? "change" : "add")) return <AdminPage title="Kelola Berita"><Feedback error="Izin menyunting berita diperlukan." /></AdminPage>;
  return (
    <AdminPage title={id ? "Edit Berita" : "Tambah Berita"} section={bagian}
      actions={<BackLink to={bagian.to}>Kembali ke Daftar</BackLink>}>
      {id && !query.data ? <Feedback loading={query.loading} error={query.error} onRetry={query.reload} />
        : <FormEditor key={id || "baru"} berita={query.data} endpoint={endpoint} />}
    </AdminPage>
  );
}
