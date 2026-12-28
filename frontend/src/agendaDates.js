const tanggalLengkap = new Intl.DateTimeFormat("id-ID", {
  dateStyle: "long",
  timeZone: "UTC",
});
const tanggalSingkat = new Intl.DateTimeFormat("id-ID", {
  day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
});
const bulanLengkap = new Intl.DateTimeFormat("id-ID", {
  month: "long", year: "numeric", timeZone: "UTC",
});
const tanggalWib = new Intl.DateTimeFormat("en-CA", {
  year: "numeric", month: "2-digit", day: "2-digit", timeZone: "Asia/Jakarta",
});
const jamWib = new Intl.DateTimeFormat("id-ID", {
  hour: "2-digit", minute: "2-digit", timeZone: "Asia/Jakarta",
});

function tanggalUtc(tanggal) {
  return new Date(`${tanggal}T00:00:00Z`);
}

export function hariIniWib() {
  const bagian = Object.fromEntries(
    tanggalWib.formatToParts(new Date()).map(({ type, value }) => [type, value]),
  );
  return `${bagian.year}-${bagian.month}-${bagian.day}`;
}

export function ubahBulan(bulan, selisih) {
  const tanggal = tanggalUtc(`${bulan}-01`);
  tanggal.setUTCMonth(tanggal.getUTCMonth() + selisih);
  return tanggal.toISOString().slice(0, 7);
}

export function pekanDalamBulan(bulan) {
  const awal = tanggalUtc(`${bulan}-01`);
  const awalBerikut = tanggalUtc(`${ubahBulan(bulan, 1)}-01`);
  const tanggalTerakhir = new Date(awalBerikut.getTime() - 86_400_000).getUTCDate();
  const kosong = (awal.getUTCDay() + 6) % 7;
  const jumlahPekan = Math.ceil((kosong + tanggalTerakhir) / 7);

  return Array.from({ length: jumlahPekan }, (_, pekan) =>
    Array.from({ length: 7 }, (_, kolom) => {
      const hari = pekan * 7 + kolom + 1 - kosong;
      return hari > 0 && hari <= tanggalTerakhir
        ? `${bulan}-${String(hari).padStart(2, "0")}`
        : null;
    }),
  );
}

export function formatTanggal(tanggal) {
  return tanggalLengkap.format(tanggalUtc(tanggal));
}

export function formatBulan(bulan) {
  return bulanLengkap.format(tanggalUtc(`${bulan}-01`));
}

export function formatJam(waktu) {
  return `${jamWib.format(new Date(waktu))} WIB`;
}

export function bagianTanggal(tanggal) {
  return Object.fromEntries(
    tanggalSingkat.formatToParts(tanggalUtc(tanggal)).map(({ type, value }) => [type, value]),
  );
}
