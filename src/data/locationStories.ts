/**
 * Referencias locales para los datos de contexto:
 * - Proyecto geoparque, src/data/geosites.ts: Cerro Arequita, Represa Stewart
 *   Vargas, Mesón de las Cañas y Ventorrillo de la Buena Vista.
 * - Proyecto turismo-new-web (Gianna), docs/research-arequita-river.md,
 *   sección «Referencias y alcance geográfico»: alto Santa Lucía y monte ribereño.
 * - Guia_Turistica_Lavalleja_Consolidada_v4.md, secciones «Elegir la zona del
 *   viaje», «Dos horas a pie por el centro de Minas» y «Dos días: Minas,
 *   Penitente y Villa Serrana sin apuro».
 * - Referencia visual: Muestrario Locaciones Lavalleja Filma, colecciones de
 *   extracted_images/improved_with_AI/Locaciones Definidas. Los nombres siguen
 *   los del muestrario. Las propuestas de encuadre son sugerencias editoriales.
 */

interface LocationStory {
  name: string;
  category: string;
  tagline: string;
  story: string;
  shot: string;
}

export const locationStories: Record<string, Record<'es' | 'en' | 'pt', LocationStory>> = {
  "caminos-de-lavalleja": {
    es: {
      name: "Caminos de Lavalleja",
      category: "Campo y caminos",
      tagline: "Lo que aparece después de la curva",
      story: "En las sierras de Lavalleja, una curva puede ocultar un valle entero. El asfalto dibuja una línea nítida entre los pastos y, en los tramos de balasto, el camino toma el mismo color que la tierra.",
      shot: "Encuadrá la curva desde un costado y dejá que el vehículo desaparezca detrás de la loma antes del corte."
    },
    en: {
      name: "Caminos de Lavalleja",
      category: "Rural landscapes",
      tagline: "Beyond the bend",
      story: "A bend in the Lavalleja hills can hide an entire valley. Tarmac draws a sharp line through the grass, while on the gravel stretches the road takes on the colour of the earth.",
      shot: "Frame the bend from the side and hold until the vehicle disappears behind the hill."
    },
    pt: {
      name: "Caminos de Lavalleja",
      category: "Campo e estradas",
      tagline: "Depois da curva",
      story: "Nas serras de Lavalleja, uma curva pode esconder um vale inteiro. O asfalto traça uma linha nítida entre os pastos e, nos trechos de cascalho, a estrada ganha a cor da terra.",
      shot: "Enquadre a curva de lado e espere o veículo desaparecer atrás da colina antes de cortar."
    }
  },
  "castillo-de-batlle": {
    es: {
      name: "Castillo de Batlle",
      category: "Arquitectura",
      tagline: "Una torre recortada contra el cielo",
      story: "El arco de piedra enmarca una franja de campo. Más allá, las almenas de la torre se recortan contra el cielo abierto. Entre los dos encuadres hay una entrada en escena para un relato de misterio.",
      shot: "Empezá con la cámara bajo el arco y cortá a un contrapicado que aísle las almenas contra el cielo."
    },
    en: {
      name: "Castillo de Batlle",
      category: "Architecture",
      tagline: "A tower against the sky",
      story: "A stone arch frames a sliver of countryside. Beyond it, the tower’s battlements stand against open sky. The two views could introduce a character whose destination is still a mystery.",
      shot: "Start under the arch, then cut to a low angle that isolates the battlements against the sky."
    },
    pt: {
      name: "Castillo de Batlle",
      category: "Arquitetura",
      tagline: "Uma torre contra o céu",
      story: "O arco de pedra emoldura uma faixa de campo. Mais adiante, as ameias da torre se desenham contra o céu aberto. Entre esses dois quadros cabe a entrada de uma personagem de mistério.",
      shot: "Comece sob o arco e corte para um plano de baixo para cima que isole as ameias contra o céu."
    }
  },
  "catedral-de-minas": {
    es: {
      name: "Catedral de Minas",
      category: "Arquitectura",
      tagline: "De la calle a la cúpula",
      story: "Desde el entorno de Plaza Libertad, las dos torres orientan la mirada en el centro de Minas. Adentro, los bancos de madera marcan el paso hacia el altar y los arcos en tonos terracota llevan la mirada hasta la cúpula.",
      shot: "Usá el respaldo de un banco como primer término y levantá el cuadro despacio hasta la bóveda."
    },
    en: {
      name: "Catedral de Minas",
      category: "Architecture",
      tagline: "From the street to the dome",
      story: "Seen from the area around Plaza Libertad, the twin towers mark out the cathedral in central Minas. Inside, rows of wooden pews set the pace towards the altar and terracotta-coloured arches draw the eye up to the dome.",
      shot: "Frame a pew back in the foreground and tilt slowly up towards the vault."
    },
    pt: {
      name: "Catedral de Minas",
      category: "Arquitetura",
      tagline: "Da rua à cúpula",
      story: "Nos arredores da Plaza Libertad, as duas torres situam a catedral no centro de Minas. Lá dentro, os bancos de madeira marcam o caminho até o altar, e os arcos em tons de terracota conduzem o olhar à cúpula.",
      shot: "Use o encosto de um banco em primeiro plano e incline a câmera devagar até a abóbada."
    }
  },
  "cerros-de-lavalleja": {
    es: {
      name: "Cerros de Lavalleja",
      category: "Naturaleza",
      tagline: "Un horizonte detrás de otro",
      story: "Una saliente de piedra ocupa todo el primer plano y, al fondo, las cuchillas se superponen en líneas cada vez más suaves. Basta cambiar la distancia focal para pasar de la aspereza de una roca a la escala de las sierras.",
      shot: "Probá un teleobjetivo desde un punto alto para acercar las líneas sucesivas de los cerros en un mismo cuadro."
    },
    en: {
      name: "Cerros de Lavalleja",
      category: "Nature",
      tagline: "One ridge beyond another",
      story: "A rock ledge fills the foreground while successive ridges trace softer lines in the distance. A change of focal length takes the frame from the rough grain of a single rock to the sweep of the hills.",
      shot: "Try a long lens from a high vantage point to draw the successive ridgelines together."
    },
    pt: {
      name: "Cerros de Lavalleja",
      category: "Natureza",
      tagline: "Um horizonte atrás do outro",
      story: "Uma saliência de pedra ocupa o primeiro plano e, ao fundo, as coxilhas se sobrepõem em linhas cada vez mais suaves. Basta mudar a distância focal para passar da textura áspera de uma rocha à escala das serras.",
      shot: "Experimente uma teleobjetiva de um ponto alto para aproximar as linhas sucessivas das colinas no mesmo quadro."
    }
  },
  "estadio-juan-antonio-lavalleja": {
    es: {
      name: "Estadio Juan Antonio Lavalleja",
      category: "Ciudad",
      tagline: "El instante antes de salir a la cancha",
      story: "Desde el túnel, la cancha aparece como un recorte de luz. Afuera, el césped y las gradas azules cambian de golpe la escala del cuadro. Ese pasaje puede contar los nervios de un debut antes de que ruede la pelota.",
      shot: "Seguí las pisadas por la escalera y esperá a la boca del túnel para mostrar el campo entero."
    },
    en: {
      name: "Estadio Juan Antonio Lavalleja",
      category: "City",
      tagline: "The moment before kick-off",
      story: "From the tunnel, the pitch is a patch of light. Outside, the grass and blue terraces give the frame a sudden sense of scale. That transition could tell the story of a nervous debut before anyone kicks a ball.",
      shot: "Follow the player’s footsteps up the stairs and save the wide shot of the pitch for the tunnel exit."
    },
    pt: {
      name: "Estadio Juan Antonio Lavalleja",
      category: "Cidade",
      tagline: "O instante antes de entrar em campo",
      story: "Do túnel, o gramado aparece como um recorte de luz. Do lado de fora, o campo e as arquibancadas azuis mudam de repente a escala do quadro. A passagem pode contar o nervosismo de uma estreia antes de a bola rolar.",
      shot: "Acompanhe os passos pela escada e espere a saída do túnel para revelar o campo inteiro."
    }
  },
  "hotel-parque-de-minas": {
    es: {
      name: "Hotel Parque de Minas",
      category: "Arquitectura",
      tagline: "Cita del otro lado de la puerta giratoria",
      story: "La puerta giratoria y el salón de estar podrían abrir una historia de encuentros. El mismo hotel cambia de registro al pasar a la cocina, al auditorio o a la piscina cubierta, donde la madera y los ventanales se reflejan en el agua.",
      shot: "Usá el giro de la puerta para ocultar un corte y retomar el movimiento con otro personaje en el salón."
    },
    en: {
      name: "Hotel Parque de Minas",
      category: "Architecture",
      tagline: "Meet me beyond the revolving door",
      story: "A revolving door and a lounge could set a story of chance encounters in motion. The same hotel takes on a different character in its kitchen, auditorium and indoor pool, where timber and tall windows are reflected in the water.",
      shot: "Hide a cut in the turn of the door, then pick up the movement with a different character in the lounge."
    },
    pt: {
      name: "Hotel Parque de Minas",
      category: "Arquitetura",
      tagline: "Encontro depois da porta giratória",
      story: "A porta giratória e o salão podem abrir uma história de encontros. O mesmo hotel muda de clima na cozinha, no auditório e na piscina coberta, onde a madeira e as vidraças se refletem na água.",
      shot: "Use o giro da porta para esconder um corte e retome o movimento com outra personagem no salão."
    }
  },
  "isla-de-ombues": {
    es: {
      name: "Isla de Ombúes",
      category: "Naturaleza",
      tagline: "A la altura de las raíces",
      story: "En el monte de ombúes de Arequita, las raíces afloran y los troncos se ramifican cerca del suelo. La luz que se cuela entre las hojas separa una figura del fondo y, unos pasos después, vuelve a esconderla.",
      shot: "Bajá la cámara hasta una raíz y seguí su línea hacia el punto donde el tronco se divide."
    },
    en: {
      name: "Isla de Ombúes",
      category: "Nature",
      tagline: "At root level",
      story: "In Arequita’s ombú grove, the roots break through the soil and the trunks divide close to the ground. Light filtering through the leaves picks a figure out of the background, then hides it again a few steps on.",
      shot: "Get down to the level of an exposed root and follow its line to the fork in the trunk."
    },
    pt: {
      name: "Isla de Ombúes",
      category: "Natureza",
      tagline: "Na altura das raízes",
      story: "No bosque de ombus de Arequita, as raízes afloram e os troncos se ramificam perto do chão. A luz que passa entre as folhas separa uma figura do fundo e, poucos passos depois, volta a escondê-la.",
      shot: "Abaixe a câmera até uma raiz exposta e acompanhe o desenho dela até a bifurcação do tronco."
    }
  },
  "penitente": {
    es: {
      name: "Penitente",
      category: "Naturaleza",
      tagline: "Primero se oye el agua",
      story: "En el Salto del Penitente, el arroyo se abre paso entre la piedra y cae por una pared de roca. Una secuencia puede empezar con el sonido del agua fuera de campo y reservar la vista del salto para su último plano.",
      shot: "Abrí con un detalle de agua corriendo sobre la roca y cortá al plano general de la caída con el mismo sonido."
    },
    en: {
      name: "Penitente",
      category: "Nature",
      tagline: "You hear the water first",
      story: "At Salto del Penitente, a stream finds its way between the rocks and spills over a cliff face. A sequence could open with the water heard off screen and save the first sight of the falls for its final shot.",
      shot: "Open on water running over stone, then carry its sound across the cut to a wide shot of the falls."
    },
    pt: {
      name: "Penitente",
      category: "Natureza",
      tagline: "Primeiro se ouve a água",
      story: "No Salto del Penitente, o arroio abre caminho entre as pedras e despenca por um paredão. Uma sequência pode começar com o som da água fora de campo e guardar a primeira vista da queda para o último plano.",
      shot: "Abra com um detalhe da água correndo sobre a pedra e mantenha o som no corte para o plano geral da queda."
    }
  },
  "plaza-libertad": {
    es: {
      name: "Plaza Libertad",
      category: "Ciudad",
      tagline: "Un encuentro en el centro de Minas",
      story: "El monumento ecuestre a Lavalleja sitúa la escena en el centro de Minas. Alrededor, los bancos bajo los árboles y las veredas que bordean la plaza ofrecen dos distancias para filmar una cita, desde la llegada hasta la primera palabra.",
      shot: "Presentá a los personajes en veredas distintas y reunilos en un mismo cuadro al llegar al banco."
    },
    en: {
      name: "Plaza Libertad",
      category: "City",
      tagline: "A meeting in the heart of Minas",
      story: "The equestrian monument to Lavalleja places the scene in central Minas. Tree-shaded benches and the pavements around the square offer two distances from which to film a meeting, from the first glimpse to the first word.",
      shot: "Introduce the characters on different sides of the square and bring them into the same frame at the bench."
    },
    pt: {
      name: "Plaza Libertad",
      category: "Cidade",
      tagline: "Um encontro no centro de Minas",
      story: "O monumento equestre a Lavalleja situa a cena no centro de Minas. Os bancos à sombra das árvores e as calçadas que contornam a praça dão duas distâncias para filmar um encontro, da chegada até a primeira palavra.",
      shot: "Apresente as personagens em calçadas diferentes e reúna as duas no mesmo quadro quando chegarem ao banco."
    }
  },
  "santa-lucia-arequita": {
    es: {
      name: "Santa Lucía Arequita",
      category: "Naturaleza",
      tagline: "El río al pie de la piedra",
      story: "En el alto Santa Lucía, el río atraviesa el valle entre el Arequita y el cerro de los Cuervos. Las copas del monte ribereño trazan una franja irregular sobre el agua y dejan asomar los paredones volcánicos.",
      shot: "Buscá primero el reflejo del monte en el agua y levantá el cuadro hasta encontrar la roca por encima de las copas."
    },
    en: {
      name: "Santa Lucía Arequita",
      category: "Nature",
      tagline: "A river below the rock face",
      story: "The upper Santa Lucía River runs through the valley between Arequita and Cerro de los Cuervos. The riverside canopy traces an uneven line above the water, with volcanic rock faces visible through the gaps.",
      shot: "Start with the trees reflected in the river, then tilt up to find the rock above the canopy."
    },
    pt: {
      name: "Santa Lucía Arequita",
      category: "Natureza",
      tagline: "O rio ao pé do paredão",
      story: "No alto curso do Santa Lucía, o rio atravessa o vale entre o Arequita e o Cerro de los Cuervos. As copas da mata ciliar traçam uma linha irregular sobre a água, revelando trechos dos paredões vulcânicos.",
      shot: "Comece pelo reflexo das árvores na água e suba o quadro até encontrar a rocha acima das copas."
    }
  },
  "teatro-lavalleja": {
    es: {
      name: "Teatro Lavalleja",
      category: "Arquitectura",
      tagline: "Cuando la sala también actúa",
      story: "Los arcos de ladrillo de la fachada dan paso a una sala de butacas rojas y palcos curvos. Desde el escenario, el patio de butacas vacío puede ser el primer público de un personaje que ensaya a solas.",
      shot: "Situá la cámara al fondo del escenario y dejá a la figura de espaldas frente a las filas de butacas."
    },
    en: {
      name: "Teatro Lavalleja",
      category: "Architecture",
      tagline: "When the auditorium plays a part",
      story: "The brick arches of the façade give way to red seats and curving balconies. Seen from the stage, the empty stalls could be the first audience for a performer rehearsing alone.",
      shot: "Set the camera upstage and frame the performer from behind, facing the rows of empty seats."
    },
    pt: {
      name: "Teatro Lavalleja",
      category: "Arquitetura",
      tagline: "Quando a sala entra em cena",
      story: "Os arcos de tijolo da fachada dão passagem a uma sala de poltronas vermelhas e balcões curvos. Vista do palco, a plateia vazia pode ser o primeiro público de alguém que ensaia a sós.",
      shot: "Posicione a câmera no fundo do palco e enquadre a personagem de costas, diante das fileiras de poltronas."
    }
  },
  "terminal-shopping": {
    es: {
      name: "Terminal Shopping",
      category: "Ciudad",
      tagline: "La distancia de una despedida",
      story: "En la terminal de Minas, la cubierta de los andenes dibuja una larga línea sobre los ómnibus. A pocos pasos, las superficies vidriadas del paseo comercial multiplican las miradas para una escena de llegada o despedida.",
      shot: "Probá encuadrar a quien se queda a través de un vidrio, con el ómnibus que parte en el reflejo."
    },
    en: {
      name: "Terminal Shopping",
      category: "City",
      tagline: "The distance of a goodbye",
      story: "At the Minas terminal, the platform roof draws a long line above the buses. A few steps away, the glass of the shopping arcade offers another line of sight for an arrival or a farewell.",
      shot: "Frame the person staying behind through a pane of glass, with the departing bus in the reflection."
    },
    pt: {
      name: "Terminal Shopping",
      category: "Cidade",
      tagline: "A distância de uma despedida",
      story: "Na rodoviária de Minas, a cobertura das plataformas desenha uma linha comprida sobre os ônibus. A poucos passos, as superfícies de vidro do centro comercial multiplicam os olhares numa cena de chegada ou despedida.",
      shot: "Experimente enquadrar quem fica através de uma vidraça, com o ônibus partindo no reflexo."
    }
  },
  "tradicion-productiva-y-turistica": {
    es: {
      name: "Tradición Productiva y Turística",
      category: "Campo y caminos",
      tagline: "Del campo a la mesa",
      story: "El recorrido reúne ganado en los corrales, hileras de olivos y estantes con hormas de queso. En montaje, la repetición de esas formas puede unir el trabajo del campo con una mesa servida.",
      shot: "Empalmá un detalle circular de una horma de queso con un plato en la mesa, manteniendo el mismo tamaño en cuadro."
    },
    en: {
      name: "Tradición Productiva y Turística",
      category: "Rural landscapes",
      tagline: "From the fields to the table",
      story: "The collection moves from cattle in pens to rows of olive trees and shelves of cheese wheels. In the edit, these repeating shapes could link the work of the countryside to a table set for a meal.",
      shot: "Match the circle of a cheese wheel to a plate on the table, keeping both the same size in frame."
    },
    pt: {
      name: "Tradición Productiva y Turística",
      category: "Campo e estradas",
      tagline: "Do campo à mesa",
      story: "O percurso reúne gado nos currais, fileiras de oliveiras e peças de queijo nas prateleiras. Na montagem, a repetição dessas formas pode ligar o trabalho no campo à mesa posta.",
      shot: "Faça um corte por semelhança entre a peça redonda de queijo e um prato à mesa, mantendo o mesmo tamanho no quadro."
    }
  },
  "villa-serrana": {
    es: {
      name: "Villa Serrana",
      category: "Arquitectura",
      tagline: "Una casa a la altura del paisaje",
      story: "En la Villa Serrana que imaginó Julio Vilamajó, la pendiente forma parte de la arquitectura. Entre el Ventorrillo, el Mesón de las Cañas y el lago Stewart Vargas, la madera y la piedra dan paso a vistas largas del valle.",
      shot: "Encuadrá el valle entre dos vigas para que el paisaje entre en la escena desde el interior."
    },
    en: {
      name: "Villa Serrana",
      category: "Architecture",
      tagline: "A house in the contours of the hills",
      story: "In Julio Vilamajó’s vision for Villa Serrana, the slope is part of the architecture. From the Ventorrillo and the Mesón de las Cañas to Lake Stewart Vargas, timber and stone give way to long views across the valley.",
      shot: "Frame the valley between two beams to bring the landscape into an interior scene."
    },
    pt: {
      name: "Villa Serrana",
      category: "Arquitetura",
      tagline: "Uma casa no desenho da serra",
      story: "Na Villa Serrana imaginada por Julio Vilamajó, a encosta faz parte da arquitetura. Entre o Ventorrillo, o Mesón de las Cañas e o lago Stewart Vargas, a madeira e a pedra dão lugar a vistas longas do vale.",
      shot: "Enquadre o vale entre duas vigas para trazer a paisagem para dentro da cena."
    }
  }
};
