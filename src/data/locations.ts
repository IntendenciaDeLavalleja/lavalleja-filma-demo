export type LocationCategory =
  | "sierras"
  | "agua"
  | "villaSerrana"
  | "minas"
  | "patrimonio"
  | "rutas"
  | "productivos"
  | "pueblos"
  | "geoparque";

export interface LocationItem {
  id: string;
  slug: string;
  name: { es: string; en: string; pt: string };
  category: LocationCategory;
  locality: string;
  description: { es: string; en: string; pt: string };
  tags: { es: string[]; en: string[]; pt: string[] };
  image?: string;
  bestLight?: string;
}

export const locations: LocationItem[] = [
  {
    id: "villa-serrana",
    slug: "villa-serrana",
    name: {
      es: "Villa Serrana",
      en: "Villa Serrana",
      pt: "Villa Serrana",
    },
    category: "villaSerrana",
    locality: "Villa Serrana",
    description: {
      es: "Pueblo serrano de arquitectura orgánica integrado al paisaje de roca y bosque. Calles de piedra, casas de piedra y tejados rojos, plaza central con vista a las sierras. Icono del cine y la fotografía uruguayos.",
      en: "Hill town with organic architecture blended into the rock and forest landscape. Stone streets, stone houses and red roofs, central square facing the hills. An icon of Uruguayan film and photography.",
      pt: "Vila serrana de arquitetura orgânica integrada à paisagem de rocha e bosque. Ruas de pedra, casas de pedra e telhados vermelhos, praça central com vista para as serras. Ícone do cinema e da fotografia uruguaia.",
    },
    tags: {
      es: ["arquitectura", "pueblo", "piedra", "sierras", "atardecer"],
      en: ["architecture", "village", "stone", "hills", "golden hour"],
      pt: ["arquitetura", "vila", "pedra", "serras", "pôr do sol"],
    },
    image: "/locaciones/villa-serrana/pagina_13_foto_05.webp",
    bestLight: "Golden hour / atardecer",
  },
  {
    id: "cerro-arequita",
    slug: "cerro-arequita",
    name: {
      es: "Cerro Arequita",
      en: "Cerro Arequita",
      pt: "Cerro Arequita",
    },
    category: "geoparque",
    locality: "Arequita",
    description: {
      es: "Formación volcánica aislada en plena sierra, declarada paisaje natural protegido. Senderos entre bloques de piedra, miradores a 360°, y al pie el Parque Salus con su lago y forestación.",
      en: "Isolated volcanic formation in the heart of the hills, declared a protected natural landscape. Trails between stone blocks, 360° viewpoints and, at its foot, Salus Park with its lake and woodland.",
      pt: "Formação vulcânica isolada no meio da serra, declarada paisagem natural protegida. Trilhas entre blocos de pedra, mirantes 360° e, ao pé, o Parque Salus com seu lago e bosque.",
    },
    tags: {
      es: ["geoparque", "volcán", "mirador", "senderismo"],
      en: ["geopark", "volcano", "viewpoint", "hiking"],
      pt: ["geoparque", "vulcão", "mirante", "trilhas"],
    },
    image: "/locaciones/santa-lucia-arequita/pagina_02_foto_04.webp",
    bestLight: "Mañana / late morning",
  },
  {
    id: "salto-del-penitente",
    slug: "salto-del-penitente",
    name: {
      es: "Salto del Penitente",
      en: "Salto del Penitente",
      pt: "Salto del Penitente",
    },
    category: "agua",
    locality: "Minas",
    description: {
      es: "Cascada de unos 60 metros sobre el arroyo Penitente, enmarcada por paredes verticales de roca y monte nativo. Una quebrada con acústica natural y luz filtrada entre los árboles.",
      en: "Around 60 meters high waterfall over the Penitente creek, framed by vertical rock walls and native forest. A ravine with natural acoustics and filtered light through the trees.",
      pt: "Cachoeira de cerca de 60 metros sobre o arroio Penitente, emoldurada por paredes verticais de rocha e mata nativa. Uma quebrada com acústica natural e luz filtrada entre as árvores.",
    },
    tags: {
      es: ["cascada", "agua", "quebrada", "monte nativo"],
      en: ["waterfall", "water", "ravine", "native forest"],
      pt: ["cachoeira", "água", "quebrada", "mata nativa"],
    },
    image: "/locaciones/penitente/pagina_02_foto_03.webp",
    bestLight: "Mediodía con sol filtrado",
  },
  {
    id: "minas-centro",
    slug: "minas-centro",
    name: {
      es: "Minas centro",
      en: "Minas downtown",
      pt: "Minas centro",
    },
    category: "minas",
    locality: "Minas",
    description: {
      es: "Casco histórico de la capital departamental. Plaza Libertad, edificios de fachada continua, calles empedradas, cafés antiguos y la explanada de la Intendencia con vista a las sierras del Verdún.",
      en: "Historic downtown of the departmental capital. Plaza Libertad, continuous façade buildings, cobblestone streets, old cafés and the Intendencia esplanade facing the Verdún hills.",
      pt: "Centro histórico da capital departamental. Praça Libertad, prédios de fachada contínua, ruas de pedra, cafés antigos e a esplanada da Intendência com vista para as serras do Verdún.",
    },
    tags: {
      es: ["urbano", "patrimonio", "plaza", "fachadas"],
      en: ["urban", "heritage", "square", "façades"],
      pt: ["urbano", "patrimônio", "praça", "fachadas"],
    },
    image: "/locaciones/plaza-libertad/pagina_37_foto_04.webp",
    bestLight: "Atardecer / luz rasante",
  },
  {
    id: "parque-rodo",
    slug: "parque-rodo",
    name: {
      es: "Parque Rodó",
      en: "Parque Rodó",
      pt: "Parque Rodó",
    },
    category: "minas",
    locality: "Minas",
    description: {
      es: "Parque público de monte y quebrada con saltos de agua, senderos sombreados, antiguas construcciones de piedra y un anfiteatro natural. El pulmón verde de Minas.",
      en: "Public park with woodland and ravine, waterfalls, shaded trails, old stone constructions and a natural amphitheater. The green lung of Minas.",
      pt: "Parque público com bosque e quebrada, cachoeiras, trilhas sombreadas, antigas construções de pedra e um anfiteatro natural. O pulmão verde de Minas.",
    },
    tags: {
      es: ["parque", "urbano", "cascada", "senderos"],
      en: ["park", "urban", "waterfall", "trails"],
      pt: ["parque", "urbano", "cachoeira", "trilhas"],
    },
    bestLight: "Mañana con niebla",
  },
  {
    id: "valle-hilo-de-la-vida",
    slug: "valle-hilo-de-la-vida",
    name: {
      es: "Valle del Hilo de la Vida",
      en: "Valle del Hilo de la Vida",
      pt: "Vale do Hilo de la Vida",
    },
    category: "pueblos",
    locality: "Zona rural de Lavalleja",
    description: {
      es: "Valle rural con cursos de agua, pequeños puentes de piedra, alambrados antiguos y siluetas de sierras bajas. Una postal del campo profundo del departamento.",
      en: "Rural valley with streams, small stone bridges, old fences and silhouettes of low hills. A postcard of the deep countryside of the department.",
      pt: "Vale rural com cursos d'água, pequenas pontes de pedra, cercas antigas e silhuetas de serras baixas. Um cartão postal do campo profundo do departamento.",
    },
    tags: {
      es: ["rural", "valle", "puentes", "ganadería"],
      en: ["rural", "valley", "bridges", "cattle"],
      pt: ["rural", "vale", "pontes", "pecuária"],
    },
    bestLight: "Mañana con niebla baja",
  },
  {
    id: "solis-de-mataojo",
    slug: "solis-de-mataojo",
    name: {
      es: "Solís de Mataojo",
      en: "Solís de Mataojo",
      pt: "Solís de Mataojo",
    },
    category: "pueblos",
    locality: "Solís de Mataojo",
    description: {
      es: "Pequeño pueblo con estación de tren histórica, calle principal con casas bajas de galería, monte indígena sobre el río Mataojo y silencio interrumpido por el canto de los pájaros.",
      en: "Small town with a historic train station, main street with low gallery houses, indigenous forest along the Mataojo river, and a silence broken only by birdsong.",
      pt: "Pequena vila com estação de trem histórica, rua principal com casas baixas de galeria, mata indígena sobre o rio Mataojo e silêncio quebrado pelo canto dos pássaros.",
    },
    tags: {
      es: ["pueblo", "estación", "río", "monte"],
      en: ["village", "station", "river", "forest"],
      pt: ["vila", "estação", "rio", "mata"],
    },
    bestLight: "Tarde / golden hour",
  },
  {
    id: "camino-serrano",
    slug: "camino-serrano",
    name: {
      es: "Camino serrano",
      en: "Sierras road",
      pt: "Caminho serrano",
    },
    category: "rutas",
    locality: "Tramo Minas – Villa Serrana",
    description: {
      es: "Ruta sinuosa entre sierras, con curvas cerradas, miradores naturales y cambios constantes de luz. Carretera icónica para planos de viaje y persecuciones en el paisaje.",
      en: "Winding road through the hills, with sharp curves, natural viewpoints and constant light changes. An iconic road for travel and chase scenes in the landscape.",
      pt: "Estrada sinuosa entre serras, com curvas fechadas, mirantes naturais e mudanças constantes de luz. Estrada icônica para cenas de viagem e perseguição na paisagem.",
    },
    tags: {
      es: ["ruta", "sierras", "miradores", "curvas"],
      en: ["road", "hills", "viewpoints", "curves"],
      pt: ["estrada", "serras", "mirantes", "curvas"],
    },
    bestLight: "Mañana y atardecer",
  },
  {
    id: "geoparque-manantiales",
    slug: "geoparque-manantiales",
    name: {
      es: "Geoparque Manantiales Serrranos",
      en: "Manantiales Serranos Geopark",
      pt: "Geoparque Manantiales Serranos",
    },
    category: "geoparque",
    locality: "Polanco – Villa del Rosario",
    description: {
      es: "Paisaje geológico singular: cerros de cuarcita, antiguas canteras, manantiales de agua cristalina y un cielo abierto que convierte la luz en protagonista. Ideal para relatos místicos y ciencia.",
      en: "A singular geological landscape: quartzite hills, old quarries, crystalline water springs and an open sky that turns light into a protagonist. Ideal for mystical and science-driven stories.",
      pt: "Paisagem geológica singular: cerros de quartzito, antigas pedreiras, nascentes de água cristalina e um céu aberto que faz da luz a protagonista. Ideal para narrativas místicas e científicas.",
    },
    tags: {
      es: ["geoparque", "geología", "canteras", "manantiales"],
      en: ["geopark", "geology", "quarries", "springs"],
      pt: ["geoparque", "geologia", "pedreiras", "nascentes"],
    },
    bestLight: "Amanecer y atardecer",
  },
  {
    id: "estacion-jbye-ordonez",
    slug: "estacion-jose-batlle-y-ordonez",
    name: {
      es: "Estación José Batlle y Ordóñez",
      en: "José Batlle y Ordóñez Station",
      pt: "Estação José Batlle y Ordóñez",
    },
    category: "patrimonio",
    locality: "José Batlle y Ordóñez",
    description: {
      es: "Antigua estación ferroviaria restaurada como pieza de patrimonio industrial. Galpones, andenes, señales y vagones detenidos en el tiempo. Perfecta para relatos de época y westerns rurales.",
      en: "Old railway station restored as a piece of industrial heritage. Warehouses, platforms, signals and wagons frozen in time. Perfect for period stories and rural westerns.",
      pt: "Antiga estação ferroviária restaurada como peça de patrimônio industrial. Galpões, plataformas, sinais e vagões parados no tempo. Perfeita para narrativas de época e westerns rurais.",
    },
    tags: {
      es: ["patrimonio", "ferrocarril", "estación", "época"],
      en: ["heritage", "railway", "station", "period"],
      pt: ["patrimônio", "ferrovia", "estação", "época"],
    },
    bestLight: "Tarde",
  },
  {
    id: "produccion-agropecuaria",
    slug: "establecimiento-productivo",
    name: {
      es: "Establecimiento productivo",
      en: "Productive estate",
      pt: "Estabelecimento produtivo",
    },
    category: "productivos",
    locality: "Zona rural de Lavalleja",
    description: {
      es: "Campos de producción ganadera y olivícola con instalaciones operativas, galpones, maquinaria rural y alambrados. Locación para piezas de trabajo, vida rural y operaciones logísticas.",
      en: "Cattle and olive production fields with working facilities, warehouses, rural machinery and fences. A location for branded work, rural life and logistic operations.",
      pt: "Campos de produção pecuária e olivícola com instalações operativas, galpões, maquinaria rural e cercas. Locação para peças institucionais, vida rural e operações logísticas.",
    },
    tags: {
      es: ["ganadería", "olivícola", "galpón", "rural"],
      en: ["cattle", "olive", "warehouse", "rural"],
      pt: ["pecuária", "olivícola", "galpão", "rural"],
    },
    image: "/locaciones/tradicion-productiva-y-turistica/pagina_10_foto_02.webp",
    bestLight: "Mañana",
  },
  {
    id: "patrimonio-arquitectonico",
    slug: "patrimonio-arquitectonico",
    name: {
      es: "Arquitectura patrimonial",
      en: "Heritage architecture",
      pt: "Arquitetura patrimonial",
    },
    category: "patrimonio",
    locality: "Minas y pueblos del departamento",
    description: {
      es: "Casas de estilo italianizante, fachadas de piedra, galerías de hierro, templos y edificios públicos de fines del siglo XIX y principios del XX. Capas de historia para cámara.",
      en: "Italianate houses, stone façades, iron galleries, temples and public buildings from the late 19th and early 20th centuries. Layers of history for the camera.",
      pt: "Casas italianas, fachadas de pedra, galerias de ferro, templos e edifícios públicos do final do século XIX e início do XX. Camadas de história para a câmera.",
    },
    tags: {
      es: ["patrimonio", "italianizante", "piedra", "galerías"],
      en: ["heritage", "italianate", "stone", "galleries"],
      pt: ["patrimônio", "italianizante", "pedra", "galerias"],
    },
    image: "/locaciones/catedral-de-minas/pagina_25_foto_01.webp",
    bestLight: "Tarde",
  },
];
