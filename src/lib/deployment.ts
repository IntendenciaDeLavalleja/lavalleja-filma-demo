import type { Locale } from "./i18n";

export const isStaticDemo = import.meta.env.PUBLIC_STATIC_DEMO === "true";

export const demoCopy = {
  es: {
    formNotice: "Esta es una demo. Los datos que ingreses en este formulario no se envían.",
    permitIntro: "Así comienza una solicitud de rodaje. Podés recorrer el formulario completo desde esta pantalla.",
    openApplication: "Ver formulario completo",
    serviceExamples: "Servicios de ejemplo para explorar el directorio.",
  },
  en: {
    formNotice: "This is a demo. Information entered in this form is not sent.",
    permitIntro: "This is the first step of a filming permit request. You can preview the full form from here.",
    openApplication: "View the full form",
    serviceExamples: "Sample services for exploring the directory.",
  },
  pt: {
    formNotice: "Esta é uma demonstração. Os dados preenchidos neste formulário não são enviados.",
    permitIntro: "Esta é a primeira etapa de uma solicitação de filmagem. Você pode visualizar o formulário completo nesta página.",
    openApplication: "Ver formulário completo",
    serviceExamples: "Serviços de exemplo para explorar o diretório.",
  },
} satisfies Record<Locale, Record<string, string>>;
