export const catalogCopy = {
  es: {
    title: "Locaciones de rodaje",
    intro: "Abrí una carpeta para recorrer las sierras, entrar en un teatro o seguir un camino de tierra. Cada ficha reúne fotos y una propuesta de encuadre.",
    all: "Índice general", filter: "Carpetas de locaciones", locations: "locaciones", location: "locación",
    frames: "fotos", frame: "Foto", previous: "Foto anterior", next: "Foto siguiente",
    select: "Seleccionar una foto", close: "Cerrar", gallery: "Galería fotográfica", of: "de",
    shot: "Desde la cámara", provenance: "Fotografías de referencia editadas con IA.",
    expand: "Ampliar foto", collapse: "Salir de la vista ampliada", contact: "Consultar por un rodaje",
    contactPath: "/es/contacto/",
    dossier: {
      label: "Ficha de locación", open: "Abrir ficha", back: "Volver a la ficha",
      surroundings: "Entorno", spaces: "Ambientes fotografiados", exterior: "Exteriores", mixed: "Interiores y exteriores",
      gallery: "Ver galería", openPhoto: "Abrir foto", shot: "Propuesta de encuadre",
    },
  },
  en: {
    title: "Filming locations",
    intro: "Open a folder to cross the hills, step inside a theatre or follow a dirt road. Each file includes photographs and a suggested shot.",
    all: "General index", filter: "Location folders", locations: "locations", location: "location",
    frames: "photos", frame: "Photo", previous: "Previous photo", next: "Next photo",
    select: "Choose a photo", close: "Close", gallery: "Photo gallery", of: "of",
    shot: "Behind the camera", provenance: "Reference photographs edited with AI.",
    expand: "Enlarge photo", collapse: "Exit enlarged view", contact: "Enquire about a shoot",
    contactPath: "/en/contact/",
    dossier: {
      label: "Location dossier", open: "Open dossier", back: "Back to dossier",
      surroundings: "Setting", spaces: "Spaces photographed", exterior: "Exteriors", mixed: "Interiors and exteriors",
      gallery: "View gallery", openPhoto: "Open photo", shot: "Suggested shot",
    },
  },
  pt: {
    title: "Locações para filmagem",
    intro: "Abra uma pasta para percorrer as serras, entrar em um teatro ou seguir por uma estrada de terra. Cada ficha reúne fotos e uma sugestão de enquadramento.",
    all: "Índice geral", filter: "Pastas de locações", locations: "locações", location: "locação",
    frames: "fotos", frame: "Foto", previous: "Foto anterior", next: "Próxima foto",
    select: "Selecionar uma foto", close: "Fechar", gallery: "Galeria de fotos", of: "de",
    shot: "Por trás da câmera", provenance: "Fotografias de referência editadas com IA.",
    expand: "Ampliar foto", collapse: "Sair da vista ampliada", contact: "Consultar sobre uma filmagem",
    contactPath: "/pt/contato/",
    dossier: {
      label: "Ficha da locação", open: "Abrir ficha", back: "Voltar à ficha",
      surroundings: "Ambiente", spaces: "Espaços fotografados", exterior: "Áreas externas", mixed: "Áreas internas e externas",
      gallery: "Ver galeria", openPhoto: "Abrir foto", shot: "Sugestão de enquadramento",
    },
  },
};

export type CatalogCopy = (typeof catalogCopy)["es"];
