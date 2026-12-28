import { useEffect } from "react";
import { kontakMadrasah } from "./contactDetails";
import { useProfilPublik } from "./profilPublik";

const metadata = {
  beranda: {
    deskripsi: "Jelajahi profil, program pendidikan, fasilitas, berita, agenda, dan informasi pendaftaran MIM PK Wirogunan di Kartasura, Sukoharjo.",
  },
  profil: {
    judul: "Profil Madrasah",
    deskripsi: "Kenali sejarah, visi, misi, dan identitas MIM PK Wirogunan.",
  },
  sambutan: {
    judul: "Sambutan Kepala Madrasah",
    deskripsi: "Baca sambutan Kepala Madrasah MIM PK Wirogunan kepada siswa, orang tua, dan masyarakat.",
  },
  struktur: {
    judul: "Struktur Organisasi",
    deskripsi: "Lihat struktur organisasi dan kepengurusan MIM PK Wirogunan.",
  },
  guru: {
    judul: "Profil Guru dan Karyawan",
    deskripsi: "Kenali pimpinan, guru, dan karyawan MIM PK Wirogunan.",
  },
  program: {
    judul: "Program",
    deskripsi: "Kenali program unggulan, pembelajaran, tahfidz Al-Qur’an, dan ekstrakurikuler di MIM PK Wirogunan.",
  },
  fasilitas: {
    judul: "Fasilitas",
    deskripsi: "Lihat ruang belajar, sarana pendukung, dan galeri fasilitas MIM PK Wirogunan.",
  },
  berita: {
    judul: "Berita",
    deskripsi: "Baca berita, kegiatan, dan pengumuman terbaru dari MIM PK Wirogunan.",
  },
  prestasi: {
    judul: "Prestasi",
    deskripsi: "Telusuri prestasi akademik dan nonakademik MIM PK Wirogunan.",
  },
  agenda: {
    judul: "Agenda",
    deskripsi: "Lihat jadwal dan informasi kegiatan MIM PK Wirogunan.",
  },
  kontak: {
    judul: "Kontak",
    deskripsi: "Hubungi MIM PK Wirogunan, temukan lokasi madrasah, dan lihat brosur serta kontak pendaftaran SPMB.",
  },
  masuk: {
    judul: "Login Admin",
    deskripsi: "Halaman masuk pengurus website MIM PK Wirogunan.",
  },
  kelola: {
    judul: "Dashboard",
    deskripsi: "Halaman dashboard pengelolaan website MIM PK Wirogunan.",
  },
  tidakDitemukan: {
    judul: "Halaman Tidak Ditemukan",
    deskripsi: "Halaman yang Anda cari tidak tersedia di website MIM PK Wirogunan.",
  },
};

function ringkasDeskripsi(teks) {
  const deskripsi = teks.replace(/\s+/g, " ").trim();
  if (deskripsi.length <= 155) return deskripsi;

  const potongan = deskripsi.slice(0, 154);
  const spasiTerakhir = potongan.lastIndexOf(" ");
  return `${spasiTerakhir > 0 ? potongan.slice(0, spasiTerakhir) : potongan}…`;
}

export default function usePageMetadata(halaman, judulKonten, deskripsiKonten) {
  const profil = useProfilPublik();
  const bawaan = metadata[halaman];
  const judul = judulKonten?.trim() || bawaan.judul;
  const namaWebsite = profil?.judul_website || kontakMadrasah.nama;
  const title = judul ? `${judul} | ${namaWebsite}` : namaWebsite;
  const description = ringkasDeskripsi(deskripsiKonten?.trim() || (halaman === "beranda" && profil?.meta_deskripsi) || bawaan.deskripsi);

  useEffect(() => {
    document.title = title;
    document.querySelector('meta[name="description"]').content = description;
  }, [title, description]);
}
