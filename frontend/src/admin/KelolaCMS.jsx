import { useRef, useState } from "react";
import { Eye, Pencil, Plus, Trash2 } from "lucide-react";
import { Link, Navigate, useLocation, useNavigate, useOutletContext, useParams } from "react-router-dom";
import { AdminNotice, AdminPage, AdminThumbnail, BackLink, ConfirmDelete, Feedback, Pagination } from "./AdminParts";
import tanggalAdmin from "./tanggalAdmin";
import AdminFilters from "./AdminFilters";
import { adminApi, clearAdminSession } from "./adminSession";
import useAdminList from "./useAdminList";
import useAdminQuery from "./useAdminQuery";
import { boleh, modulCMS } from "./cmsConfig";
import AdminImageField from "./AdminImageField";
import { gambarBawaan, gambarGaleri } from "../gambarCMS";
import { whatsappUrl } from "../contactDetails";

function pratinjauBawaan(item, name, setup) {
  const configured = typeof setup === "function" ? setup(item) : setup;
  const file = name === "foto_selayang" ? item?.selayang_foto || configured : configured;
  return item?.foto_personel || gambarBawaan(item, name, file || item?.file_publik || item?.poster_publik);
}

function gambarSaatIni(item, field) {
  return field === "gambar" && Object.hasOwn(item || {}, "url_media") ? gambarGaleri(item) : item?.[field];
}
const waktuWib = new Intl.DateTimeFormat("sv-SE", {
  timeZone: "Asia/Jakarta", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23",
});

function detailKesalahan(error, fields) {
  if (error.response?.status === 403) return ["Izin untuk melakukan tindakan ini diperlukan."];
  const data = error.response?.data;
  if (!data || typeof data !== "object") return ["Perubahan gagal disimpan. Coba lagi."];
  const labels = Object.fromEntries(fields.map(([id, label]) => [id, label]));
  const messages = Object.entries(data).flatMap(([name, value]) => {
    const teks = Array.isArray(value) ? value : [value];
    return teks.filter((item) => typeof item === "string").map((item) => labels[name] ? labels[name] + ": " + item : item);
  });
  return messages.length ? messages : ["Perubahan gagal disimpan. Coba lagi."];
}

function Field({ field, item, options }) {
  const [name, label, type = "text", setup, required] = field;
  const value = item?.[name] ?? (type === "check" ? Boolean(setup) : type === "number" ? setup ?? "" : "");
  const id = "cms-" + name;
  let input;
  if (type === "image" || type === "portrait") {
    input = <AdminImageField id={id} name={name} value={gambarSaatIni(item, name)}
      fallback={pratinjauBawaan(item, name, setup)} />;
  } else if (type === "whatsapp") {
    input = <>
      <input id={id} name={name} type="tel" defaultValue={value} aria-describedby={id + "-status"} />
      <small id={id + "-status"}>{whatsappUrl(value) || "Nomor belum tersedia. Masukkan nomor dengan awalan 08 atau +628."}</small>
    </>;
  } else if (type === "area") {
    input = <textarea id={id} name={name} defaultValue={value} rows={4} required={required} />;
  } else if (type === "role" || type === "read") {
    input = <input id={id} value={type === "role" ? (value ? "Administrator" : "Pengurus") : value}
      placeholder="Dibuat otomatis" readOnly />;
  } else if (type === "check") {
    input = <input id={id} name={name} type="checkbox" defaultChecked={value} />;
  } else if (["choice", "lookup", "multi"].includes(type)) {
    const items = type === "choice" ? Object.entries(setup) : (options?.[setup] || [])
      .map((item) => [item.id, item.nama || (item.aplikasi ? item.aplikasi + " · " + item.name : item.name)]);
    input = <select id={id} name={name} multiple={type === "multi"} defaultValue={type === "multi" ? (Array.isArray(value) ? value : []) : value} required={required}>
      {type !== "multi" && <option value="">Pilih</option>}
      {items.map(([key, text]) => <option key={key} value={key}>{text}</option>)}
    </select>;
  } else {
    const initial = type === "datetime-local" && value ? waktuWib.format(new Date(value)).replace(" ", "T") : value;
    input = <input id={id} name={name} type={type} defaultValue={initial} required={required}
      autoComplete={type === "password" ? "new-password" : undefined} min={type === "number" ? 0 : undefined} />;
  }
  return <div className={"admin-cms-field" + (type === "check" ? " admin-cms-check" : "")}>
    <label htmlFor={id}>{label}</label>{input}
  </div>;
}

