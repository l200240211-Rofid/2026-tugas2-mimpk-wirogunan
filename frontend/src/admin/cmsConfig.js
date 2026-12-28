import {
  Award, Building2, CalendarDays, Contact, FileImage, GraduationCap, LayoutDashboard,
  Mail, Newspaper, Network, Settings, ShieldUser, UserRound, UsersRound,
} from "lucide-react";
import { gambarFasilitas, gambarProgramUtama } from "../gambarCMS";

const aktif = ["aktif", "Aktif", "check", true];
const urutan = ["urutan", "Urutan tampil", "number", 0];
const gambar = ["gambar", "Foto", "image"];
const sumber = ["sumber", "Tautan sumber", "url", null, true];
const nama = ["nama", "Nama", "text", null, true];
const kategoriPersonel = { kepala: "Kepala Madrasah", guru: "Guru", karyawan: "Karyawan" };
const kategoriProgram = { utama: "Program utama", wajib: "Ekstrakurikuler wajib", pilihan: "Ekstrakurikuler pilihan" };
const kategoriFasilitas = { gedung: "Gedung", pembelajaran: "Pembelajaran", keagamaan: "Keagamaan", kegiatan: "Kegiatan" };
const kategoriPrestasi = { akademik: "Akademik", nonakademik: "Nonakademik" };
const statusAgenda = { terjadwal: "Mendatang", berlangsung: "Berlangsung", selesai: "Selesai", tentatif: "Tentatif" };
const kategoriAgenda = { akademik: "Akademik", keagamaan: "Keagamaan", kegiatan_siswa: "Kegiatan siswa", penerimaan: "Penerimaan murid baru" };

