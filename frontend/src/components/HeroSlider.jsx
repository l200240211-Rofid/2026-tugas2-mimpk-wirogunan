
import { useEffect, useState } from "react";
import { preload } from "react-dom";
import { Link } from "react-router-dom";
import useApiData from "../useApiData";
import {
  ChevronLeft,
  ChevronRight,
  ArrowRight,
  Pause,
  Play,
} from "lucide-react";
import "./HeroSlider.css";

const slideInterval = 5000;

// Animasi angka statistik
function CountUp({ value, duration = 2500 }) {
  const [count, setCount] = useState(0);

  useEffect(() => {
    if (value == null) return;

    let startTime = null;
    let animationFrame;

    const animate = (currentTime) => {
      if (startTime === null) {
        startTime = currentTime;
      }

      const progress = Math.min(
        (currentTime - startTime) / duration,
        1
      );

      const easing = 1 - Math.pow(1 - progress, 3);

      setCount(Math.floor(easing * Number(value)));

      if (progress < 1) {
        animationFrame = requestAnimationFrame(animate);
      }
    };

    animationFrame = requestAnimationFrame(animate);

    return () => cancelAnimationFrame(animationFrame);
  }, [value, duration]);

  return (
    <span>
      {value == null ? "-" : count}
    </span>
  );
}

export default function HeroSlider({ statistik, profil }) {
  const { data } = useApiData("/hero/");
  const slides = (Array.isArray(data) ? data : [])
    .map((item) => ({ ...item, src: item.gambar || (item.file_publik && import.meta.env.BASE_URL + item.file_publik) }))
    .filter((item) => item.src);
  const total = slides.length;
  const [active, setActive] = useState(0);
  const [isPaused, setIsPaused] = useState(false);
  const [readyImages, setReadyImages] = useState(() => new Set());

  const current = total ? active % total : 0;
  const slide = slides[current];
  const imagesReady = slides.every(({ src }) => readyImages.has(src));

  slides.forEach(({ src }) => preload(src, { as: "image" }));

  const markImageReady = async (event, src) => {
    const image = event.currentTarget;
    try {
      await image.decode();
    } catch {
      if (!image.naturalWidth) return;
    }

    setReadyImages((previous) => {
      if (previous.has(src)) return previous;
      return new Set([...previous, src]);
    });
  };

  useEffect(() => {
    if (total < 2 || isPaused || !imagesReady) return;

    const timer = window.setTimeout(() => {
      setActive((index) => (index + 1) % total);
    }, slideInterval);

    return () => window.clearTimeout(timer);
  }, [active, total, isPaused, imagesReady]);

  const selectSlide = (index) => {
    if (readyImages.has(slides[index]?.src)) setActive(index);
  };

  const nextSlide = () => selectSlide((current + 1) % total);
  const prevSlide = () => selectSlide((current - 1 + total) % total);

  return (
    <div className="hero-region">
      <section className="hero-sapen">

        {/* Background foto */}
        <div className="hero-images" aria-hidden="true">
          {slides.map(({ id, src }, index) => (
            <img
              key={id}
              className={index === current ? "hero-background is-active" : "hero-background"}
              src={src}
              alt=""
              loading="eager"
              onLoad={(event) => markImageReady(event, src)}
            />
          ))}
        </div>

        {/* Lapisan gelap */}
        <div className="hero-overlay" />

        {/* Teks di atas background */}
        <div className="container hero-sapen-content">

          <span className="hero-welcome">
            Selamat Datang di
          </span>

          <h1>{slide?.judul || profil?.nama_singkat || "MIM PK Wirogunan"}</h1>

          <p>{slide?.subtitle || profil?.tagline || "Islami, Cerdas, dan Mandiri"}</p>

          <div className="hero-sapen-actions">
            <Link
              to="/kontak#spmb"
              className="hero-btn-ppdb"
            >
              Info PPDB
              <ArrowRight size={18} />
            </Link>
          </div>
        </div>

        {/* Navigasi slider */}
        {total > 1 && (
          <div className="hero-slider-controls">
            <button
              type="button"
              className="slider-arrow slider-prev"
              onClick={prevSlide}
              aria-label="Slide sebelumnya"
            >
              <ChevronLeft size={28} />
            </button>

            <div className="slider-dots">
              {slides.map(({ id }, index) => (
                <button
                  key={id}
                  type="button"
                  aria-label={`Slide ${index + 1}`}
                  aria-current={current === index}
                  className={
                    current === index ? "active" : ""
                  }
                  onClick={() => selectSlide(index)}
                />
              ))}

              <button
                type="button"
                className="slider-pause"
                aria-label={isPaused ? "Putar otomatis" : "Jeda putar otomatis"}
                onClick={() => setIsPaused((previous) => !previous)}
              >
                {isPaused
                  ? <Play size={14} aria-hidden="true" />
                  : <Pause size={14} aria-hidden="true" />}
              </button>
            </div>

            <button
              type="button"
              className="slider-arrow slider-next"
              onClick={nextSlide}
              aria-label="Slide berikutnya"
            >
              <ChevronRight size={28} />
            </button>
          </div>
        )}

      </section>

      {/* Statistik bergerak */}
      <div className="home-pattern home-pattern-white stats-background">
        <section className="container floating-stats" aria-label="Statistik madrasah">
          {statistik.map(({ label, nilai, Icon }, index) => (
            <div className="floating-stat" key={index}>
              <Icon size={32} aria-hidden="true" />
              <h2><CountUp value={nilai} /></h2>
              <p>{label}</p>
            </div>
          ))}
        </section>
      </div>
    </div>
  );
}
