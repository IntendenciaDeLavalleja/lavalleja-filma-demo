export type ServiceCategory =
  | "fletes"
  | "backline"
  | "sonido"
  | "iluminacion"
  | "catering"
  | "alojamiento"
  | "guias"
  | "seguridad"
  | "banos"
  | "generadores"
  | "talleres"
  | "maquillaje"
  | "fotoVideo"
  | "drones"
  | "productoras";

export interface LocalService {
  id: string;
  name: string;
  category: ServiceCategory;
  locality: string;
  contact: string;
  phone?: string;
  email?: string;
  website?: string;
  description: { es: string; en: string; pt: string };
  tags: string[];
  verified: boolean;
}

export const localServices: LocalService[] = [
  {
    id: "fletes-lavalleja",
    name: "Fletes y Transportes del Este",
    category: "fletes",
    locality: "Minas",
    contact: "Esteban Rodríguez",
    phone: "+598 99 123 456",
    email: "fletes@ejemplo.uy",
    description: {
      es: "Camiones y utilitarios para transporte de equipos, generadores y carga pesada. Disponibilidad para rodar en zonas rurales y caminos serranos.",
      en: "Trucks and utility vehicles for transporting gear, generators and heavy loads. Available for shoots in rural areas and hill roads.",
      pt: "Caminhões e utilitários para transporte de equipamentos, geradores e carga pesada. Disponibilidade para filmagens em áreas rurais e estradas de serra.",
    },
    tags: ["transporte", "camión", "utilitario"],
    verified: true,
  },
  {
    id: "backline-mv",
    name: "Backline Lavalleja",
    category: "backline",
    locality: "Minas",
    contact: "Mariana Varela",
    phone: "+598 99 222 333",
    email: "backline@ejemplo.uy",
    description: {
      es: "Backline básico para producciones pequeñas y medianas. Amplificadores, batería, mic stands, cables y accesorios. Presupuesto por jornada.",
      en: "Basic backline for small and medium productions. Amps, drum kit, mic stands, cables and accessories. Daily rate available.",
      pt: "Backline básico para produções pequenas e médias. Amplificadores, bateria, pedestais de microfone, cabos e acessórios. Orçamento por diária.",
    },
    tags: ["backline", "instrumentos", "sonido"],
    verified: true,
  },
  {
    id: "sonido-serranias",
    name: "Audio Serranías",
    category: "sonido",
    locality: "Minas",
    contact: "Diego Sosa",
    phone: "+598 99 333 444",
    email: "audio@ejemplo.uy",
    description: {
      es: "Sonidistas, microfonía, mixer portátil y monitoreo para ficciones, documentales y piezas publicitarias. Grabación de ambientes en exteriores.",
      en: "Sound mixers, microphones, portable mixer and monitoring for fiction, documentary and advertising shoots. Field recording available.",
      pt: "Sonoplastas, microfones, mesa portátil e monitoramento para ficções, documentários e peças publicitárias. Gravação de ambientes externos.",
    },
    tags: ["sonido", "mezcla", "grabación"],
    verified: true,
  },
  {
    id: "iluminacion-cielo",
    name: "Iluminación Cielo Abierto",
    category: "iluminacion",
    locality: "Minas",
    contact: "Lucía Pérez",
    phone: "+598 99 444 555",
    email: "luz@ejemplo.uy",
    description: {
      es: "Kits de iluminación LED para rodajes en exteriores y locaciones interiores. Asesoría en planes de luz y flagger. Equipos en régimen de alquiler.",
      en: "LED lighting kits for outdoor and indoor location shoots. Lighting design and flagging. Equipment available for rent.",
      pt: "Kits de iluminação LED para filmagens em exteriores e locações internas. Assessoria em planos de luz e bandeiramento. Equipamentos para aluguel.",
    },
    tags: ["iluminación", "LED", "alquiler"],
    verified: false,
  },
  {
    id: "catering-olla",
    name: "La Olla Catering",
    category: "catering",
    locality: "Minas",
    contact: "Camila Techera",
    phone: "+598 99 555 666",
    email: "catering@ejemplo.uy",
    description: {
      es: "Catering para rodajes, opciones vegetarianas, celíacas y veganas. Comida casera, abundante y pensada para jornadas largas de filmación.",
      en: "Set catering for productions, with vegetarian, vegan and gluten-free options. Homemade, generous meals designed for long shooting days.",
      pt: "Catering para filmagens, com opções vegetarianas, veganas e sem glúten. Comida caseira, abundante e pensada para jornadas longas.",
    },
    tags: ["catering", "comida", "vegano"],
    verified: true,
  },
  {
    id: "alojamiento-posada",
    name: "Posada del Verdún",
    category: "alojamiento",
    locality: "Minas",
    contact: "Recepción",
    phone: "+598 44 2222",
    email: "reservas@ejemplo.uy",
    website: "https://ejemplo.uy",
    description: {
      es: "Alojamiento con tarifas preferenciales para producciones. Habitaciones dobles y triples, desayuno y conexión Wi-Fi. A 5 minutos del centro de Minas.",
      en: "Lodging with special rates for productions. Double and triple rooms, breakfast and Wi-Fi. 5 minutes from downtown Minas.",
      pt: "Hospedagem com tarifas especiais para produções. Quartos duplos e triplos, café da manhã e Wi-Fi. A 5 minutos do centro de Minas.",
    },
    tags: ["hotel", "posada", "centro"],
    verified: true,
  },
  {
    id: "guias-serra",
    name: "Guías Locales de la Sierra",
    category: "guias",
    locality: "Villa Serrana",
    contact: "Pablo Silvera",
    phone: "+598 99 666 777",
    email: "guias@ejemplo.uy",
    description: {
      es: "Locadores y guías que conocen cada camino, cada piedra y cada mejor hora de luz de la sierra. Ideales para scouts y segundas unidades.",
      en: "Location managers and guides who know every path, every stone and the best light hour on the hills. Perfect for scouts and second units.",
      pt: "Locadores e guias que conhecem cada caminho, cada pedra e a melhor hora de luz na serra. Ideais para scouts e segundas unidades.",
    },
    tags: ["scout", "guía", "sierras"],
    verified: true,
  },
  {
    id: "seguridad-lavalleja",
    name: "Vigilancia Lavalleja",
    category: "seguridad",
    locality: "Minas",
    contact: "Operaciones",
    phone: "+598 99 777 888",
    email: "operaciones@ejemplo.uy",
    description: {
      es: "Servicio de seguridad privada para rodajes, control de accesos en set, custodia de equipos y coordinación con tránsito municipal.",
      en: "Private security for shoots, set access control, equipment custody and coordination with municipal traffic.",
      pt: "Segurança privada para filmagens, controle de acessos no set, custódia de equipamentos e coordenação com o trânsito municipal.",
    },
    tags: ["seguridad", "set", "custodia"],
    verified: false,
  },
  {
    id: "banos-quimicos",
    name: "Baños del Este",
    category: "banos",
    locality: "Minas",
    contact: "Comercial",
    phone: "+598 99 888 999",
    email: "comercial@ejemplo.uy",
    description: {
      es: "Alquiler y limpieza de baños químicos para rodajes en exteriores, eventos y locaciones rurales. Servicio diario disponible.",
      en: "Rental and cleaning of portable restrooms for outdoor shoots, events and rural locations. Daily service available.",
      pt: "Aluguel e limpeza de banheiros químicos para filmagens em exteriores, eventos e locações rurais. Serviço diário disponível.",
    },
    tags: ["baños", "exteriores", "logística"],
    verified: true,
  },
  {
    id: "generadores-rivera",
    name: "Generadores Rivera",
    category: "generadores",
    locality: "Minas",
    contact: "Andrés Lima",
    phone: "+598 99 101 202",
    email: "energia@ejemplo.uy",
    description: {
      es: "Generadores eléctricos de distintas potencias, traslado, combustible y operación. Solución para locaciones sin red o con потребos altos.",
      en: "Electric generators of various sizes, with delivery, fuel and operation. Solutions for off-grid locations or high-demand shoots.",
      pt: "Geradores elétricos de várias potências, com transporte, combustível e operação. Solução para locações sem rede ou de alta demanda.",
    },
    tags: ["generador", "energía", "logística"],
    verified: true,
  },
  {
    id: "talleres-herreria",
    name: "Herrería La Sierra",
    category: "talleres",
    locality: "Minas",
    contact: "Taller",
    phone: "+598 99 303 404",
    email: "taller@ejemplo.uy",
    description: {
      es: "Herrería, carpintería y soldadura para construcción de props, soportes y adaptaciones de utilería. Trabajo a medida con plazos cortos.",
      en: "Blacksmith, carpentry and welding work for prop building, supports and custom grip adaptations. Short turnaround jobs.",
      pt: "Ferraria, marcenaria e soldagem para construção de adereços, suportes e adaptações de cenografia. Trabalhos rápidos sob medida.",
    },
    tags: ["taller", "herrería", "carpintería"],
    verified: false,
  },
  {
    id: "vestuario-vestier",
    name: "Vestier Lavalleja",
    category: "maquillaje",
    locality: "Minas",
    contact: "Florencia Maidana",
    phone: "+598 99 404 505",
    email: "vestuario@ejemplo.uy",
    description: {
      es: "Maquillaje, peluquería y vestuario para cine, publicidad y teatro. Prendas de época, accesorios y styling para personajes rurales y contemporáneos.",
      en: "Makeup, hair and wardrobe for film, advertising and theater. Period pieces, accessories and styling for rural and contemporary characters.",
      pt: "Maquiagem, cabelo e figurino para cinema, publicidade e teatro. Peças de época, acessórios e styling para personagens rurais e contemporâneos.",
    },
    tags: ["maquillaje", "vestuario", "styling"],
    verified: true,
  },
  {
    id: "foto-video-local",
    name: "Estudio Penumbra",
    category: "fotoVideo",
    locality: "Minas",
    contact: "Joaquín Barrios",
    phone: "+598 99 505 606",
    email: "estudio@ejemplo.uy",
    website: "https://ejemplo.uy",
    description: {
      es: "Fotógrafos y videógrafos locales para back-up material, making of, contenido para prensa y fotografía fija de producción.",
      en: "Local photographers and videographers for backup material, behind-the-scenes, press content and production stills.",
      pt: "Fotógrafos e videógrafos locais para material de backup, making of, conteúdo de imprensa e stills de produção.",
    },
    tags: ["fotografía", "making of", "stills"],
    verified: true,
  },
  {
    id: "drones-aereos",
    name: "Aéreos Lavalleja",
    category: "drones",
    locality: "Minas",
    contact: "Sebastián Núñez",
    phone: "+598 99 606 707",
    email: "drones@ejemplo.uy",
    description: {
      es: "Operadores de drone habilitados DINACIA, equipos 4K y FPV. Tomas aéreas de sierras, quebradas, ríos y pueblos. Coordinación de vuelo y permisos.",
      en: "DINACIA licensed drone operators, 4K and FPV equipment. Aerial shots of hills, ravines, rivers and villages. Flight planning and permit handling.",
      pt: "Operadores de drone habilitados pela DINACIA, equipamentos 4K e FPV. Planos aéreos de serras, quebradas, rios e vilas. Planejamento de voo e licenças.",
    },
    tags: ["drone", "aéreo", "FPV"],
    verified: true,
  },
  {
    id: "productoras-locales",
    name: "Productoras del Departamento",
    category: "productoras",
    locality: "Minas, Villa Serrana, José Batlle y Ordóñez",
    contact: "Coordinación",
    email: "coordinacion@ejemplo.uy",
    description: {
      es: "Red de productoras y técnicos locales con experiencia en cine, publicidad y documentales. Equipos reducidos para segundas unidades y servicios de producción.",
      en: "Network of local production companies and technicians with experience in film, advertising and documentary. Small crews for second units and production services.",
      pt: "Rede de produtoras e técnicos locais com experiência em cinema, publicidade e documentários. Equipes pequenas para segundas unidades e serviços de produção.",
    },
    tags: ["productora", "técnicos", "segunda unidad"],
    verified: true,
  },
];
