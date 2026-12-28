import { useState } from "react";
import { MailPlus, Send } from "lucide-react";
import api from "../api";
import { ContactTitle } from "./ContactParts";

const fields = [
  { name: "nama", label: "Nama Lengkap", autoComplete: "name", maxLength: 150 },
  { name: "email", label: "Alamat Email", autoComplete: "email", type: "email", maxLength: 254 },
  { name: "subjek", label: "Subjek", maxLength: 200 },
  { name: "pesan", label: "Pesan" },
];

const idle = { status: "idle", errors: {} };

export default function ContactForm() {
  const [submission, setSubmission] = useState(idle);
  const sending = submission.status === "sending";

  async function kirimPesan(event) {
    event.preventDefault();
    if (sending) return;

    const form = event.currentTarget;
    const values = new FormData(form);
    const pesan = Object.fromEntries(fields.map(({ name }) => [name, values.get(name).trim()]));
    const errors = Object.fromEntries(
      fields.filter(({ name }) => !pesan[name]).map(({ name, label }) => [name, `${label} wajib diisi.`]),
    );
    if (pesan.pesan && pesan.pesan.length < 20) errors.pesan = "Pesan minimal 20 karakter.";
    if (Object.keys(errors).length) {
      setSubmission({ status: "error", errors, message: "Periksa kolom yang ditandai." });
      return;
    }

    setSubmission({ ...idle, status: "sending" });
    try {
      const response = await api.post("/pesan/", pesan, { skipAuth: true });
      if (response.status !== 201) throw new Error("Unexpected response status");
      form.reset();
      setSubmission({ ...idle, status: "success", message: "Pesan berhasil dikirim." });
    } catch (error) {
      const status = error.response?.status;
      const data = error.response?.data;
      if (status === 400) {
        for (const { name } of fields) {
          if (Array.isArray(data?.[name]) && typeof data[name][0] === "string") {
            errors[name] = data[name][0];
          }
        }
      }
      let message = "Pesan gagal dikirim. Silakan coba lagi.";
      if (status === 429) message = "Batas pengiriman tercapai. Silakan coba lagi nanti.";
      if (Object.keys(errors).length) message = "Periksa kolom yang ditandai.";
      setSubmission({ status: "error", errors, message });
    }
  }

  return (
    <div className="kontak-card">
      <ContactTitle icon={MailPlus}>Kirim Pesan</ContactTitle>
      <p className="kontak-card-intro">Sampaikan pertanyaan Anda kepada kami.</p>
      <form className="kontak-form" onSubmit={kirimPesan}>
        <fieldset disabled={sending} aria-busy={sending}>
          {fields.map(({ name, label, ...inputProps }) => {
            const error = submission.errors[name];
            const id = `kontak-${name}`;
            const hintId = name === "pesan" ? `${id}-hint` : undefined;
            const errorId = error ? `${id}-error` : undefined;
            const props = {
              id,
              name,
              required: true,
              "aria-invalid": error ? true : undefined,
              "aria-describedby": [hintId, errorId].filter(Boolean).join(" ") || undefined,
            };
            return (
              <div key={name} className="kontak-field">
                <label htmlFor={id}>{label}</label>
                {name === "pesan"
                  ? <textarea rows={4} minLength={20} {...props} />
                  : <input {...inputProps} {...props} />}
                {hintId && <span id={hintId} className="kontak-field-hint">Minimal 20 karakter.</span>}
                {error && <span id={errorId} className="kontak-field-error">{error}</span>}
              </div>
            );
          })}

          <button type="submit" className="kontak-button">
            <Send size={17} aria-hidden="true" /> {sending ? "Mengirim..." : "Kirim Pesan"}
          </button>
        </fieldset>
        {sending && <span className="kontak-sr-only" role="status">Pesan sedang dikirim.</span>}
        {submission.message && (
          <p
            className="kontak-form-status"
            data-status={submission.status}
            role={submission.status === "error" ? "alert" : "status"}
          >
            {submission.message}
          </p>
        )}
      </form>
    </div>
  );
}