function payloadForm(fields, form) {
  const data = {};
  for (const [field, , type = "text"] of fields) {
    const value = form.get(field);
    if (type === "read" || type === "role" || (type === "password" && !value)) continue;
    if ((type === "image" || type === "portrait") && !value?.size) {
      if (form.has("hapus_" + field)) data[field] = null;
      continue;
    }
    if (type === "multi") data[field] = form.getAll(field).map(Number);
    else if (type === "check") data[field] = form.has(field);
    else if (type === "datetime-local") data[field] = value ? value + ":00+07:00" : null;
    else if (["number", "lookup"].includes(type)) data[field] = value ? Number(value) : null;
    else if (type === "date") data[field] = value || null;
    else data[field] = value;
  }
  if (!Object.values(data).some((value) => value instanceof File)) return data;
  const multipart = new FormData();
  for (const [key, value] of Object.entries(data)) {
    if (Array.isArray(value)) value.forEach((entry) => multipart.append(key, entry));
    else multipart.append(key, value ?? "");
  }
  return multipart;
}

function Editor({ modul, config, endpoint, item, readonly }) {
  const navigate = useNavigate();
  const { summary } = useOutletContext();
  const lookup = config.fields.some(([, , type]) => type === "lookup" || type === "multi");
  const options = useAdminQuery(lookup ? "/kelola/pilihan/" : null);
  const [sending, setSending] = useState(false);
  const [errors, setErrors] = useState([]);
  const [notice, setNotice] = useState("");
  const [saved, setSaved] = useState(item);
  const [revision, setRevision] = useState(0);

  async function save(event) {
    event.preventDefault();
    if (sending || readonly) return;
    setSending(true);
    setErrors([]);
    setNotice("");
    try {
      const payload = payloadForm(config.fields, new FormData(event.currentTarget));
      const { data } = item ? await adminApi.patch(endpoint, payload) : await adminApi.post(endpoint, payload);
      summary.reload();
      if (config.tunggal) {
        setSaved(data);
        setRevision((current) => current + 1);
        setNotice("Perubahan berhasil disimpan.");
      } else navigate("/kelola/" + modul, { replace: true, state: { notice: "Perubahan berhasil disimpan." } });
    } catch (error) {
      setErrors(detailKesalahan(error, config.fields));
    } finally {
      setSending(false);
    }
  }

  if (lookup && !options.data) return <Feedback loading={options.loading} error={options.error} onRetry={options.reload} />;
  return (
    <form className="admin-card admin-cms-editor" onSubmit={save}>
      {errors.length > 0 && <ul className="admin-alert" role="alert">{errors.map((error) => <li key={error}>{error}</li>)}</ul>}
      {notice && <AdminNotice key={revision} message={notice} />}
      <fieldset key={revision} className="admin-cms-fields" disabled={sending || readonly} aria-busy={sending}>
        {config.fields.map((field) => <Field key={field[0]} field={field} item={saved} options={options.data} />)}
      </fieldset>
      <div className="admin-form-actions">
        <Link to={config.tunggal ? "/kelola" : "/kelola/" + modul} className="admin-button admin-button-secondary">{readonly ? "Kembali" : "Batal"}</Link>
        {!readonly && <button type="submit" className="admin-button" disabled={sending}>{sending ? "Menyimpan…" : "Simpan Perubahan"}</button>}
      </div>
    </form>
  );
}

