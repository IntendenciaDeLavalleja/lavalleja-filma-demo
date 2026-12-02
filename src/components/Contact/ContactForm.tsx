import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import type { Dictionary } from "../../i18n/es";
import type { Locale } from "../../lib/i18n";
import { sendContactMessage } from "../../lib/api";

interface Props {
  locale: Locale;
  dictionary: Dictionary;
}

function randomInt(min: number, max: number): number {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

type Status = "idle" | "sending" | "success" | "error";

export default function ContactForm({ locale, dictionary }: Props) {
  const captcha = useMemo(() => {
    const a = randomInt(2, 9);
    const b = randomInt(2, 9);
    return { a, b, expected: a + b };
  }, []);

  const t = dictionary.contact.fields;
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [answer, setAnswer] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [errorMsg, setErrorMsg] = useState("");

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMsg("");
    const numericAnswer = Number(answer);
    if (!Number.isFinite(numericAnswer) || numericAnswer !== captcha.expected) {
      setStatus("error");
      setErrorMsg(t.captcha);
      return;
    }
    setStatus("sending");
    try {
      const response = await sendContactMessage({
        name: name.trim(),
        email: email.trim(),
        subject: subject.trim(),
        message: message.trim(),
        captcha_a: captcha.a,
        captcha_b: captcha.b,
        captcha_answer: numericAnswer,
        locale,
      });
      if (response.ok) {
        setStatus("success");
        setName("");
        setEmail("");
        setSubject("");
        setMessage("");
        setAnswer("");
      } else {
        setStatus("error");
        setErrorMsg(response.error || dictionary.contact.error);
      }
    } catch (err) {
      setStatus("error");
      setErrorMsg(err instanceof Error ? err.message : dictionary.contact.error);
    }
  };

  if (status === "success") {
    return (
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="lf-card rounded-2xl p-8"
      >
        <h3 className="lf-display text-2xl text-base-content">
          {dictionary.contact.title}
        </h3>
        <p className="mt-4 text-sm text-base-content/80">{dictionary.contact.success}</p>
      </motion.div>
    );
  }

  return (
    <motion.form
      onSubmit={handleSubmit}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="lf-card space-y-5 rounded-2xl p-8"
    >
      <div className="grid gap-4 md:grid-cols-2">
        <label className="block">
          <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
            {t.name}
          </span>
          <input
            type="text"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="lf-input mt-2"
          />
        </label>
        <label className="block">
          <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
            {t.email}
          </span>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="lf-input mt-2"
          />
        </label>
      </div>
      <label className="block">
        <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
          {t.subject}
        </span>
        <input
          type="text"
          required
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          className="lf-input mt-2"
        />
      </label>
      <label className="block">
        <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
          {t.message}
        </span>
        <textarea
          required
          rows={6}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          className="lf-input mt-2 resize-y"
        />
      </label>
      <label className="block">
        <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
          {t.captcha}: {captcha.a} + {captcha.b} = ?
        </span>
        <input
          type="number"
          required
          value={answer}
          onChange={(e) => setAnswer(e.target.value)}
          className="lf-input mt-2"
          inputMode="numeric"
        />
      </label>

      {status === "error" && errorMsg && (
        <p className="rounded-md border border-error/40 bg-error/10 px-4 py-2 text-sm text-error-content/95">
          {errorMsg}
        </p>
      )}

      <button
        type="submit"
        disabled={status === "sending"}
        className="lf-btn lf-btn-primary w-full justify-center disabled:opacity-60"
      >
        {status === "sending" ? dictionary.contact.sending : dictionary.contact.submit}
        <span aria-hidden="true">→</span>
      </button>
    </motion.form>
  );
}
