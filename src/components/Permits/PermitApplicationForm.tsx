import { useEffect, useMemo, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import type { Dictionary } from "../../i18n/es";
import type { Locale } from "../../lib/i18n";
import {
  submitPermitApplication,
  validatePermitToken,
  type PermitApplicationPayload,
} from "../../lib/api";
import { isStaticDemo } from "../../lib/deployment";
import SubmissionForm from "../Forms/SubmissionForm";

interface Props {
  locale: Locale;
  dictionary: Dictionary;
  token?: string;
}

type Status = "checking" | "valid" | "invalid" | "submitting" | "submitted" | "error";

const steps: Array<"production" | "logistics" | "needs" | "contact"> = [
  "production",
  "logistics",
  "needs",
  "contact",
];

interface FormState {
  applicant_name: string;
  company_name: string;
  country: string;
  production_type: string;
  project_title: string;
  project_description: string;
  shooting_start_date: string;
  shooting_end_date: string;
  shooting_days: string;
  crew_size: string;
  requested_locations: string;
  public_space_required: boolean;
  street_closure_required: boolean;
  traffic_support_required: boolean;
  drones_required: boolean;
  municipal_buildings_required: boolean;
  special_scenes: boolean;
  technical_needs: string;
  external_links: string;
  contact_name: string;
  contact_email: string;
  contact_phone: string;
  comments: string;
}

const emptyForm: FormState = {
  applicant_name: "",
  company_name: "",
  country: "",
  production_type: "",
  project_title: "",
  project_description: "",
  shooting_start_date: "",
  shooting_end_date: "",
  shooting_days: "",
  crew_size: "",
  requested_locations: "",
  public_space_required: false,
  street_closure_required: false,
  traffic_support_required: false,
  drones_required: false,
  municipal_buildings_required: false,
  special_scenes: false,
  technical_needs: "",
  external_links: "",
  contact_name: "",
  contact_email: "",
  contact_phone: "",
  comments: "",
};

export default function PermitApplicationForm({ locale, dictionary, token }: Props) {
  const t = dictionary.permits.step2;
  const fields = t.fields;
  const [status, setStatus] = useState<Status>("checking");
  const [invalidReason, setInvalidReason] = useState<string>("");
  const [stepIndex, setStepIndex] = useState(0);
  const [form, setForm] = useState<FormState>(emptyForm);
  const [submitError, setSubmitError] = useState<string>("");
  const [applicationCode, setApplicationCode] = useState<string>("");

  useEffect(() => {
    if (isStaticDemo || !token) return;

    let cancelled = false;
    (async () => {
      try {
        const result = await validatePermitToken(token);
        if (cancelled) return;
        if (result.valid) {
          setStatus("valid");
        } else {
          setStatus("invalid");
          setInvalidReason(result.reason || "");
        }
      } catch {
        if (cancelled) return;
        setStatus("invalid");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [token]);

  const updateField = <K extends keyof FormState>(key: K, value: FormState[K]) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const stepLabels = useMemo(
    () => ({
      production: t.sections.production,
      logistics: t.sections.logistics,
      needs: t.sections.needs,
      contact: t.sections.contact,
    }),
    [t]
  );

  const productionTypes = t.productionTypes;
  const productionTypeOptions = useMemo(
    () => [
      { value: "feature", label: productionTypes.feature },
      { value: "short", label: productionTypes.short },
      { value: "series", label: productionTypes.series },
      { value: "documentary", label: productionTypes.documentary },
      { value: "commercial", label: productionTypes.commercial },
      { value: "videoclip", label: productionTypes.videoclip },
      { value: "institutional", label: productionTypes.institutional },
      { value: "photography", label: productionTypes.photography },
      { value: "other", label: productionTypes.other },
    ],
    [productionTypes]
  );

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (isStaticDemo || !token) return;

    setSubmitError("");
    setStatus("submitting");
    try {
      const payload: PermitApplicationPayload = {
        token,
        locale,
        applicant_name: form.applicant_name.trim(),
        company_name: form.company_name.trim() || undefined,
        country: form.country.trim(),
        production_type: form.production_type,
        project_title: form.project_title.trim(),
        project_description: form.project_description.trim() || undefined,
        shooting_start_date: form.shooting_start_date || undefined,
        shooting_end_date: form.shooting_end_date || undefined,
        shooting_days: form.shooting_days ? Number(form.shooting_days) : undefined,
        crew_size: form.crew_size ? Number(form.crew_size) : undefined,
        requested_locations: form.requested_locations.trim() || undefined,
        public_space_required: form.public_space_required,
        street_closure_required: form.street_closure_required,
        traffic_support_required: form.traffic_support_required,
        drones_required: form.drones_required,
        municipal_buildings_required: form.municipal_buildings_required,
        special_scenes: form.special_scenes,
        technical_needs: form.technical_needs.trim() || undefined,
        external_links: form.external_links.trim() || undefined,
        contact_name: form.contact_name.trim(),
        contact_email: form.contact_email.trim(),
        contact_phone: form.contact_phone.trim() || undefined,
        comments: form.comments.trim() || undefined,
      };
      const response = await submitPermitApplication(payload);
      if (response.ok) {
        setApplicationCode(response.code || generateCode());
        setStatus("submitted");
      } else {
        setStatus("error");
        setSubmitError(response.error || t.sending);
      }
    } catch (err) {
      setStatus("error");
      setSubmitError(err instanceof Error ? err.message : t.sending);
    }
  };

  if (!isStaticDemo && status === "checking") {
    return (
      <div className="lf-card flex items-center justify-center rounded-2xl p-10 text-sm text-base-content/70">
        {dictionary.common.loading}
      </div>
    );
  }

  if (status === "invalid") {
    const backHref =
      locale === "es"
        ? "/es/permisos/"
        : locale === "en"
        ? "/en/permits/"
        : "/pt/permissoes/";
    return (
      <div className="lf-card rounded-2xl p-8 text-center">
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-error">
          {dictionary.permits.invalidToken.title}
        </p>
        <h3 className="lf-display mt-3 text-3xl text-base-content">
          {dictionary.permits.invalidToken.title}
        </h3>
        <p className="mt-4 text-sm text-base-content/75">
          {dictionary.permits.invalidToken.subtitle}
          {invalidReason && <span className="mt-2 block text-xs text-base-content/50">({invalidReason})</span>}
        </p>
        <a href={backHref} className="lf-btn lf-btn-primary mt-6">
          {dictionary.permits.invalidToken.cta}
          <span aria-hidden="true">→</span>
        </a>
      </div>
    );
  }

  if (status === "submitted") {
    return (
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="lf-card rounded-2xl p-10 text-center"
      >
        <p className="lf-mono text-[0.65rem] uppercase tracking-[0.32em] text-primary">
          {t.success.code}
        </p>
        <h3 className="lf-display mt-3 text-3xl text-base-content">{t.success.title}</h3>
        <p className="mt-4 text-sm text-base-content/80">{t.success.subtitle}</p>
        {applicationCode && (
          <p className="lf-mono mt-6 inline-block rounded-md border border-primary/40 bg-primary/10 px-4 py-2 text-sm text-primary">
            {applicationCode}
          </p>
        )}
      </motion.div>
    );
  }

  const currentStep = steps[stepIndex];
  const progress = ((stepIndex + 1) / steps.length) * 100;

  return (
    <SubmissionForm locale={locale} onSubmit={handleSubmit} className="space-y-8">
      <div>
        <div className="lf-mono flex items-center justify-between text-[0.65rem] uppercase tracking-[0.28em] text-base-content/55">
          <span>
            {stepIndex + 1} / {steps.length} · {stepLabels[currentStep]}
          </span>
          <span>{Math.round(progress)}%</span>
        </div>
        <div className="lf-progress-track mt-3">
          <div className="lf-progress-bar" style={{ width: `${progress}%` }} />
        </div>
      </div>

      <AnimatePresence mode="wait" initial={isStaticDemo ? false : undefined}>
        <motion.div
          key={currentStep}
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          transition={{ duration: 0.35 }}
          className="lf-card space-y-6 rounded-2xl p-8"
        >
          {currentStep === "production" && (
            <>
              <SectionTitle title={stepLabels.production} />
              <Field
                label={fields.applicantName}
                required
                value={form.applicant_name}
                onChange={(v) => updateField("applicant_name", v)}
              />
              <Field
                label={fields.companyName}
                value={form.company_name}
                onChange={(v) => updateField("company_name", v)}
              />
              <Field
                label={fields.country}
                required
                value={form.country}
                onChange={(v) => updateField("country", v)}
              />
              <SelectField
                label={fields.productionType}
                required
                value={form.production_type}
                onChange={(v) => updateField("production_type", v)}
                options={productionTypeOptions}
              />
              <Field
                label={fields.projectTitle}
                required
                value={form.project_title}
                onChange={(v) => updateField("project_title", v)}
              />
              <TextareaField
                label={fields.projectDescription}
                value={form.project_description}
                onChange={(v) => updateField("project_description", v)}
                rows={4}
              />
            </>
          )}

          {currentStep === "logistics" && (
            <>
              <SectionTitle title={stepLabels.logistics} />
              <div className="grid gap-4 md:grid-cols-2">
                <Field
                  type="date"
                  label={fields.shootingStart}
                  value={form.shooting_start_date}
                  onChange={(v) => updateField("shooting_start_date", v)}
                />
                <Field
                  type="date"
                  label={fields.shootingEnd}
                  value={form.shooting_end_date}
                  onChange={(v) => updateField("shooting_end_date", v)}
                />
                <Field
                  type="number"
                  label={fields.shootingDays}
                  value={form.shooting_days}
                  onChange={(v) => updateField("shooting_days", v)}
                />
                <Field
                  type="number"
                  label={fields.crewSize}
                  value={form.crew_size}
                  onChange={(v) => updateField("crew_size", v)}
                />
              </div>
            </>
          )}

          {currentStep === "needs" && (
            <>
              <SectionTitle title={stepLabels.needs} />
              <TextareaField
                label={fields.requestedLocations}
                value={form.requested_locations}
                onChange={(v) => updateField("requested_locations", v)}
                rows={3}
              />
              <TextareaField
                label={fields.technicalNeeds}
                value={form.technical_needs}
                onChange={(v) => updateField("technical_needs", v)}
                rows={3}
              />
              <div className="grid gap-3 md:grid-cols-2">
                <Flag
                  label={t.flags.drones}
                  checked={form.drones_required}
                  onChange={(v) => updateField("drones_required", v)}
                />
                <Flag
                  label={t.flags.streetClosure}
                  checked={form.street_closure_required}
                  onChange={(v) => updateField("street_closure_required", v)}
                />
                <Flag
                  label={t.flags.trafficSupport}
                  checked={form.traffic_support_required}
                  onChange={(v) => updateField("traffic_support_required", v)}
                />
                <Flag
                  label={t.flags.publicSpace}
                  checked={form.public_space_required}
                  onChange={(v) => updateField("public_space_required", v)}
                />
                <Flag
                  label={t.flags.municipalBuildings}
                  checked={form.municipal_buildings_required}
                  onChange={(v) => updateField("municipal_buildings_required", v)}
                />
                <Flag
                  label={t.flags.specialScenes}
                  checked={form.special_scenes}
                  onChange={(v) => updateField("special_scenes", v)}
                />
              </div>
            </>
          )}

          {currentStep === "contact" && (
            <>
              <SectionTitle title={stepLabels.contact} />
              <div className="grid gap-4 md:grid-cols-2">
                <Field
                  label={fields.contactName}
                  required
                  value={form.contact_name}
                  onChange={(v) => updateField("contact_name", v)}
                />
                <Field
                  type="email"
                  label={fields.contactEmail}
                  required
                  value={form.contact_email}
                  onChange={(v) => updateField("contact_email", v)}
                />
                <Field
                  type="tel"
                  label={fields.contactPhone}
                  value={form.contact_phone}
                  onChange={(v) => updateField("contact_phone", v)}
                />
              </div>
              <TextareaField
                label={fields.externalLinks}
                value={form.external_links}
                onChange={(v) => updateField("external_links", v)}
                rows={3}
                placeholder="https://drive.google.com/…"
              />
              <TextareaField
                label={fields.comments}
                value={form.comments}
                onChange={(v) => updateField("comments", v)}
                rows={4}
              />
            </>
          )}
        </motion.div>
      </AnimatePresence>

      {status === "error" && submitError && (
        <p className="rounded-md border border-error/40 bg-error/10 px-4 py-2 text-sm text-error-content/95">
          {submitError}
        </p>
      )}

      <div className="flex items-center justify-between gap-4">
        <button
          type="button"
          onClick={() => setStepIndex((i) => Math.max(0, i - 1))}
          disabled={stepIndex === 0}
          className="lf-btn lf-btn-ghost disabled:opacity-40"
        >
          ← {t.previous}
        </button>
        {stepIndex < steps.length - 1 ? (
          <button
            type="button"
            onClick={() => setStepIndex((i) => Math.min(steps.length - 1, i + 1))}
            className="lf-btn lf-btn-primary"
          >
            {t.next} →
          </button>
        ) : (
          <button
            type={isStaticDemo ? "button" : "submit"}
            disabled={isStaticDemo || status === "submitting"}
            className="lf-btn lf-btn-primary disabled:opacity-60"
          >
            {status === "submitting" ? t.sending : t.submit}
            <span aria-hidden="true">→</span>
          </button>
        )}
      </div>
    </SubmissionForm>
  );
}

function generateCode(): string {
  const stamp = Date.now().toString(36).toUpperCase().slice(-5);
  const rand = Math.random().toString(36).toUpperCase().slice(2, 6);
  return `LF-${stamp}-${rand}`;
}

function SectionTitle({ title }: { title: string }) {
  return (
    <h3 className="lf-display text-2xl text-base-content">
      {title}
    </h3>
  );
}

function Field({
  label,
  value,
  onChange,
  type = "text",
  required,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  type?: string;
  required?: boolean;
}) {
  return (
    <label className="block">
      <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
        {label}
        {required && <span className="text-primary"> *</span>}
      </span>
      <input
        type={type}
        required={required}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="lf-input mt-2"
      />
    </label>
  );
}

function TextareaField({
  label,
  value,
  onChange,
  rows = 3,
  placeholder,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  rows?: number;
  placeholder?: string;
}) {
  return (
    <label className="block">
      <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
        {label}
      </span>
      <textarea
        value={value}
        rows={rows}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="lf-input mt-2 resize-y"
      />
    </label>
  );
}

function SelectField({
  label,
  value,
  onChange,
  options,
  required,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  options: { value: string; label: string }[];
  required?: boolean;
}) {
  return (
    <label className="block">
      <span className="lf-mono block text-[0.65rem] uppercase tracking-[0.22em] text-base-content/55">
        {label}
        {required && <span className="text-primary"> *</span>}
      </span>
      <select
        value={value}
        required={required}
        onChange={(e) => onChange(e.target.value)}
        className="lf-input mt-2"
      >
        <option value="" disabled>
          …
        </option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function Flag({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-white/5 bg-white/5 p-4 text-sm leading-relaxed text-base-content/85">
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
        className="checkbox checkbox-primary mt-0.5"
      />
      <span>{label}</span>
    </label>
  );
}