function UbahKataSandi() {
  const navigate = useNavigate();
  const [sending, setSending] = useState(false);
  const [errors, setErrors] = useState([]);
  const fields = [["password_lama", "Kata sandi lama"], ["password", "Kata sandi baru"]];
  async function simpan(event) {
    event.preventDefault();
    if (sending) return;
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    if (data.password !== data.konfirmasi) {
      setErrors(["Konfirmasi kata sandi baru belum sesuai."]);
      return;
    }
    setSending(true);
    try {
      await adminApi.post("/kelola/akun/password/", { password_lama: data.password_lama, password: data.password });
      form.reset();
      clearAdminSession();
      navigate("/masuk", { replace: true, state: { warning: "Kata sandi berhasil diubah. Silakan masuk kembali." } });
    } catch (error) {
      setErrors(detailKesalahan(error, fields));
    } finally {
      setSending(false);
    }
  }
  return (
    <form onSubmit={simpan} className="admin-card admin-cms-editor">
      <h2>Ubah Kata Sandi</h2>
      {errors.length > 0 && <ul className="admin-alert" role="alert">{errors.map((error) => <li key={error}>{error}</li>)}</ul>}
      <fieldset className="admin-cms-fields" disabled={sending}>
        {[...fields, ["konfirmasi", "Konfirmasi kata sandi baru"]].map(([name, label]) => (
          <div key={name} className="admin-cms-field">
            <label htmlFor={"sandi-" + name}>{label}</label>
            <input id={"sandi-" + name} name={name} type="password" required autoComplete={name === "password_lama" ? "current-password" : "new-password"} />
          </div>
        ))}
      </fieldset>
      <button className="admin-button" type="submit" disabled={sending}>{sending ? "Menyimpan…" : "Ubah Kata Sandi"}</button>
    </form>
  );
}

function TautanModul({ config, user }) {
  const links = config.tautan?.filter(([key]) => boleh(user, key)) || [];
  return links.length > 0 && <div className="admin-form-actions">{links.map(([key, text, query = ""]) =>
    <Link key={key} className="admin-button admin-button-secondary" to={"/kelola/" + key + query}>{text}</Link>)}</div>;
}

function ListCMS({ config, modul, user }) {
  const { summary } = useOutletContext();
  const { state } = useLocation();
  const list = useAdminList("/kelola/" + modul + "/", config.filter?.[0] || "aktif");
  const endpoint = "/kelola/" + modul + "/";
  const dialog = useRef(null);
  const [selected, setSelected] = useState(null);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const filters = [["", "Semua"], ...Object.entries(config.filter?.[1] || { true: "Aktif", false: "Nonaktif" })];
  const showFilter = Boolean(config.filter || config.fields.some(([name]) => name === "aktif"));
  const canEdit = boleh(user, modul, "change");

  async function remove() {
    if (!selected || sending) return;
    setSending(true);
    setError("");
    try {
      await adminApi.delete(endpoint + selected.id + "/");
      dialog.current?.close();
      setNotice("Data berhasil dihapus.");
      if (list.page > 1 && list.data?.results.length === 1) list.setPage(list.page - 1);
      else list.reload();
      summary.reload();
    } catch (requestError) {
      setError(detailKesalahan(requestError, config.fields)[0]);
    } finally {
      setSending(false);
    }
  }

  return (
    <AdminPage title={config.judul} actions={<div className="admin-form-actions">
      <TautanModul config={config} user={user} />
      {boleh(user, modul, "add") && <Link className="admin-button" to={endpoint.slice(0, -1) + "/tambah"}><Plus size={18} aria-hidden="true" /> Tambah</Link>}
    </div>}>
      {(state?.notice || notice) && <AdminNotice key={notice || state.notice} message={notice || state.notice} />}
      <section className="admin-card admin-list">
        <AdminFilters list={list} filters={showFilter ? filters : null} placeholder={"Cari " + config.judul.toLowerCase()} />
        <Feedback loading={list.loading} error={list.error} onRetry={list.reload} empty={list.data?.results.length === 0 && "Tidak ada data yang sesuai."} />
        {list.data?.results.length > 0 && <div className="admin-table-scroll" tabIndex={0} role="region" aria-label={config.judul}>
          <table className="admin-table">
            <thead><tr>{config.foto && <th scope="col">Foto</th>}<th scope="col">Nama</th>
              {config.kolom?.map(([key, label]) => <th key={key} scope="col">{label}</th>)}
              {config.fields.some(([key]) => ["aktif", "is_active"].includes(key)) && <th scope="col">Status</th>}
              {config.fields.some(([key]) => key === "urutan") && <th scope="col">Urutan</th>}
              <th scope="col">Aksi</th></tr></thead>
            <tbody>{list.data.results.map((item) => (
              <tr key={item.id}>
                {config.foto && <td><AdminThumbnail src={gambarSaatIni(item, config.foto) || pratinjauBawaan(item, config.foto, config.fields.find(([key]) => key === config.foto)?.[3])} /></td>}
                <th scope="row">{item[config.nama] || (modul === "hero" ? "Slide " + item.urutan : "—")}</th>
                {config.kolom?.map(([key, , aliases]) => <td key={key}>{typeof item[key] === "boolean"
                  ? <span className={"admin-badge" + (item[key] ? " success" : " warning")}>{item[key] ? (key === "terbit" ? "Terbit" : "Ya") : (key === "terbit" ? "Draf" : "Tidak")}</span>
                  : modul === "agenda" && key === "tanggal" && item.waktu_mulai
                    ? tanggalAdmin(item.waktu_mulai, true) : aliases?.[item[key]] || item[key] || "—"}</td>)}
                {config.fields.some(([key]) => ["aktif", "is_active"].includes(key)) && <td><span className={"admin-badge" + ((item.aktif ?? item.is_active) ? " success" : "")}>
                  {(item.aktif ?? item.is_active) ? "Aktif" : "Nonaktif"}
                </span></td>}
                {config.fields.some(([key]) => key === "urutan") && <td>{item.urutan}</td>}
                <td><div className="admin-row-actions">
                  <Link className="admin-icon-button" to={endpoint + item.id + "/edit"} aria-label={canEdit && !item.is_superuser ? "Edit data" : "Lihat data"}>
                    {canEdit && !item.is_superuser ? <Pencil size={17} aria-hidden="true" /> : <Eye size={17} aria-hidden="true" />}
                  </Link>
                  {!config.tanpaHapus && boleh(user, modul, "delete") && <button type="button" className="admin-icon-button admin-danger-icon"
                    aria-label="Hapus data" onClick={() => { setSelected(item); setError(""); dialog.current.showModal(); }}><Trash2 size={17} aria-hidden="true" /></button>}
                </div></td>
              </tr>
            ))}</tbody>
          </table>
        </div>}
        <Pagination page={list.page} data={list.data} setPage={list.setPage} />
      </section>
      <ConfirmDelete dialog={dialog} title="Hapus Data?" error={error} sending={sending} onDelete={remove}>
        {selected?.[config.nama] || "Entri ini"} akan dihapus.
      </ConfirmDelete>
    </AdminPage>
  );
}

