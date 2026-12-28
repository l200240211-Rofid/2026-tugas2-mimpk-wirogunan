export const kontakMadrasah = {
  nama: "MIM PK Wirogunan",
  alamat: "Kranggan Kulon, Wirogunan, Kartasura, Sukoharjo",
  email: "mimpkwirogunan@gmail.com",
  hariLayanan: "Senin - Kamis",
  jamLayanan: "07.00 - 15.00 WIB",
  tahunSpmb: "2027/2028",
};

export const gedungMadrasah = [
  {
    nomor: "I",
    nama: "Gedung Putra",
    foto: "gedung-putra.png",
    // Posisi sementara berdasarkan kamera Street View.
    koordinat: [-7.5458976, 110.7300098],
  },
  {
    nomor: "II",
    nama: "Gedung Putri",
    foto: "gedung-putri2.jpg",
    koordinat: [-7.5458359, 110.7302444],
  },
];

const pusatKawasan = gedungMadrasah[0].koordinat.map((nilai, indeks) =>
  ((nilai + gedungMadrasah[1].koordinat[indeks]) / 2).toFixed(8),
);

export const petaBeranda = `https://maps.google.com/maps?q=${gedungMadrasah[1].koordinat.join(",")}&z=18&output=embed`;
export const petaKontak = `https://maps.google.com/maps?ll=${pusatKawasan.join(",")}&z=19&output=embed`;

export function petunjukArah(koordinat) {
  return `https://www.google.com/maps/dir/?api=1&destination=${koordinat.join(",")}`;
}

export function petaDariTautan(tautan, fallback) {
  if (!tautan) return fallback;
  const url = new URL(tautan);
  if (!["www.google.com", "maps.google.com", "google.com"].includes(url.hostname)) return fallback;
  if (url.pathname === "/maps/embed") {
    url.protocol = "https:";
    return url.href;
  }
  const tujuan = url.searchParams.get("destination") || url.searchParams.get("query")
    || url.searchParams.get("q") || url.pathname.match(/\/@(-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?)/)?.[1];
  return tujuan ? `https://maps.google.com/maps?q=${encodeURIComponent(tujuan)}&z=18&output=embed` : fallback;
}

export function whatsappUrl(nomor = "") {
  const digit = nomor.replace(/[\s()+-]/g, "").replace(/^0/, "62");
  return /^62[1-9]\d{7,12}$/.test(digit) ? `https://wa.me/${digit}` : null;
}

export const mediaSosial = [
  {
    platform: "Instagram", akun: "@mimpkwirogunan", warna: "#D62976",
    url: "https://www.instagram.com/mimpkwirogunan/",
  },
  {
    platform: "Facebook", akun: "MIM PK Wirogunan", warna: "#1877F2",
    url: "https://www.facebook.com/mimpkwirogunan",
  },
  {
    platform: "TikTok", akun: "@mimpkwirogunan", warna: "#171717",
    url: "https://www.tiktok.com/@mimpkwirogunan",
  },
  {
    platform: "YouTube", akun: "@mimpkwirogunan", warna: "#FF0000",
    url: "https://www.youtube.com/@mimpkwirogunan",
  },
  {
    platform: "WhatsApp", akun: kontakMadrasah.nama, warna: "#25D366",
    url: whatsappUrl(import.meta.env.VITE_KONTAK_WA_MADRASAH),
  },
];

export function getMediaSosial(data) {
  return mediaSosial.map((item) => ({
    ...item,
    url: item.platform === "WhatsApp"
      ? whatsappUrl(data?.whatsapp || "") || item.url || whatsappUrl(data?.whatsapp_spmb_1 || "")
      : data?.[item.platform.toLowerCase()] || item.url,
  }));
}
