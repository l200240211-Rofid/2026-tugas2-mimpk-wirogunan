const timeZone = "Asia/Jakarta";
const formatTanggal = new Intl.DateTimeFormat("id-ID", { dateStyle: "medium", timeZone });
const formatWaktu = new Intl.DateTimeFormat("id-ID", { dateStyle: "medium", timeStyle: "short", timeZone });

export default function tanggalAdmin(tanggal, waktu = false) {
  return tanggal ? (waktu ? formatWaktu : formatTanggal).format(new Date(tanggal)) : "—";
}
