import type { Dictionary } from "./es";

export const pt: Dictionary = {
  meta: {
    title: "Lavalleja Filma · Film Commission do departamento de Lavalleja",
    description:
      "Lavalleja Filma é a film commission departamental de Lavalleja, Uruguai. Um ponto de entrada para produtoras, realizadores e equipes audiovisuais que buscam locações, serviços locais e coordenação de permissões.",
  },
  nav: {
    home: "Início",
    locations: "Locações",
    services: "Serviços",
    permits: "Permissões",
    filming: "Filmar em Lavalleja",
    contact: "Contato",
    language: "Idioma",
  },
  home: {
    slogan: "Lavalleja Filma: serras, memória e paisagem para novas histórias.",
    institutional:
      "Um ponto de entrada para produtoras, realizadores e equipes audiovisuais que buscam locações, serviços locais e coordenação de permissões no departamento de Lavalleja.",
    cta: "Descobrir",
    ctaApply: "Solicitar permissão",
    panels: {
      lavalleja: {
        eyebrow: "Lavalleja Filma",
        title: "Um território para novas histórias.",
        subtitle:
          "Serras, pedra, água, neblina e vilas. Uma film commission moderna a serviço da sua próxima produção.",
      },
      locations: {
        eyebrow: "Locações",
        title: "Paisagens que já contam uma história.",
        subtitle:
          "Villa Serrana, Cerro Arequita, Salto del Penitente, a cidade de Minas e a rede de vilas serranas. O catálogo visual de Lavalleja.",
      },
      services: {
        eyebrow: "Serviços de produção",
        title: "Equipes, técnicos e fornecedores locais.",
        subtitle:
          "Fretes, catering, hospedagem, som, iluminação, maquiagem, drones e mais. Um guia de produção que entende o território.",
      },
      permits: {
        eyebrow: "Permissões",
        title: "Habilitações claras, em duas etapas.",
        subtitle:
          "Solicite um link seguro, preencha o formulário e coordene com a film commission. Sem PDFs intermináveis, sem burocracia cega.",
      },
      contact: {
        eyebrow: "Contato",
        title: "Vamos falar do seu próximo filme.",
        subtitle:
          "Atendimento gratuito para produtoras, scouts, locadores e estudantes. Estamos aqui para ajudar você a filmar em Lavalleja.",
      },
    },
  },
  locations: {
    title: "Locações",
    subtitle:
      "Uma filmoteca natural de serras, quebradas, vilas e arquitetura. Catálogo curado para cinema, publicidade, séries e documentários.",
    filters: {
      all: "Todas",
      sierras: "Serras e paisagens naturais",
      agua: "Cachoeiras, água e quebradas",
      villaSerrana: "Villa Serrana",
      minas: "Minas urbano",
      patrimonio: "Patrimônio e arquitetura",
      rutas: "Rotas e caminhos rurais",
      productivos: "Espaços produtivos / industriais",
      pueblos: "Vilas e ruralidade",
      geoparque: "Geoparque / paisagens geológicas",
    },
    seeDetail: "Ver detalhe",
    detailComingSoon: "Ficha completa em construção.",
    categories: {
      sierras: "Serras",
      agua: "Água",
      villaSerrana: "Villa Serrana",
      minas: "Minas",
      patrimonio: "Patrimônio",
      rutas: "Rotas",
      productivos: "Produtivo",
      pueblos: "Rural",
      geoparque: "Geoparque",
    },
  },
  services: {
    title: "Serviços locais",
    subtitle:
      "Um guia de produção do departamento: fornecedores, técnicos e equipamentos verificados pela film commission.",
    filters: {
      all: "Todos",
      category: "Categoria",
      locality: "Localidade",
    },
    verified: "Verificado",
    pending: "Pendente",
    contactCta: "Contatar",
    categories: {
      fletes: "Fretes e transporte",
      backline: "Backline",
      sonido: "Som",
      iluminacion: "Iluminação",
      catering: "Catering",
      alojamiento: "Hospedagem",
      guias: "Guias locais",
      seguridad: "Segurança",
      banos: "Banheiros químicos",
      generadores: "Geradores",
      talleres: "Oficinas",
      maquillaje: "Maquiagem e figurino",
      fotoVideo: "Fotografia e vídeo",
      drones: "Drones",
      productoras: "Produtoras e técnicos",
    },
  },
  permits: {
    title: "Permissões para filmar",
    subtitle:
      "Coordenamos habilitações municipais, de trânsito e uso de espaços públicos para filmagens no departamento de Lavalleja.",
    step1: {
      eyebrow: "Passo 1 de 2",
      title: "Solicite seu link seguro",
      description:
        "Deixe seu e-mail e enviaremos um link pessoal e intransferível para completar o formulário de filmagem. Expira em 24 horas.",
      emailLabel: "E-mail",
      emailPlaceholder: "producao@exemplo.com",
      acceptLabel:
        "Declaro que desejo iniciar uma solicitação de filmagem e aceito ser contatado pela Lavalleja Filma.",
      captchaLabel: "Verificação de segurança",
      submit: "Enviar link seguro",
      sending: "Enviando…",
      success:
        "Pronto. Confira sua caixa de entrada (e a pasta de spam) e abra o link para completar a solicitação.",
      error: "Não conseguimos processar a solicitação. Tente novamente.",
    },
    step2: {
      eyebrow: "Passo 2 de 2",
      title: "Formulário de filmagem",
      description:
        "Preencha as informações do seu projeto. A film commission responderá por e-mail com os próximos passos e a coordenação correspondente.",
      sections: {
        production: "Dados de produção",
        logistics: "Logística de filmagem",
        needs: "Necessidades e locações",
        contact: "Contato e anexos",
      },
      fields: {
        applicantName: "Nome do responsável",
        companyName: "Produtora / empresa",
        country: "País",
        productionType: "Tipo de produção",
        projectTitle: "Título do projeto",
        projectDescription: "Descrição breve do projeto",
        shootingStart: "Data estimada de início",
        shootingEnd: "Data estimada de conclusão",
        shootingDays: "Quantidade de jornadas",
        crewSize: "Tamanho aproximado da equipe",
        requestedLocations: "Locações solicitadas",
        technicalNeeds: "Necessidades técnicas",
        contactName: "Pessoa de contato",
        contactEmail: "E-mail de contato",
        contactPhone: "Telefone",
        externalLinks: "Links (Drive, dossier, storyboard…)",
        comments: "Comentários adicionais",
      },
      productionTypes: {
        feature: "Longa-metragem",
        short: "Curta-metragem",
        series: "Série",
        documentary: "Documentário",
        commercial: "Publicidade",
        videoclip: "Videoclipe",
        institutional: "Institucional",
        photography: "Fotografia",
        other: "Outro",
      },
      yesNo: {
        yes: "Sim",
        no: "Não",
      },
      flags: {
        drones: "Utilizará drones",
        streetClosure: "Requer cortes de rua",
        trafficSupport: "Requer apoio de trânsito",
        publicSpace: "Requer uso de espaços públicos",
        municipalBuildings: "Requer edifícios ou dependências municipais",
        specialScenes:
          "Haverá cenas com fogo, armas simuladas, animais, efeitos especiais, música amplificada ou filmagens noturnas",
      },
      next: "Próximo",
      previous: "Anterior",
      submit: "Enviar solicitação",
      sending: "Enviando…",
      success: {
        title: "Solicitação enviada",
        subtitle:
          "Recebemos seu pedido. A film commission de Lavalleja analisará e responderá por e-mail nos próximos dias úteis.",
        code: "Código da solicitação",
      },
    },
    invalidToken: {
      title: "Link inválido",
      subtitle:
        "O link que você usou não existe, já foi utilizado ou está vencido. Se quiser iniciar uma nova solicitação, volte ao passo 1.",
      cta: "Voltar ao início",
    },
  },
  filming: {
    title: "Como filmar em Lavalleja",
    subtitle:
      "Tudo o que você precisa saber para produzir no departamento: território, logística, permissões e rede local.",
    sections: {
      why: {
        title: "Por que Lavalleja",
        body:
          "A pouco mais de uma hora e meia de Montevidéu, Lavalleja oferece um mosaico único de serras, pedra, quebradas de água, vilas suspensas no tempo e uma capital departamental ativa. O departamento combina acessibilidade operacional com uma variedade visual que poucas regiões do país podem igualar.",
      },
      territory: {
        title: "Um território compacto e diverso",
        body:
          "Em poucos quilômetros você passa da praça central de Minas às formações graníticas do Cerro Arequita, à arquitetura orgânica de Villa Serrana, às cachoeiras do Penitente e à ruralidade profunda do Geoparque Manantiales Serranos. Menos logística, menos deslocamento, mais planos por jornada.",
      },
      proximity: {
        title: "Proximidade com Montevidéu",
        body:
          "A partir da capital, a produção se instala em Lavalleja e volta no mesmo dia, se necessário. As equipes podem dormir em Minas, em Villa Serrana ou no campo, mantendo base logística a uma distância razoável do porto, aeroportos e fornecedores nacionais.",
      },
      support: {
        title: "Apoio institucional",
        body:
          "A Lavalleja Filma funciona como ponte entre a produção e as áreas municipais, departamentais e nacionais necessárias para filmar. Coordenamos permissões e articulamos com a Intendência, a Direção de Trânsito, a Direção de Cultura e outros órgãos conforme o caso.",
      },
      services: {
        title: "Serviços locais",
        body:
          "Trabalhamos com fornecedores e técnicos do departamento. Fretes, hospedagem, catering, som, iluminação, maquiagem, figurino, oficinas, geradores, banheiros químicos e mais. O guia de serviços é atualizado permanentemente.",
      },
      permits: {
        title: "Permissões e coordenação",
        body:
          "O sistema de solicitações da Lavalleja Filma é gerido em duas etapas: um e-mail verificado que dá acesso a um formulário completo, e uma resposta personalizada da film commission com a coordenação das permissões conforme o caso.",
      },
    },
    faq: {
      title: "Perguntas frequentes",
      items: [
        {
          q: "Quanto custa uma permissão?",
          a: "As permissões municipais e departamentais podem ter custos conforme o caso. A coordenação inicial com a film commission é gratuita e informamos os valores antes de avançar.",
        },
        {
          q: "Quanto demora a habilitação?",
          a: "Depende do tipo de filmagem, das locações e dos órgãos envolvidos. Uma solicitação simples pode ser resolvida em poucos dias úteis. Filmagens com cortes de rua, drones ou cenas especiais exigem prazos maiores.",
        },
        {
          q: "Posso filmar em qualquer lugar?",
          a: "Não. Espaços públicos municipais, dependências do Estado, rotas nacionais, áreas protegidas e propriedades privadas têm regimes diferentes. A film commission orienta caso a caso.",
        },
        {
          q: "Atendem produções internacionais?",
          a: "Sim. Coordenamos com produtoras estrangeiras, compartilhamos informações sobre os benefícios da lei audiovisual e articulamos com o Instituto do Cinema e Audiovisual Nacional (ICAU) quando necessário.",
        },
        {
          q: "Trabalham com estudantes?",
          a: "Sim. A film commission acompanha projetos acadêmicos, curtas de escolas e trabalhos de conclusão com tarifas reduzidas ou isentas conforme o caso.",
        },
      ],
    },
  },
  contact: {
    title: "Contato",
    subtitle:
      "Escreva para dúvidas gerais, assessoria de locações, coordenação com a film commission ou para incluir seu serviço no guia.",
    fields: {
      name: "Nome",
      email: "E-mail",
      subject: "Assunto",
      message: "Mensagem",
      captcha: "Verificação de segurança",
    },
    submit: "Enviar mensagem",
    sending: "Enviando…",
    success: "Recebemos sua mensagem. Responderemos ao e-mail indicado em breve.",
    error: "Não conseguimos enviar a mensagem. Tente novamente.",
  },
  footer: {
    tagline: "Film commission do departamento de Lavalleja, Uruguai.",
    institutional: "Intendência Departamental de Lavalleja",
    sections: "Seções",
    legal: "Informações",
    copyright: "© Lavalleja Filma. Todos os direitos reservados.",
  },
  common: {
    loading: "Carregando…",
    back: "Voltar",
    close: "Fechar",
    required: "Obrigatório",
    optional: "Opcional",
  },
};
