interface DossierProfile {
  stock: string;
  ink: string;
  spaces: "exterior" | "mixed";
  frames: readonly [string, string, string];
}

// The first frame is the mounted print. The other two show contrasting angles.
export const locationDossiers: Record<string, DossierProfile> = {
  "caminos-de-lavalleja": {
    stock: "#bfac85", ink: "#665031", spaces: "exterior",
    frames: ["pagina_04_foto_02", "pagina_07_foto_05", "pagina_38_foto_05"],
  },
  "castillo-de-batlle": {
    stock: "#caab88", ink: "#744e36", spaces: "exterior",
    frames: ["pagina_11_foto_02", "pagina_11_foto_01", "pagina_11_foto_03"],
  },
  "catedral-de-minas": {
    stock: "#c7ae8c", ink: "#763a30", spaces: "mixed",
    frames: ["pagina_25_foto_04", "pagina_25_foto_01", "pagina_25_foto_06"],
  },
  "cerros-de-lavalleja": {
    stock: "#b7bb8b", ink: "#485432", spaces: "exterior",
    frames: ["pagina_02_foto_01", "pagina_20_foto_04", "pagina_21_foto_05"],
  },
  "estadio-juan-antonio-lavalleja": {
    stock: "#a6b3ad", ink: "#3e5960", spaces: "mixed",
    frames: ["pagina_24_foto_01", "pagina_24_foto_04", "pagina_24_foto_03"],
  },
  "hotel-parque-de-minas": {
    stock: "#cfb38d", ink: "#745233", spaces: "mixed",
    frames: ["pagina_27_foto_04", "pagina_26_foto_01", "pagina_32_foto_02"],
  },
  "isla-de-ombues": {
    stock: "#a9b595", ink: "#3f543c", spaces: "exterior",
    frames: ["pagina_15_foto_01", "pagina_15_foto_05", "pagina_16_foto_04"],
  },
  "penitente": {
    stock: "#a6b6b0", ink: "#3b5657", spaces: "exterior",
    frames: ["pagina_20_foto_01", "pagina_20_foto_06", "pagina_02_foto_03"],
  },
  "plaza-libertad": {
    stock: "#c3b092", ink: "#6b4d37", spaces: "exterior",
    frames: ["pagina_37_foto_05", "pagina_37_foto_04", "pagina_37_foto_06"],
  },
  "santa-lucia-arequita": {
    stock: "#a7b2a1", ink: "#3d574b", spaces: "exterior",
    frames: ["pagina_19_foto_01", "pagina_02_foto_04", "pagina_19_foto_05"],
  },
  "teatro-lavalleja": {
    stock: "#c59b8c", ink: "#782f2b", spaces: "mixed",
    frames: ["pagina_36_foto_02", "pagina_36_foto_01", "pagina_36_foto_04"],
  },
  "terminal-shopping": {
    stock: "#aeb6bc", ink: "#465866", spaces: "mixed",
    frames: ["pagina_23_foto_02", "pagina_22_foto_05", "pagina_23_foto_04"],
  },
  "tradicion-productiva-y-turistica": {
    stock: "#c2ac81", ink: "#655131", spaces: "mixed",
    frames: ["pagina_08_foto_04", "pagina_09_foto_06", "pagina_10_foto_01"],
  },
  "villa-serrana": {
    stock: "#c09c81", ink: "#70422e", spaces: "mixed",
    frames: ["pagina_13_foto_05", "pagina_13_foto_04", "pagina_14_foto_03"],
  },
};
