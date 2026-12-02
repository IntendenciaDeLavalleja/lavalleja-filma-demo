import { useState } from "react";
import type { Dictionary } from "../../i18n/es";
import { localizedRoutes, pathFor, type Locale } from "../../lib/i18n";
import { requestPermitToken } from "../../lib/api";
import { demoCopy, isStaticDemo } from "../../lib/deployment";
import { useArithmeticChallenge } from "../../lib/useArithmeticChallenge";
import SubmissionForm from "../Forms/SubmissionForm";

interface Props {
  locale: Locale;
  dictionary: Dictionary;
}

type Status = "idle" | "sending" | "success" | "error";

export default function PermitPreForm({ locale, dictionary }: Props) {
  const captcha = useArithmeticChallenge();

  const [email, setEmail] = useState("");
  const [accept, setAccept] = useState(false);
  const [answer, setAnswer] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [errorMsg, setErrorMsg] = useState<string>("");

  const t = dictionary.permits.step1;

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (isStaticDemo || !captcha) return;
    setErrorMsg("");

    if (!accept) {
      setErrorMsg(t.acceptLabel);
      return;
    }

    const numericAnswer = Number(answer);
    if (!Number.isFinite(numericAnswer) || numericAnswer !== captcha.a + captcha.b) {
      setStatus("error");
      setErrorMsg(t.captchaLabel);
      return;
    }

    setStatus("sending");
    try {
      const response = await requestPermitToken({
        email: email.trim(),
        captcha_a: captcha.a,
        captcha_b: captcha.b,
        captcha_answer: numericAnswer,
        accept: true,
        locale,
      });
      if (!response.ok) {
        setStatus("error");
        setErrorMsg(response.error || t.error);
        return;
      }
      setStatus("success");
    } catch (err) {
      setStatus("error");
      setErrorMsg(err instanceof Error ? err.message : t.error);
    }
  };

  if (status === "success") {
    return (
      <div role="status" className="lf-card lf-form-result rounded-2xl p-8">
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
          {t.eyebrow}
        </p>
        <h3 className="lf-display mt-3 text-3xl text-base-content">
          {dictionary.permits.step2.title}
        </h3>
        <p className="mt-4 text-base text-base-content/80">{t.success}</p>
      </div>
    );
  }

  return (
    <SubmissionForm
      locale={locale}
      onSubmit={handleSubmit}
      className="lf-card space-y-6 rounded-2xl p-8"
    >
      <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
        {t.eyebrow}
      </p>
      <h3 className="lf-display text-3xl text-base-content">{t.title}</h3>
      <p className="text-sm text-base-content/75">{isStaticDemo ? demoCopy[locale].permitIntro : t.description}</p>

      <div>
        <label
          htmlFor="permit-email"
          className="lf-mono block text-[0.7rem] uppercase tracking-[0.22em] text-base-content/55"
        >
          {t.emailLabel}
        </label>
        <input
          id="permit-email"
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder={t.emailPlaceholder}
          className="lf-input mt-2"
        />
      </div>

      <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-white/5 bg-white/5 p-4 text-sm leading-relaxed text-base-content/85">
        <input
          type="checkbox"
          checked={accept}
          onChange={(e) => setAccept(e.target.checked)}
          className="checkbox checkbox-primary mt-0.5"
        />
        <span>{t.acceptLabel}</span>
      </label>

      <div>
        <label
          htmlFor="permit-captcha"
          className="lf-mono block text-[0.7rem] uppercase tracking-[0.22em] text-base-content/55"
        >
          {t.captchaLabel}{captcha && `: ${captcha.a} + ${captcha.b} = ?`}
        </label>
        <input
          id="permit-captcha"
          type="number"
          required
          disabled={!captcha}
          value={answer}
          onChange={(e) => setAnswer(e.target.value)}
          className="lf-input mt-2"
          inputMode="numeric"
        />
      </div>

      {status === "error" && errorMsg && (
        <p className="rounded-md border border-error/40 bg-error/10 px-4 py-2 text-sm text-error-content/95">
          {errorMsg}
        </p>
      )}

      <button
        type={isStaticDemo ? "button" : "submit"}
        disabled={isStaticDemo || !captcha || status === "sending"}
        className="lf-btn lf-btn-primary w-full justify-center disabled:opacity-60"
      >
        {status === "sending" ? t.sending : t.submit}
        <span aria-hidden="true">→</span>
      </button>
      {isStaticDemo && (
        <a href={pathFor(locale, localizedRoutes[locale].application)} className="lf-btn lf-btn-ghost w-full justify-center">
          {demoCopy[locale].openApplication}
          <span aria-hidden="true">→</span>
        </a>
      )}
    </SubmissionForm>
  );
}