export const modulCMS = {
  profil: {
    judul: "Profil Madrasah", model: "profil", tunggal: true,
    fields: [
      ["nama", "Nama lengkap madrasah", "text", null, true], ["nama_singkat", "Nama singkat", "text", null, true],
      ["jenis", "Jenis organisasi", "choice", { pendidikan: "AUM Pendidikan", PRM: "PRM", kesehatan: "AUM Kesehatan", sosial: "AUM Sosial", ekonomi: "AUM Ekonomi", lainnya: "AUM Lainnya" }, true],
      ["tagline", "Tagline"], ["organisasi_induk", "Organisasi induk"], ["tahun_berdiri", "Tahun berdiri", "number"],
      ["tentang", "Tentang madrasah", "area"], ["sejarah", "Sejarah", "area"], ["selayang_nama", "Judul selayang pandang"],
      ["selayang_deskripsi", "Selayang pandang", "area"], ["foto_selayang", "Foto selayang pandang", "image", "selayang-wirogunan-hd.png"],
      ["gambar_utama", "Foto utama halaman Profil", "image", "gedung-profil.png"],
      ["statistik_1_label", "Label statistik 1"], ["statistik_1_nilai", "Nilai statistik 1", "number"],
      ["statistik_2_label", "Label statistik 2 (mis. siswa)"], ["statistik_2_nilai", "Nilai statistik 2", "number"],
      ["statistik_3_label", "Label statistik 3 (mis. pendidik)"], ["statistik_3_nilai", "Nilai statistik 3", "number"],
      ["statistik_4_label", "Label statistik 4 (mis. tenaga kependidikan)"], ["statistik_4_nilai", "Nilai statistik 4", "number"],
    ],
  },
  sambutan: {
    judul: "Sambutan", model: "profil", endpoint: "profil", tunggal: true,
    keterangan: "Nama, gelar, jabatan, dan foto Kepala Madrasah diambil dari personel aktif dengan kategori Kepala Madrasah.",
    tautan: [["guru-karyawan", "Kelola Kepala Madrasah", "?status=kepala"]],
    fields: [
      ["sambutan_kepala", "Teks sambutan Kepala Madrasah", "area"],
      ["nama_ketua_prm", "Nama Ketua PRM"], ["foto_ketua_prm", "Foto Ketua PRM", "portrait"],
      ["sambutan_prm", "Teks sambutan Ketua PRM", "area"],
    ],
  },
  "visi-misi": {
    judul: "Visi dan Misi", model: "profil", endpoint: "profil", tunggal: true,
    fields: [["visi", "Visi", "area"], ["misi", "Misi (satu butir per baris)", "area"]],
  },
  struktur: {
    judul: "Struktur Organisasi", model: "jabatanorganisasi", nama: "nama", foto: "foto",
    fields: [
      ["nama", "Jabatan", "text", null, true], ["pengurus", "Personel terdaftar", "lookup", "pengurus"],
      ["nama_tampil", "Nama tanpa entri personel"], ["foto", "Foto", "portrait"],
      ["atasan", "Atasan", "lookup", "struktur"], urutan, aktif,
    ],
  },
  "guru-karyawan": {
    judul: "Guru dan Karyawan", model: "pengurus", nama: "nama", foto: "foto",
    kolom: [["gelar", "Gelar"], ["jabatan", "Jabatan"], ["kategori", "Kategori", kategoriPersonel]],
    filter: ["kategori", kategoriPersonel],
    fields: [nama, ["gelar", "Gelar"], ["jabatan", "Jabatan", "text", null, true], ["kategori", "Kategori", "choice", kategoriPersonel, true],
      ["periode", "Periode"], ["foto", "Foto", "portrait"], ["pimpinan", "Termasuk pimpinan", "check"], urutan, aktif],
  },
  program: {
    judul: "Program", model: "layanan", nama: "nama", foto: "gambar",
    kolom: [["kategori", "Kategori", kategoriProgram], ["unggulan", "Unggulan"]], filter: ["kategori", kategoriProgram],
    fields: [
      nama, ["slug", "Slug otomatis", "read"], ["ringkasan", "Ringkasan", "area", null, true],
      ["deskripsi", "Deskripsi", "area", null, true], ["gambar", "Foto program", "image", gambarProgramUtama],
      ["kategori", "Kategori", "choice", kategoriProgram, true],
      ["ikon", "Ikon", "choice", { buku: "Buku", sekolah: "Sekolah", piala: "Piala", kalender: "Kalender", seni: "Seni", olahraga: "Olahraga", bahasa: "Bahasa" }],
      ["unggulan", "Tampilkan di Program Unggulan Beranda", "check"], urutan, aktif,
    ],
  },
  fasilitas: {
    judul: "Fasilitas", model: "fasilitas", nama: "nama", foto: "gambar", tautan: [["galeri-fasilitas", "Galeri Madrasah"]],
    filter: ["kategori", kategoriFasilitas], kolom: [["kategori", "Kategori", kategoriFasilitas], ["tampil_beranda", "Beranda"]],
    fields: [nama, ["gambar", "Foto fasilitas", "image", gambarFasilitas], ["deskripsi", "Deskripsi kartu", "area", null, true], ["deskripsi_katalog", "Deskripsi katalog", "area"],
      ["kategori", "Kategori", "choice", kategoriFasilitas, true], ["jumlah", "Jumlah", "number"], ["kapasitas", "Kapasitas", "number"],
      ["kelengkapan", "Kelengkapan", "area"], sumber, urutan, aktif, ["tampil_beranda", "Tampil di Beranda", "check", true]],
  },
  "galeri-fasilitas": {
    judul: "Galeri Madrasah", model: "fotogalerifasilitas", nama: "caption", foto: "gambar", induk: "fasilitas",
    fields: [["caption", "Keterangan foto", "text", null, true], ["slug", "Slug", "text", null, true], gambar, ["ilustrasi", "Ilustrasi", "check"], urutan],
  },
  prestasi: {
    judul: "Prestasi", model: "prestasi", nama: "judul", foto: "gambar",
    filter: ["kategori", kategoriPrestasi], kolom: [["kategori", "Kategori", kategoriPrestasi], ["tanggal", "Tanggal"], ["terbit", "Publikasi"]],
    fields: [
      ["judul", "Judul prestasi", "text", null, true], ["peserta", "Nama siswa atau tim (internal)"], ["kelas", "Kelas (internal)"],
      ["kompetisi", "Nama kompetisi"], ["peringkat", "Peringkat / penghargaan", "text", null, true], ["tingkat", "Tingkat kompetisi"],
      ["kategori", "Kategori", "choice", kategoriPrestasi], ["tanggal", "Tanggal kegiatan", "date"],
      ["tanggal_selesai", "Tanggal selesai", "date"], ["jenis_tanggal", "Jenis tanggal", "choice", { lomba: "Lomba", publikasi: "Publikasi" }],
      ["deskripsi", "Deskripsi", "area"], gambar, sumber, urutan, ["terbit", "Publikasikan", "check"], ["diarsipkan", "Arsipkan", "check"],
    ],
  },
  agenda: {
    judul: "Agenda", model: "agenda", nama: "nama_kegiatan", foto: "gambar",
    filter: ["status", statusAgenda], kolom: [["tanggal", "Mulai"], ["tempat", "Lokasi"], ["status", "Status", statusAgenda]],
    fields: [
      ["nama_kegiatan", "Nama kegiatan", "text", null, true], ["ringkasan", "Ringkasan", "area"], ["keterangan", "Deskripsi", "area"],
      ["tanggal", "Tanggal mulai", "date"], ["tanggal_selesai", "Tanggal selesai", "date"],
      ["waktu_mulai", "Waktu mulai (WIB)", "datetime-local"], ["waktu_selesai", "Waktu selesai (WIB)", "datetime-local"],
      ["tempat", "Lokasi"], ["kategori", "Kategori", "choice", kategoriAgenda], ["status", "Status kegiatan", "choice", statusAgenda, true],
      ["periode", "Periode (untuk jadwal tentatif)"], gambar, ["prioritas_beranda", "Prioritas di Beranda", "number"], ["diarsipkan", "Arsipkan", "check"],
    ],
  },
  spmb: {
    judul: "Informasi & Brosur SPMB", izin: "kelola_spmb", tunggal: true,
    fields: [
      ["tahun_spmb", "Tahun ajaran", "text", null, true], ["judul_spmb", "Judul informasi", "text", null, true],
      ["deskripsi_spmb", "Deskripsi", "area"], ["tanggal_buka_spmb", "Tanggal pembukaan", "date"],
      ["status_spmb", "Status pendaftaran", "choice", { dibuka: "Dibuka", ditutup: "Ditutup", informasi: "Informasi" }, true],
      ["brosur_depan", "Brosur sisi depan", "image", "brosur-spmb-depan.jpg"],
      ["brosur_belakang", "Brosur sisi belakang", "image", "brosur-spmb-belakang.jpg"],
      ["petugas_spmb_1", "Nama petugas pertama"], ["whatsapp_spmb_1", "WhatsApp petugas pertama", "whatsapp"],
      ["petugas_spmb_2", "Nama petugas kedua"], ["whatsapp_spmb_2", "WhatsApp petugas kedua", "whatsapp"],
      ["catatan_spmb", "Informasi tambahan", "area"],
    ],
  },
  kontak: {
    judul: "Kontak & Media Sosial", izin: "kelola_kontak", tunggal: true, tautan: [["tautan", "Kelola Tautan Terkait"]],
    fields: [
      ["email", "Email madrasah", "email"], ["alamat", "Alamat lengkap", "area"], ["lokasi_singkat", "Lokasi singkat di topbar"],
      ["jam_layanan", "Jam operasional"], ["telepon", "Telepon"], ["whatsapp", "WhatsApp madrasah", "whatsapp"],
      ...["instagram", "facebook", "tiktok", "youtube"].map((name) => [name, name[0].toUpperCase() + name.slice(1), "url"]),
      ["peta_putra", "Tautan Google Maps Gedung Putra", "url"], ["peta_putri", "Tautan Google Maps Gedung Putri", "url"],
      ["foto_putra", "Foto Gedung Putra", "image", "gedung-putra.png"], ["foto_putri", "Foto Gedung Putri", "image", "gedung-putri2.jpg"],
    ],
  },
  tautan: {
    judul: "Tautan Terkait", model: "tautan", induk: "kontak", nama: "nama", kolom: [["url", "Tautan"]],
    fields: [nama, ["url", "URL", "url", null, true], urutan],
  },
  pengaturan: {
    judul: "Pengaturan Website", izin: "kelola_website", tunggal: true,
    fields: [
      ["logo", "Logo madrasah", "image", "logo hijau.png"], ["favicon", "Favicon", "image", "logo hijau.png"],
      ["judul_website", "Judul website", "text", null, true], ["meta_deskripsi", "Meta description"],
      ["deskripsi_footer", "Deskripsi footer", "area"], ["copyright_footer", "Informasi copyright"],
      ["disclaimer_tambahan", "Tambahan disclaimer", "area"], ["akreditasi", "Informasi akreditasi"], ["bukti_akreditasi", "Tautan bukti resmi", "url"],
    ],
  },
  hero: {
    judul: "Slider Beranda", model: "heroslide", nama: "judul", foto: "gambar",
    keterangan: "Foto slider tampil di beranda. Kelola foto utama halaman Profil dari menu Profil Madrasah.",
    fields: [["gambar", "Foto slider", "image"], ["judul", "Judul"], ["subtitle", "Subtitle"], urutan, aktif],
  },
  akun: {
    judul: "Pengaturan Akun", tunggal: true,
    fields: [
      ["username", "Username", "text", null, true], ["first_name", "Nama depan"], ["last_name", "Nama belakang"],
      ["email", "Email", "email"], ["is_superuser", "Hak akses", "role"],
    ],
  },
  pengguna: {
    judul: "Manajemen Pengguna", superuser: true, nama: "username", tanpaHapus: true, tautan: [["grup", "Kelola Grup"]],
    kolom: [["first_name", "Nama"], ["email", "Email"]], filter: ["is_active", { true: "Aktif", false: "Nonaktif" }],
    fields: [
      ["username", "Username", "text", null, true], ["first_name", "Nama depan"], ["last_name", "Nama belakang"],
      ["email", "Email", "email"], ["is_active", "Akun aktif", "check", true], ["groups", "Grup", "multi", "grup"],
      ["user_permissions", "Izin tambahan", "multi", "izin"], ["password", "Kata sandi awal / reset", "password"],
    ],
  },
  grup: {
    judul: "Grup Pengurus", superuser: true, induk: "pengguna", nama: "name",
    fields: [["name", "Nama grup", "text", null, true], ["permissions", "Izin grup", "multi", "izin"]],
  },
};

