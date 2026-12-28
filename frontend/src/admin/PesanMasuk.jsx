import { useEffect, useState } from "react";
import { CheckCheck, ChevronRight, Mail } from "lucide-react";
import { Link, useLocation, useOutletContext, useParams } from "react-router-dom";
import { AdminPage, BackLink, Feedback, Pagination, PesanStatus } from "./AdminParts";
import tanggalAdmin from "./tanggalAdmin";
import AdminFilters from "./AdminFilters";
import useAdminList from "./useAdminList";
import useAdminQuery from "./useAdminQuery";
import { adminApi } from "./adminSession";
import { boleh } from "./cmsConfig";

const bagian = { label: "Pesan Masuk", to: "/kelola/pesan" };
const filters = [["", "Semua"], ["baru", "Belum Dibaca"], ["dibaca", "Sudah Dibaca"]];

export default function PesanMasuk() {
  const { summary, user } = useOutletContext();
  const { search } = useLocation();
  const list = useAdminList("/kelola/pesan/", "status", { live: boleh(user, "pesan") });
  const { page, setPage, error } = list;
  const count = summary.data?.pesan_baru;

  useEffect(() => {
    if (page > 1 && error?.response?.status === 404) setPage(1);
  }, [page, setPage, error]);

  if (!boleh(user, "pesan")) return <AdminPage title="Pesan Masuk"><Feedback error="Izin membaca pesan diperlukan." /></AdminPage>;

  return (
    <AdminPage title="Pesan Masuk" subtitle="Pesan masyarakat yang dikirim melalui formulir Kontak."
      actions={Number.isInteger(count) && <span className="admin-badge new">{count} belum dibaca</span>}>
      <section className="admin-card admin-list">
        <AdminFilters list={list} filters={filters} placeholder="Cari pesan" />
        <Feedback loading={list.loading} error={list.error} onRetry={list.reload}
          empty={list.data?.results.length === 0 && "Tidak ada pesan yang sesuai."} />
        {list.data?.results.length > 0 && (
          <div className="admin-table-scroll" tabIndex={0} role="region" aria-label="Tabel pesan masuk">
            <table className="admin-table admin-message-table">
              <thead><tr><th scope="col">Pengirim</th><th scope="col">Pesan</th><th scope="col">Waktu</th>
                <th scope="col">Status</th><th scope="col">Aksi</th></tr></thead>
              <tbody>
                {list.data.results.map((item) => (
                  <tr key={item.id}>
                    <th scope="row">{item.nama}<small>{item.email}</small></th>
                    <td className="admin-table-message"><strong>{item.subjek || "Tanpa subjek"}</strong><small>{item.pesan}</small></td>
                    <td>{tanggalAdmin(item.waktu_kirim, true)}</td><td><PesanStatus dibaca={item.sudah_dibaca} /></td>
                    <td><Link className="admin-icon-button" to={`${item.id}`} state={{ search }} aria-label={`Lihat pesan dari ${item.nama}`}>
                      <ChevronRight size={20} aria-hidden="true" />
                    </Link></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={list.page} data={list.data} setPage={list.setPage} />
      </section>
    </AdminPage>
  );
}

function IsiPesan({ item, endpoint, reload }) {
  const { summary, user } = useOutletContext();
  const [pembaruan, setPembaruan] = useState(null);
  const sudahDibaca = pembaruan?.sebelum === item ? pembaruan.sudah_dibaca : item.sudah_dibaca;
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  async function tandai() {
    if (sending) return;
    setSending(true);
    setError("");
    try {
      const { data } = await adminApi.patch(endpoint, { sudah_dibaca: true });
      setPembaruan({ sebelum: item, sudah_dibaca: data.sudah_dibaca });
      reload();
      summary.reload();
    } catch {
      setError("Status pesan gagal diperbarui. Coba lagi.");
    } finally {
      setSending(false);
    }
  }

  return (
    <article className="admin-card admin-message-detail">
      <div className="admin-card-heading">
        <h2>{item.subjek || "Tanpa subjek"}</h2><PesanStatus dibaca={sudahDibaca} />
      </div>
      <dl className="admin-message-meta">
        <div><dt>Pengirim</dt><dd>{item.nama}</dd></div>
        <div><dt>Email</dt><dd><a className="admin-text-link" href={`mailto:${item.email}`}><Mail size={16} aria-hidden="true" />{item.email}</a></dd></div>
        <div><dt>Waktu masuk</dt><dd>{tanggalAdmin(item.waktu_kirim, true)} WIB</dd></div>
      </dl>
      <p className="admin-message-body">{item.pesan}</p>
      {error && <p className="admin-alert" role="alert">{error}</p>}
      {!sudahDibaca && boleh(user, "pesan", "change") && (
        <button className="admin-button" type="button" disabled={sending} onClick={tandai}>
          <CheckCheck size={19} aria-hidden="true" /> {sending ? "Memperbarui…" : "Tandai Sudah Dibaca"}
        </button>
      )}
    </article>
  );
}

export function DetailPesan() {
  const { id } = useParams();
  const { state } = useLocation();
  const { user } = useOutletContext();
  const endpoint = `/kelola/pesan/${encodeURIComponent(id)}/`;
  const query = useAdminQuery(endpoint, { live: boleh(user, "pesan") });
  return (
    <AdminPage title="Detail Pesan" section={bagian}
      actions={<BackLink to={{ pathname: bagian.to, search: state?.search }}>Kembali ke Pesan Masuk</BackLink>}>
      {query.data ? <IsiPesan key={id} item={query.data} endpoint={endpoint} reload={query.reload} />
        : <Feedback loading={query.loading} error={query.error} onRetry={query.reload} />}
    </AdminPage>
  );
}
