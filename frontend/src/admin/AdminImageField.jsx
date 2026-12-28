import { useEffect, useId, useRef, useState } from "react";
import { ImageIcon, Trash2, Upload } from "lucide-react";
import { ConfirmDelete } from "./AdminParts";

export default function AdminImageField({ id, name, value, fallback }) {
  const input = useRef(null);
  const dialog = useRef(null);
  const info = useId();
  const [preview, setPreview] = useState("");
  const [removing, setRemoving] = useState(false);
  const [failed, setFailed] = useState("");
  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);
  const src = preview || (!removing && (value || fallback));

  function remove() {
    input.current.value = "";
    setPreview("");
    setRemoving(true);
    dialog.current.close();
  }

  return (
    <div className="admin-image-field">
      <div className="admin-image-preview">
        {src && src !== failed ? <img src={src} alt="Pratinjau gambar" onError={() => setFailed(src)} />
          : <span><ImageIcon size={24} aria-hidden="true" /> {src ? "Pratinjau tidak tersedia" : "Gambar belum tersedia"}</span>}
      </div>
      <input ref={input} id={id} name={name} type="file" aria-describedby={info} hidden
        accept=".png,.jpg,.jpeg,.webp,.gif,.avif,.ico"
        onChange={(event) => {
          const file = event.target.files[0];
          setPreview(file ? URL.createObjectURL(file) : "");
          if (file) setRemoving(false);
        }} />
      {removing && <input type="hidden" name={"hapus_" + name} value="1" />}
      <div className="admin-form-actions">
        <button type="button" className="admin-button admin-button-secondary"
          onClick={() => input.current.click()} aria-describedby={info}>
          <Upload size={17} aria-hidden="true" /> {src ? "Ganti Foto" : "Unggah Foto"}
        </button>
        {src && <button type="button" className="admin-button admin-button-danger"
          onClick={() => dialog.current.showModal()}>
          <Trash2 size={17} aria-hidden="true" /> Hapus Foto
        </button>}
        {removing && <button type="button" className="admin-button admin-button-secondary"
          onClick={() => setRemoving(false)}>Batalkan Penghapusan</button>}
      </div>
      <small id={info}>JPG, PNG, WebP, GIF, AVIF, atau ICO. Maksimal 12 MB.</small>
      {(preview || removing) && <p role="status">{removing ? "Gambar akan dihapus saat formulir disimpan." : "Pratinjau baru. Simpan formulir untuk menerapkan."}</p>}
      <ConfirmDelete dialog={dialog} title="Hapus Foto?" onDelete={remove} confirmLabel="Tandai untuk Dihapus">
        Gambar ini akan dikosongkan saat formulir disimpan. Entri dan isinya tetap tersimpan.
      </ConfirmDelete>
    </div>
  );
}
