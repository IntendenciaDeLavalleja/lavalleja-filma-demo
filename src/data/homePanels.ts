export type HomePanelKey =
  | "lavalleja"
  | "locations"
  | "services"
  | "permits"
  | "contact";

export interface HomePanel {
  key: HomePanelKey;
  href: { es: string; en: string; pt: string };
  image: string;
  cta: "discover" | "apply";
}

export const homePanels: HomePanel[] = [
  {
    key: "lavalleja",
    href: { es: "/es/filmar-en-lavalleja/", en: "/en/filming-in-lavalleja/", pt: "/pt/filmar-em-lavalleja/" },
    image: "/locaciones/cerros-de-lavalleja/pagina_02_foto_01.webp",
    cta: "discover",
  },
  {
    key: "locations",
    href: { es: "/es/locaciones/", en: "/en/locations/", pt: "/pt/locacoes/" },
    image: "/locaciones/santa-lucia-arequita/pagina_19_foto_01.webp",
    cta: "discover",
  },
  {
    key: "services",
    href: { es: "/es/servicios/", en: "/en/services/", pt: "/pt/servicos/" },
    image: "/locaciones/hotel-parque-de-minas/pagina_26_foto_02.webp",
    cta: "discover",
  },
  {
    key: "permits",
    href: { es: "/es/permisos/", en: "/en/permits/", pt: "/pt/permissoes/" },
    image: "/locaciones/teatro-lavalleja/pagina_36_foto_02.webp",
    cta: "apply",
  },
  {
    key: "contact",
    href: { es: "/es/contacto/", en: "/en/contact/", pt: "/pt/contato/" },
    image: "/locaciones/plaza-libertad/pagina_37_foto_05.webp",
    cta: "discover",
  },
];
