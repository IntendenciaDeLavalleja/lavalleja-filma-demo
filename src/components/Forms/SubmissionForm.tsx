import { useId, type FormEventHandler, type ReactNode } from "react";
import { demoCopy, isStaticDemo } from "../../lib/deployment";
import type { Locale } from "../../lib/i18n";

interface Props {
  locale: Locale;
  className: string;
  onSubmit: FormEventHandler<HTMLFormElement>;
  children: ReactNode;
}

export default function SubmissionForm({ locale, className, onSubmit, children }: Props) {
  const noticeId = useId();

  if (isStaticDemo) {
    return (
      <div className={className} role="group" aria-describedby={noticeId} data-demo-form>
        <p id={noticeId} className="rounded-lg border border-primary/35 bg-primary/10 px-4 py-3 text-sm text-base-content">
          {demoCopy[locale].formNotice}
        </p>
        {children}
      </div>
    );
  }

  return <form className={className} onSubmit={onSubmit}>{children}</form>;
}
