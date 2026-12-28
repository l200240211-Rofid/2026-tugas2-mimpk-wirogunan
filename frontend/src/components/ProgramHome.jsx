import { gambarBawaan, gambarProgramUtama } from "../gambarCMS";
import { useState } from "react";
import {
  ArrowRight, BookMarked, BookOpen, ClipboardCheck, GraduationCap,
  HeartHandshake, HeartPulse, School, TentTree,
} from "lucide-react";
import { Link } from "react-router-dom";
import { ikonProgram } from "../ikonProgram";
import "./ProgramHome.css";

const tahapTahfidz = [
  ["Halaqah", BookOpen],
  ["Ujian Juz'iyah", ClipboardCheck],
  ["Qur'an Camp", TentTree],
  ["Wisuda Tahfidz", GraduationCap],
];

const programPendamping = [
  ["islamic-full-day-school", School, "hijau"],
  ["hafalan-hadis-arbain", BookMarked, "biru"],
  ["sekolah-ramah-anak", HeartHandshake, "kuning"],
  ["sekolah-sehat", HeartPulse, "hijau"],
];

function ProgramKecil({ program, icon, warna }) {
  const Icon = ikonProgram[program.ikon] || icon;
  const [gambarGagal, setGambarGagal] = useState(null);
  return (
    <article className="program-home-card program-home-small">
      <div className="program-home-icon" data-warna={warna}>
        {program.gambar && program.gambar !== gambarGagal ? (
          <img src={program.gambar} alt="" loading="lazy" onError={() => setGambarGagal(program.gambar)} />
        ) : <Icon size={25} aria-hidden="true" />}
      </div>
      <h3>{program.nama}</h3>
      <p>{program.ringkasan}</p>
      <Link className="program-home-link" to={`/layanan/${program.slug}`}>
        Selengkapnya <ArrowRight size={16} aria-hidden="true" />
      </Link>
    </article>
  );
}

export default function ProgramHome({ layanan }) {
  const program = new Map(layanan.map((item) => [item.slug, item]));
  const unggulan = layanan.filter((item) => item.unggulan);
  const tahfidz = unggulan.find(({ slug }) => slug === "tahfidz-al-quran");
  const fotoTahfidz = tahfidz?.gambar || gambarBawaan(tahfidz, "gambar", gambarProgramUtama(tahfidz));
  const styles = new Map(programPendamping.map(([slug, ...attrs]) => [slug, attrs]));
  const pendamping = unggulan.filter(({ slug }) => slug !== "tahfidz-al-quran")
    .map(({ slug }) => [slug, ...(styles.get(slug) || [BookOpen, "biru"])]);

  return (
    <div className="home-pattern home-pattern-blue">
      <section className="section container program-home" aria-labelledby="program-home-heading">
        <header className="program-home-header">
          <span className="eyebrow">PENDIDIKAN DAN PENGEMBANGAN KARAKTER</span>
          <h2 id="program-home-heading">Program Unggulan Madrasah</h2>
          <p>Mewujudkan generasi Islami, cerdas, dan mandiri melalui program pendidikan unggulan.</p>
        </header>

        {tahfidz || pendamping.length > 0 ? (
          <div className="program-home-grid">
            {tahfidz && (
              <article className="program-home-card program-home-feature">
                <div className="program-home-photo">
                  {fotoTahfidz && <img src={fotoTahfidz} alt={tahfidz.nama} loading="lazy" />}
                  <span>Program Unggulan</span>
                </div>
                <div className="program-home-feature-content">
                  <h3>{tahfidz.nama}</h3>
                  <p>{tahfidz.ringkasan}</p>
                  <ul className="program-home-stages">
                    {tahapTahfidz.map(([tahap, Icon]) => (
                      <li key={tahap}><Icon size={18} aria-hidden="true" /> {tahap}</li>
                    ))}
                  </ul>
                  <Link className="program-home-link" to="/program">
                    Pelajari Selengkapnya <ArrowRight size={16} aria-hidden="true" />
                  </Link>
                </div>
              </article>
            )}
            {pendamping.length > 0 && (
              <div className="program-home-companions">
                {pendamping.map(([slug, Icon, warna]) => (
                  <ProgramKecil key={slug} program={program.get(slug)} icon={Icon} warna={warna} />
                ))}
              </div>
            )}
          </div>
        ) : (
          <p className="empty-state program-home-empty">Belum ada program unggulan yang dipublikasikan.</p>
        )}

        <div className="section-bottom-button">
          <Link to="/program" className="view-all-button">
            Lihat Semua Program <ArrowRight size={18} aria-hidden="true" />
          </Link>
        </div>
      </section>
    </div>
  );
}