function RecordCMS({ modul, config, user, id, tambah }) {
  const endpoint = "/kelola/" + (config.endpoint || modul) + "/" + (id ? encodeURIComponent(id) + "/" : "");
  const record = useAdminQuery(tambah ? null : endpoint);
  const readonly = !boleh(user, modul, tambah ? "add" : "change") || Boolean(record.data?.is_superuser && modul === "pengguna");
  const section = !config.tunggal ? { label: config.judul, to: "/kelola/" + modul } : null;
  return (
    <AdminPage title={config.tunggal ? config.judul : (tambah ? "Tambah " : readonly ? "Lihat " : "Edit ") + config.judul}
      section={section} actions={section ? <BackLink to={section.to}>Kembali ke Daftar</BackLink> : <TautanModul config={config} user={user} />}>
      {config.keterangan && <p>{config.keterangan}</p>}
      {!tambah && !record.data ? <Feedback loading={record.loading} error={record.error} onRetry={record.reload} />
        : <Editor key={endpoint} modul={modul} config={config} endpoint={endpoint} item={record.data} readonly={readonly} />}
      {modul === "akun" && record.data && <UbahKataSandi />}
    </AdminPage>
  );
}

export default function KelolaCMS({ tambah = false }) {
  const { modul, id } = useParams();
  const { user } = useOutletContext();
  const config = modulCMS[modul];
  if (!config || (config.tunggal && (id || tambah))) return <Navigate to="/kelola" replace />;
  if (!boleh(user, modul, tambah ? "add" : "view")) {
    return <AdminPage title={config.judul}><Feedback error="Izin pengelolaan modul ini diperlukan." /></AdminPage>;
  }
  if (config.tunggal || tambah || id) return <RecordCMS key={modul + (id || "")} modul={modul} config={config} user={user} id={id} tambah={tambah} />;
  return <ListCMS key={modul} config={config} modul={modul} user={user} />;
}
