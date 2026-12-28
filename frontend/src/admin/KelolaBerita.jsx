import { useRef, useState } from "react";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { Link, useLocation, useOutletContext } from "react-router-dom";
import { AdminNotice, AdminPage, AdminThumbnail, BeritaStatus, ConfirmDelete, Feedback, Pagination } from "./AdminParts";
import tanggalAdmin from "./tanggalAdmin";
import AdminFilters from "./AdminFilters";
import { adminApi } from "./adminSession";
import useAdminList from "./useAdminList";
import { boleh } from "./cmsConfig";

const filters = [["", "Semua"], ["terbit", "Terbit"], ["draf", "Draf"]];

export default function KelolaBerita() {
  const { summary, user } = useOutletContext();
  const { state } = useLocation();
  const list = useAdminList("/kelola/berita/");
  const dialog = useRef(null);
  const [selected, setSelected] = useState(null);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  function konfirmasi(item) {
    setSelected(item);
    setError("");
    dialog.current.showModal();
  }

  async function hapus() {
    if (sending || !selected) return;
    setSending(true);
    setError("");
    try {
      await adminApi.delete(`/kelola/berita/${selected.id}/`);
      dialog.current?.close();
      setNotice("Berita berhasil dihapus.");
      if (list.page > 1 && list.data?.results.length === 1) list.setPage(list.page - 1);
      else list.reload();
      summary.reload();
    } catch {
      setError("Berita gagal dihapus. Muat ulang daftar atau coba lagi.");
    } finally {
      setSending(false);
    }
  }

  if (!boleh(user, "berita")) return <AdminPage title="Kelola Berita"><Feedback error="Izin membaca berita diperlukan." /></AdminPage>;
  const canEdit = boleh(user, "berita", "change");

  return (
    <AdminPage title="Kelola Berita" subtitle="Cari, perbarui, dan publikasikan berita madrasah."
      actions={boleh(user, "berita", "add") && <Link className="admin-button" to="tambah"><Plus size={18} aria-hidden="true" /> Tambah Berita</Link>}>
      {(notice || state?.notice) && <AdminNotice key={notice || state.notice} message={notice || state.notice} />}
      <section className="admin-card admin-list">
        <AdminFilters list={list} filters={filters} placeholder="Cari berita" />
        <Feedback loading={list.loading} error={list.error} onRetry={list.reload}
          empty={list.data?.results.length === 0 && "Tidak ada berita yang sesuai."} />
        {list.data?.results.length > 0 && (
          <div className="admin-table-scroll" tabIndex={0} role="region" aria-label="Tabel berita">
            <table className="admin-table">
              <thead><tr><th scope="col">Sampul</th><th scope="col">Judul</th><th scope="col">Tanggal</th>
                <th scope="col">Status</th><th scope="col">Aksi</th></tr></thead>
              <tbody>
                {list.data.results.map((item) => (
                  <tr key={item.id}>
                    <td><AdminThumbnail src={item.gambar_sampul} /></td>
                    <th scope="row">{canEdit ? <Link to={`${item.id}/edit`}>{item.judul}</Link> : item.judul}</th>
                    <td>{tanggalAdmin(item.tanggal_terbit)}</td><td><BeritaStatus item={item} /></td>
                    <td><div className="admin-row-actions">
                      {canEdit && <Link className="admin-icon-button" to={`${item.id}/edit`} aria-label={`Edit ${item.judul}`}>
                        <Pencil size={17} aria-hidden="true" />
                      </Link>}
                      {boleh(user, "berita", "delete") && <button className="admin-icon-button admin-danger-icon" type="button" onClick={() => konfirmasi(item)}
                        aria-label={`Hapus ${item.judul}`}><Trash2 size={17} aria-hidden="true" /></button>}
                    </div></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={list.page} data={list.data} setPage={list.setPage} />
      </section>
      <ConfirmDelete dialog={dialog} title="Hapus Berita?" error={error} sending={sending} onDelete={hapus} confirmLabel="Hapus Berita">
        Berita “{selected?.judul}” akan dihapus secara permanen.
      </ConfirmDelete>
    </AdminPage>
  );
}
