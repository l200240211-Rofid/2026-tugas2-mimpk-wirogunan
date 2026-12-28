import { Link } from "react-router-dom";
import useApiData from "../useApiData";

function Kotak({
  x,
  y,
  w = 220,
  h = 80,
  jabatan,
  nama,
  utama = false,
  tim = false,
}) {
  return (
    <g>
      <rect
        x={x}
        y={y}
        width={w}
        height={h}
        rx="10"
        fill={
          utama ? "#075985" :
          tim ? "#f0fdf4" : "#ffffff"
        }
        stroke={tim ? "#008d39" : "#075985"}
        strokeWidth="2"
      />

      <text
        x={x + w / 2}
        y={y + (nama ? h / 2 - 9 : h / 2 + 5)}
        textAnchor="middle"
        fontSize={tim ? 14 : 17}
        fontWeight="700"
        fill={
          utama ? "#ffffff" :
          tim ? "#166534" : "#075985"
        }
      >
        {jabatan}
      </text>

      {nama && (
        <text
          x={x + w / 2}
          y={y + h / 2 + 18}
          textAnchor="middle"
          fontSize="15"
          fill={utama ? "#ffffff" : "#334155"}
        >
          {nama}
        </text>
      )}
    </g>
  );
}


const baganAwal = [null, 0, 1, 1, 3, 3, 1, 1, 1, 1, 1, 1, 9, 9, 10, 10, 10, 11, 11, 1];

function Connector({ parent, child, dashed }) {
  if (!parent) return null;
  const a = parent.x + parent.w / 2;
  const b = child.x + child.w / 2;
  const start = parent.y + parent.h;
  const end = child.y;
  const tengah = Math.round((start + end) / 2);
  const d = parent.y === child.y
    ? "M" + (parent.x + parent.w) + " " + (parent.y + parent.h / 2) + " H" + child.x
    : "M" + a + " " + start + " V" + tengah + " H" + b + " V" + end;
  return <path d={d} fill="none" stroke="#075985" strokeWidth="2.5" strokeDasharray={dashed ? "8 7" : undefined} />;
}

export default function StrukturOrganisasi({ ringkas = false }) {
  const { data, error } = useApiData("/struktur/");
  const jabatan = Array.isArray(data) ? data : [];
  const kepala = jabatan.find((item) => item.posisi.utama && item.nama_pengurus) || jabatan.find((item) => !item.atasan);
  if (!data) return <p role="status">{error ? "Struktur organisasi gagal dimuat." : "Memuat struktur organisasi?"}</p>;
  if (!jabatan.length) return <p>Struktur organisasi belum tersedia.</p>;

  if (ringkas) {
    return (
      <div className="struktur-ringkas">
        <div className="struktur-kepala">
          <span>{kepala?.nama}</span>
          <h3>{kepala?.nama_pengurus}</h3>
        </div>
        <div className="struktur-garis-vertikal" />
        <div className="struktur-ringkas-grid">
          {jabatan.filter((item) => item.atasan === kepala?.id && !item.posisi.koordinasi).slice(0, 3)
            .map((item) => <div key={item.id}>{item.nama}</div>)}
        </div>
        <Link to="/profil/struktur" className="struktur-btn">Lihat Struktur Lengkap ?</Link>
      </div>
    );
  }

  const tambahan = jabatan.filter((item) => !Number.isFinite(item.posisi.x));
  const coords = Object.fromEntries(jabatan.map((item) => {
    const indeks = tambahan.indexOf(item);
    return [item.id, indeks < 0 ? item.posisi : {
      x: 15 + (indeks % 5) * 280, y: 865 + Math.floor(indeks / 5) * 120, w: 250, h: 80,
    }];
  }));
  const tinggi = 850 + Math.ceil(tambahan.length / 5) * 120;
  const original = jabatan.length === baganAwal.length && jabatan.every((item) =>
    Number.isInteger(item.posisi.indeks) && (item.atasan ?? null) === (jabatan.find(
      (parent) => parent.posisi.indeks === baganAwal[item.posisi.indeks],
    )?.id ?? null),
  );

  return (
    <div className="struktur-scroll">
      <svg viewBox={"0 0 1400 " + tinggi} className="struktur-svg" role="img" aria-label="Struktur organisasi MIM PK Wirogunan">
        {original ? <>
{/* Garis koordinasi */}

        <g
          fill="none"
          stroke="#075985"
          strokeWidth="2.5"
          strokeDasharray="8 7"
        >
          <path d="M320 70 H700 V140" />
          <path d="M820 185 H1030" />
        </g>

        {/* Garis hierarki */}

        <g
          fill="none"
          stroke="#075985"
          strokeWidth="2.5"
        >
          <path d="M700 230 V440" />

          {/* Bendahara */}
          <path d="M700 340 H620" />
          <path d="M380 340 H350 V285 H320" />
          <path d="M350 340 V385 H320" />

          {/* Waka Umum */}
          <path d="M700 300 H800" />

          {/* Garis lima jabatan */}
          <path d="M140 470 V440 H1260 V470" />
          <path d="M420 440 V470" />
          <path d="M700 440 V470" />
          <path d="M980 440 V470" />

          {/* Sarpras */}
          <path d="M700 560 V600 H635 V630" />
          <path d="M700 600 H765 V630" />

          {/* Kesiswaan */}
          <path d="M980 560 V600 H890 V630" />
          <path d="M980 600 V630" />
          <path d="M980 600 H1070 V630" />

          {/* Kurikulum */}
          <path d="M1260 560 V600 H1195 V630" />
          <path d="M1260 600 H1325 V630" />

          {/* Guru dan tenaga pendidik */}
          <path d="M700 715 V760" />
        </g>

        {/* Bingkai kelompok jabatan */}

        <rect
          x="5"
          y="420"
          width="1390"
          height="295"
          rx="12"
          fill="none"
          stroke="#94a3b8"
          strokeWidth="2"
        />
        </> : jabatan.map((item) => (
          <Connector key={item.id} parent={coords[item.atasan]} child={coords[item.id]} dashed={item.posisi.koordinasi} />
        ))}
        {jabatan.map(({ id, nama, nama_pengurus }) => <Kotak key={id} {...coords[id]} jabatan={nama} nama={nama_pengurus} />)}
      </svg>
    </div>
  );
}
