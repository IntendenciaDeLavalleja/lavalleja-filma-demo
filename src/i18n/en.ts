import type { Dictionary } from "./es";

export const en: Dictionary = {
  meta: {
    title: "Lavalleja Filma · Department of Lavalleja Film Commission",
    description:
      "Lavalleja Filma is the departmental film commission of Lavalleja, Uruguay. A single entry point for producers, filmmakers and audiovisual crews looking for locations, local services and permit coordination.",
  },
  nav: {
    home: "Home",
    locations: "Locations",
    services: "Services",
    permits: "Permits",
    filming: "Filming in Lavalleja",
    contact: "Contact",
    language: "Language",
  },
  home: {
    slogan: "Lavalleja Filma: hills, memory and landscape for new stories.",
    institutional:
      "A single entry point for producers, filmmakers and audiovisual crews looking for locations, local services and permit coordination across the department of Lavalleja.",
    cta: "Discover",
    ctaApply: "Apply for a permit",
    panels: {
      lavalleja: {
        eyebrow: "Lavalleja Filma",
        title: "A territory for new stories.",
        subtitle:
          "Hills, stone, water, mist and small towns. A modern film commission at the service of your next production.",
      },
      locations: {
        eyebrow: "Locations",
        title: "Landscapes that already tell a story.",
        subtitle:
          "Villa Serrana, Cerro Arequita, Salto del Penitente, the city of Minas and the network of hill towns. The visual catalog of Lavalleja.",
      },
      services: {
        eyebrow: "Production services",
        title: "Local crews, technicians and suppliers.",
        subtitle:
          "Transport, catering, lodging, sound, lighting, makeup, drones and more. A production guide that truly knows the territory.",
      },
      permits: {
        eyebrow: "Permits",
        title: "Clear permits, in two steps.",
        subtitle:
          "Request a secure link, complete the form and coordinate with the film commission. No endless PDFs, no blind bureaucracy.",
      },
      contact: {
        eyebrow: "Contact",
        title: "Let's talk about your next film.",
        subtitle:
          "Free advisory for producers, scouts, location managers and students. We're here to help you shoot in Lavalleja.",
      },
    },
  },
  locations: {
    title: "Locations",
    subtitle:
      "A natural film library of hills, ravines, small towns and architecture. Curated catalog for film, advertising, series and documentary.",
    filters: {
      all: "All",
      sierras: "Hills and natural landscapes",
      agua: "Waterfalls, rivers and ravines",
      villaSerrana: "Villa Serrana",
      minas: "Minas downtown",
      patrimonio: "Heritage and architecture",
      rutas: "Routes and rural roads",
      productivos: "Productive / industrial spaces",
      pueblos: "Villages and rurality",
      geoparque: "Geopark / geological landscapes",
    },
    seeDetail: "View detail",
    detailComingSoon: "Full location sheet coming soon.",
    categories: {
      sierras: "Hills",
      agua: "Water",
      villaSerrana: "Villa Serrana",
      minas: "Minas",
      patrimonio: "Heritage",
      rutas: "Routes",
      productivos: "Productive",
      pueblos: "Rural",
      geoparque: "Geopark",
    },
  },
  services: {
    title: "Local services",
    subtitle:
      "A production guide for the department: suppliers, technicians and equipment verified by the film commission.",
    filters: {
      all: "All",
      category: "Category",
      locality: "Locality",
    },
    verified: "Verified",
    pending: "Pending",
    contactCta: "Contact",
    categories: {
      fletes: "Transport and freight",
      backline: "Backline",
      sonido: "Sound",
      iluminacion: "Lighting",
      catering: "Catering",
      alojamiento: "Lodging",
      guias: "Local guides",
      seguridad: "Security",
      banos: "Portable restrooms",
      generadores: "Generators",
      talleres: "Workshops",
      maquillaje: "Makeup and wardrobe",
      fotoVideo: "Photo and video",
      drones: "Drones",
      productoras: "Production companies and technicians",
    },
  },
  permits: {
    title: "Filming permits",
    subtitle:
      "We coordinate municipal, traffic and public space permits for shootings across the department of Lavalleja.",
    step1: {
      eyebrow: "Step 1 of 2",
      title: "Request your secure link",
      description:
        "Leave us your email and we will send you a personal, single-use link to complete the filming application form. It expires in 24 hours.",
      emailLabel: "Email address",
      emailPlaceholder: "production@example.com",
      acceptLabel:
        "I declare I wish to start a filming application and accept to be contacted by Lavalleja Filma.",
      captchaLabel: "Security check",
      submit: "Send secure link",
      sending: "Sending…",
      success:
        "Done. Check your inbox (and your spam folder) and open the link to complete the application.",
      error: "We couldn't process the request. Please try again.",
    },
    step2: {
      eyebrow: "Step 2 of 2",
      title: "Filming application form",
      description:
        "Fill in the information about your project. The film commission will reply by email with the next steps and the corresponding coordination.",
      sections: {
        production: "Production data",
        logistics: "Shooting logistics",
        needs: "Needs and locations",
        contact: "Contact and attachments",
      },
      fields: {
        applicantName: "Applicant name",
        companyName: "Production company",
        country: "Country",
        productionType: "Production type",
        projectTitle: "Project title",
        projectDescription: "Short project description",
        shootingStart: "Estimated start date",
        shootingEnd: "Estimated end date",
        shootingDays: "Number of shooting days",
        crewSize: "Approximate crew size",
        requestedLocations: "Requested locations",
        technicalNeeds: "Technical needs",
        contactName: "Contact person",
        contactEmail: "Contact email",
        contactPhone: "Phone",
        externalLinks: "Links (Drive, dossier, storyboard…)",
        comments: "Additional comments",
      },
      productionTypes: {
        feature: "Feature film",
        short: "Short film",
        series: "Series",
        documentary: "Documentary",
        commercial: "Commercial",
        videoclip: "Music video",
        institutional: "Institutional",
        photography: "Photography",
        other: "Other",
      },
      yesNo: {
        yes: "Yes",
        no: "No",
      },
      flags: {
        drones: "Will use drones",
        streetClosure: "Requires street closures",
        trafficSupport: "Requires traffic support",
        publicSpace: "Requires public spaces",
        municipalBuildings: "Requires municipal buildings or facilities",
        specialScenes:
          "Will include scenes with fire, simulated weapons, animals, special effects, amplified music or night shoots",
      },
      next: "Next",
      previous: "Previous",
      submit: "Submit application",
      sending: "Sending…",
      success: {
        title: "Application submitted",
        subtitle:
          "We received your request. The Lavalleja film commission will review it and reply by email in the next business days.",
        code: "Application code",
      },
    },
    invalidToken: {
      title: "Invalid link",
      subtitle:
        "The link you used does not exist, has already been used, or has expired. If you want to start a new application, go back to step 1.",
      cta: "Start over",
    },
  },
  filming: {
    title: "Filming in Lavalleja",
    subtitle:
      "Everything you need to know to produce in the department: territory, logistics, permits and the local network.",
    sections: {
      why: {
        title: "Why Lavalleja",
        body:
          "Just over an hour and a half from Montevideo, Lavalleja offers a unique mosaic of hills, stone, water ravines, towns frozen in time and a lively departmental capital. The department combines operational accessibility with a visual variety that few regions in the country can match.",
      },
      territory: {
        title: "A compact, diverse territory",
        body:
          "Within a few kilometers you go from the central square of Minas to the granite formations of Cerro Arequita, to the organic architecture of Villa Serrana, to the waterfalls of Penitente, and to the deep rurality of the Manantiales Serranos Geopark. Less logistics, shorter moves, more shots per day.",
      },
      proximity: {
        title: "Close to Montevideo",
        body:
          "From the capital, your crew can set up base in Lavalleja and return the same day if needed. Teams can sleep in Minas, in Villa Serrana or in the countryside, while keeping logistics reasonably close to the port, airports and national suppliers.",
      },
      support: {
        title: "Institutional support",
        body:
          "Lavalleja Filma acts as the bridge between the production and the municipal, departmental and national areas required to film. We coordinate permits and connect you with the Intendencia, the Transit Authority, the Culture Directorate and other agencies as needed.",
      },
      services: {
        title: "Local services",
        body:
          "We work with local suppliers and technicians from the department. Freight, lodging, catering, sound, lighting, makeup, wardrobe, workshops, generators, portable restrooms and more. The services guide is constantly updated.",
      },
      permits: {
        title: "Permits and coordination",
        body:
          "The Lavalleja Filma application system is managed in two steps: a verified email that grants access to a complete form, and a personalized response from the film commission with the corresponding permit coordination.",
      },
    },
    faq: {
      title: "Frequently asked questions",
      items: [
        {
          q: "How much does a permit cost?",
          a: "Municipal and departmental permits may have costs depending on the case. Initial coordination with the film commission is free and we share the values before moving forward.",
        },
        {
          q: "How long does the authorization take?",
          a: "It depends on the type of shoot, the locations and the agencies involved. A simple request can be resolved in a few business days. Shoots involving street closures, drones or special scenes need more time.",
        },
        {
          q: "Can I film anywhere?",
          a: "No. Municipal public spaces, state facilities, national routes, protected areas and private properties have different regimes. The film commission will guide you case by case.",
        },
        {
          q: "Do you work with international productions?",
          a: "Yes. We coordinate with foreign productions, share information on audiovisual law incentives, and connect with the national film institute (ICAU) when relevant.",
        },
        {
          q: "Do you work with students?",
          a: "Yes. The film commission supports academic projects, school short films and final degree works with reduced or waived fees depending on the case.",
        },
      ],
    },
  },
  contact: {
    title: "Contact",
    subtitle:
      "Write to us for general inquiries, location advice, coordination with the film commission, or to add your service to the guide.",
    fields: {
      name: "Name",
      email: "Email",
      subject: "Subject",
      message: "Message",
      captcha: "Security check",
    },
    submit: "Send message",
    sending: "Sending…",
    success: "We received your message. We will reply to your email shortly.",
    error: "We couldn't send the message. Please try again.",
  },
  footer: {
    tagline: "Film commission of the department of Lavalleja, Uruguay.",
    institutional: "Intendencia Departamental de Lavalleja",
    sections: "Sections",
    legal: "Information",
    copyright: "© Lavalleja Filma. All rights reserved.",
  },
  common: {
    loading: "Loading…",
    back: "Back",
    close: "Close",
    required: "Required",
    optional: "Optional",
  },
};
