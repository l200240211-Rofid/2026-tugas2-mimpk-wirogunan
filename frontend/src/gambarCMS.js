const gambarKatalog = {
  "ruang-kelas": "ruang-kelas.png",
  "gedung-putra": "gedung-putra.png",
  "gedung-putri": "gedung-putri.jpg",
  "laboratorium-komputer": "lab-komputer.png",
  masjid: "masjid.png",
  "aula-sekolah": "aula.png",
};

const gambarProgram = {
  "tahfidz-al-quran": "program-tahfidz.png",
  "quran-camp": "program-quran-camp.png",
};

export function asetGambar(file) {
  if (!file || file.startsWith("//")) return "";
  if (file.startsWith("/") || /^https?:\/\//i.test(file)) return file;
  return import.meta.env.BASE_URL + file;
}

export function gambarGaleri(item) {
  if (!item?.url_media) return item?.gambar || "";
  // Docker serves the API and media on the same origin. A separate Vite dev server
  // uses the origin of the configured API for URLs relative to the storage.
  const api = new URL(import.meta.env.VITE_API_URL || "/", window.location.origin);
  return new URL(item.url_media, api.origin).href;
}

export function gambarBawaan(item, field, file) {
  return !item || item.gambar_disembunyikan?.includes(field) ? "" : asetGambar(file);
}

export function gambarFasilitas(item) {
  return gambarKatalog[item?.slug];
}

export function gambarProgramUtama(item) {
  return gambarProgram[item?.slug];
}
