import { gambarBawaan } from "../gambarCMS";
import { ArrowRight, Award, CalendarDays, FileImage, GraduationCap, Mail, Newspaper, Plus, UsersRound } from "lucide-react";
import { Link, useOutletContext } from "react-router-dom";
import { AdminPage, AdminThumbnail, BeritaStatus, Feedback, PesanStatus } from "./AdminParts";
import tanggalAdmin from "./tanggalAdmin";
import { boleh } from "./cmsConfig";

const statistik = [
  ["total_berita", "Total Berita", Newspaper, "blue"],
  ["total_prestasi", "Total Prestasi", Award, "gold"],
  ["total_agenda", "Total Agenda", CalendarDays, "green"],
  ["total_personel", "Guru dan Karyawan", UsersRound, "purple"],
  ["total_program", "Total Program", GraduationCap, "blue"],
  ["pesan_baru", "Pesan Belum Dibaca", Mail, "purple"],
];
const aksesCepat = [
  ["berita", "Tambah Berita", "tambah", Plus],
  ["prestasi", "Tambah Prestasi", "tambah", Award],
  ["agenda", "Tambah Agenda", "tambah", CalendarDays],
  ["spmb", "Ganti Brosur SPMB", "", FileImage],
];

export default function Dashboard() {
  const { user, summary } = useOutletContext();
  const data = summary.data;
  const fotoBrosur = data?.spmb?.brosur_depan || gambarBawaan(data?.spmb, "brosur_depan", "brosur-spmb-depan.jpg");
  const pintasan = aksesCepat.filter(([modul, , path]) => boleh(user, modul, path ? "add" : "change"));

  return (
    <AdminPage title="Dashboard">
      <section className="admin-welcome">
        <h2>Selamat datang, {user.nama || user.username}!</h2>
        <p>Kelola informasi dan perkembangan website madrasah dalam satu tempat.</p>
      </section>
      {!data ? <Feedback loading={summary.loading} error={summary.error} onRetry={summary.reload} /> : (
        <>
          <div className="admin-stats">
            {statistik.map(([key, label, Icon, color]) => (
              <article className="admin-card admin-stat" key={key}>
                <span className="admin-stat-icon" data-color={color}><Icon size={22} aria-hidden="true" /></span>
                <div><strong>{data[key]?.toLocaleString("id-ID") ?? "—"}</strong><span>{label}</span></div>
              </article>
            ))}
          </div>
          <div className="admin-dashboard-grid admin-dashboard-shortcuts">
            {pintasan.length > 0 && (
              <section className="admin-card admin-recent">
                <h2>Akses Cepat</h2>
                <div className="admin-quick-links">
                  {pintasan.map(([modul, label, path, Icon]) =>
                    <Link key={modul} to={"/kelola/" + modul + (path ? "/" + path : "")} className="admin-button admin-button-secondary">
                      <Icon size={17} aria-hidden="true" />{label}
                    </Link>)}
                </div>
              </section>
            )}
            <section className="admin-card admin-recent">
              <div className="admin-card-heading"><h2>Informasi SPMB</h2></div>
              {data.spmb ? (
                <div className="admin-spmb-summary">
                  {fotoBrosur ? <img src={fotoBrosur} alt="Sisi depan brosur SPMB" /> : <p>Brosur depan belum tersedia.</p>}
                  <div><strong>{data.spmb.tahun_spmb}</strong><p>{{ dibuka: "Pendaftaran dibuka", ditutup: "Pendaftaran ditutup", informasi: "Informasi pendaftaran" }[data.spmb.status_spmb]}</p>
                    {boleh(user, "spmb", "change") && <Link className="admin-text-link" to="/kelola/spmb">Ganti Brosur <ArrowRight size={16} aria-hidden="true" /></Link>}
                  </div>
                </div>
              ) : <Feedback empty="Informasi SPMB belum tersedia." />}
            </section>
          </div>
          <div className="admin-dashboard-grid">
            {boleh(user, "berita") && <section className="admin-card admin-recent" aria-labelledby="admin-berita-terbaru">
              <div className="admin-card-heading">
                <h2 id="admin-berita-terbaru">Berita Terbaru</h2>
                {boleh(user, "berita", "add") && <Link className="admin-button" to="/kelola/berita/tambah"><Plus size={18} aria-hidden="true" /> Tambah Berita</Link>}
              </div>
              {data.berita_terbaru.length === 0 && <Feedback empty="Belum ada berita." />}
              <ul className="admin-recent-list">
                {data.berita_terbaru.map((item) => (
                  <li key={item.id}>
                    <Link to={boleh(user, "berita", "change") ? `/kelola/berita/${item.id}/edit` : "/kelola/berita"}>
                      <AdminThumbnail src={item.gambar_sampul} />
                      <span className="admin-preview-text"><strong>{item.judul}</strong><small>{tanggalAdmin(item.tanggal_terbit)}</small></span>
                      <BeritaStatus item={item} />
                    </Link>
                  </li>
                ))}
              </ul>
              <Link className="admin-text-link" to="/kelola/berita">Lihat Semua Berita <ArrowRight size={16} aria-hidden="true" /></Link>
            </section>}
            {boleh(user, "pesan") && <section className="admin-card admin-recent" aria-labelledby="admin-pesan-terbaru">
              <div className="admin-card-heading"><h2 id="admin-pesan-terbaru">Pesan Terbaru</h2></div>
              {data.pesan_terbaru.length === 0 && <Feedback empty="Belum ada pesan masuk." />}
              <ul className="admin-recent-list">
                {data.pesan_terbaru.map((item) => (
                  <li key={item.id}>
                    <Link to={`/kelola/pesan/${item.id}`}>
                      <span className="admin-preview-text"><strong>{item.subjek || item.nama}</strong>
                        <small>{item.nama} · {tanggalAdmin(item.waktu_kirim, true)}</small></span>
                      <PesanStatus dibaca={item.sudah_dibaca} />
                    </Link>
                  </li>
                ))}
              </ul>
              <Link className="admin-text-link" to="/kelola/pesan">Lihat Semua Pesan <ArrowRight size={16} aria-hidden="true" /></Link>
            </section>}
          </div>
        </>
      )}
    </AdminPage>
  );
}