export function boleh(user, modul, aksi = "view") {
  if (!user) return false;
  if (user.is_superuser) return true;
  const config = modulCMS[modul] || { model: modul };
  if (config.superuser) return false;
  if (modul === "akun") return true;
  return user.izin?.includes("website." + (config.izin || aksi + "_" + config.model));
}

export const kelompokMenu = [
  ["Menu utama", [["", "Dashboard", LayoutDashboard]]],
  ["Kelola madrasah", [
    ["profil", "Profil Madrasah", Building2], ["sambutan", "Sambutan", UserRound],
    ["visi-misi", "Visi dan Misi", FileImage], ["struktur", "Struktur Organisasi", Network],
    ["guru-karyawan", "Guru dan Karyawan", UsersRound], ["program", "Program", GraduationCap], ["fasilitas", "Fasilitas", Building2],
  ]],
  ["Publikasi", [
    ["hero", "Slider Beranda", FileImage], ["galeri-fasilitas", "Galeri Madrasah", FileImage],
    ["berita", "Berita", Newspaper], ["prestasi", "Prestasi", Award], ["agenda", "Agenda", CalendarDays],
    ["spmb", "SPMB", FileImage], ["pesan", "Pesan Masuk", Mail],
  ]],
  ["Pengaturan", [
    ["kontak", "Kontak & Media Sosial", Contact], ["pengaturan", "Pengaturan Website", Settings],
    ["akun", "Pengaturan Akun", UserRound], ["pengguna", "Manajemen Pengguna", ShieldUser],
  ]],
];
