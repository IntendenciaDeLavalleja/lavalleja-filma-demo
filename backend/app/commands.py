"""
CLI commands for the Lavalleja Filma Flask application.

Pattern inherited from sample-backend, extended with `seed-filma` which
populates the multilingual content tables with the same items the
frontend used to have hardcoded, so the API has a usable baseline.

Usage:
  flask create-admin <name> <email> [<password>] [<super_admin>]
  flask init-db
  flask seed-filma [--force]
  flask repair-alembic
"""
import json

import click
from flask.cli import with_appcontext

from .extensions import db


# ─── create-admin ─────────────────────────────────────────────────────────────

@click.command('create-admin')
@click.argument('name')
@click.argument('email')
@click.argument('password', required=False)
@click.argument('super_admin', default='false')
@click.option('--super-admin', 'grant_super_admin', is_flag=True)
@with_appcontext
def create_admin(
    name: str, email: str, password: str | None, super_admin: str, grant_super_admin: bool
):
    """Create an admin user. SUPER_ADMIN: true or false."""
    from .models import User

    is_super = grant_super_admin or super_admin.strip().lower() in ('true', '1', 'yes')
    role = 'super_admin' if is_super else 'admin'

    existing = User.query.filter_by(email=email).first()
    if existing:
        click.echo(f'[!] User with email "{email}" already exists.')
        return

    if password is None:
        password = click.prompt('Contraseña', hide_input=True, confirmation_prompt=True)
    user = User(name=name, email=email, role=role, is_active=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo(
        f'[+] {role} user "{name}" <{email}> created (id={user.id}).'
    )


# ─── init-db ──────────────────────────────────────────────────────────────────

@click.command('init-db')
@with_appcontext
def init_db():
    """Create missing database tables."""
    db.create_all()
    click.echo('[+] Database tables created.')


# ─── seed-filma ───────────────────────────────────────────────────────────────

@click.command('seed-filma')
@click.option('--force', is_flag=True, help='Delete existing data before seeding.')
@click.option('--if-empty', is_flag=True, help='Seed only when there are no pages or settings.')
@with_appcontext
def seed_filma(force: bool, if_empty: bool):
    """Seed the database with baseline Lavalleja Filma content (trilingual)."""
    from .models import (
        SUPPORTED_LANGUAGES,
        Page, PageTranslation, PageSection, PageSectionTranslation,
        LocationCategory, LocationCategoryTranslation,
        Location, LocationTranslation,
        ServiceCategory, ServiceCategoryTranslation,
        LocalService, LocalServiceTranslation,
        SiteSetting, SiteSettingTranslation,
    )

    if force and if_empty:
        raise click.UsageError('--force and --if-empty cannot be used together.')
    if if_empty and (Page.query.first() is not None or SiteSetting.query.first() is not None):
        click.echo('[+] Existing site content preserved.')
        return

    if force:
        click.echo('[*] Removing existing filma content...')
        for model in (
            PageSection, PageSectionTranslation,
            Page, PageTranslation,
            Location, LocationTranslation,
            LocationCategory, LocationCategoryTranslation,
            LocalService, LocalServiceTranslation,
            ServiceCategory, ServiceCategoryTranslation,
            SiteSetting, SiteSettingTranslation,
        ):
            db.session.query(model).delete()
        db.session.flush()

    # ─── Site settings ────────────────────────────────────────────────────
    def _json_text(value):
        return json.dumps(value, ensure_ascii=False)

    settings_def = [
        {
            'key': 'contact_email',
            'value': 'filmcommission@lavalleja.gub.uy',
            'translations': {},
        },
        {
            'key': 'contact_address',
            'value': 'Minas, Lavalleja, Uruguay',
            'translations': {},
        },
        {
            'key': 'site_institutional',
            'value': 'Intendencia Departamental de Lavalleja',
            'translations': {},
        },
        {
            'key': 'meta',
            'value': None,
            'translations': {
                'es': _json_text({
                    'title': 'Lavalleja Filma · Film Commission del departamento de Lavalleja',
                    'description': 'Lavalleja Filma es la film commission departamental de Lavalleja, Uruguay. Un punto de entrada para productoras, realizadores y equipos audiovisuales que buscan locaciones, servicios locales y coordinación de permisos.',
                }),
                'en': _json_text({
                    'title': 'Lavalleja Filma · Department of Lavalleja Film Commission',
                    'description': 'Lavalleja Filma is the departmental film commission of Lavalleja, Uruguay. A single entry point for producers, filmmakers and audiovisual crews looking for locations, local services and permit coordination.',
                }),
                'pt': _json_text({
                    'title': 'Lavalleja Filma · Film Commission do departamento de Lavalleja',
                    'description': 'Lavalleja Filma é a film commission departamental de Lavalleja, Uruguai. Um ponto de entrada para produtoras, realizadores e equipes audiovisuais que buscam locações, serviços locais e coordenação de permissões.',
                }),
            },
        },
        {
            'key': 'nav',
            'value': None,
            'translations': {
                'es': _json_text({'home': 'Inicio', 'locations': 'Locaciones', 'services': 'Servicios', 'permits': 'Permisos', 'filming': 'Filmar en Lavalleja', 'contact': 'Contacto', 'language': 'Idioma'}),
                'en': _json_text({'home': 'Home', 'locations': 'Locations', 'services': 'Services', 'permits': 'Permits', 'filming': 'Filming in Lavalleja', 'contact': 'Contact', 'language': 'Language'}),
                'pt': _json_text({'home': 'Início', 'locations': 'Locações', 'services': 'Serviços', 'permits': 'Permissões', 'filming': 'Filmar em Lavalleja', 'contact': 'Contato', 'language': 'Idioma'}),
            },
        },
        {
            'key': 'footer',
            'value': None,
            'translations': {
                'es': _json_text({'tagline': 'Film commission del departamento de Lavalleja, Uruguay.', 'institutional': 'Intendencia Departamental de Lavalleja', 'sections': 'Secciones', 'legal': 'Información', 'copyright': '© Lavalleja Filma. Todos los derechos reservados.'}),
                'en': _json_text({'tagline': 'Film commission of the department of Lavalleja, Uruguay.', 'institutional': 'Intendencia Departamental de Lavalleja', 'sections': 'Sections', 'legal': 'Information', 'copyright': '© Lavalleja Filma. All rights reserved.'}),
                'pt': _json_text({'tagline': 'Film commission do departamento de Lavalleja, Uruguai.', 'institutional': 'Intendência Departamental de Lavalleja', 'sections': 'Seções', 'legal': 'Informações', 'copyright': '© Lavalleja Filma. Todos os direitos reservados.'}),
            },
        },
        {
            'key': 'common',
            'value': None,
            'translations': {
                'es': _json_text({'loading': 'Cargando…', 'back': 'Volver', 'close': 'Cerrar', 'required': 'Obligatorio', 'optional': 'Opcional'}),
                'en': _json_text({'loading': 'Loading…', 'back': 'Back', 'close': 'Close', 'required': 'Required', 'optional': 'Optional'}),
                'pt': _json_text({'loading': 'Carregando…', 'back': 'Voltar', 'close': 'Fechar', 'required': 'Obrigatório', 'optional': 'Opcional'}),
            },
        },
        {
            'key': 'home_ui',
            'value': None,
            'translations': {
                'es': _json_text({'slogan': 'Lavalleja Filma: sierras, memoria y paisaje para nuevas historias.', 'institutional': 'Un punto de entrada para productoras, realizadores y equipos audiovisuales que buscan locaciones, servicios locales y coordinación de permisos en el departamento de Lavalleja.', 'cta': 'Descubrir', 'ctaApply': 'Solicitar permiso'}),
                'en': _json_text({'slogan': 'Lavalleja Filma: hills, memory and landscape for new stories.', 'institutional': 'A single entry point for producers, filmmakers and audiovisual crews looking for locations, local services and permit coordination across the department of Lavalleja.', 'cta': 'Discover', 'ctaApply': 'Apply for a permit'}),
                'pt': _json_text({'slogan': 'Lavalleja Filma: serras, memória e paisagem para novas histórias.', 'institutional': 'Um ponto de entrada para produtoras, realizadores e equipes audiovisuais que buscam locações, serviços locais e coordenação de permissões no departamento de Lavalleja.', 'cta': 'Descobrir', 'ctaApply': 'Solicitar permissão'}),
            },
        },
        {
            'key': 'locations_ui',
            'value': None,
            'translations': {
                'es': _json_text({'title': 'Locaciones', 'subtitle': 'Una filmoteca natural de sierras, quebradas, pueblos y arquitectura. Catálogo curado para cine, publicidad, series y documentales.', 'filters': {'all': 'Todas'}, 'seeDetail': 'Ver detalle', 'detailComingSoon': 'Ficha completa en construcción.'}),
                'en': _json_text({'title': 'Locations', 'subtitle': 'A natural film library of hills, ravines, small towns and architecture. Curated catalog for film, advertising, series and documentary.', 'filters': {'all': 'All'}, 'seeDetail': 'View detail', 'detailComingSoon': 'Full location sheet coming soon.'}),
                'pt': _json_text({'title': 'Locações', 'subtitle': 'Uma filmoteca natural de serras, quebradas, vilas e arquitetura. Catálogo curado para cinema, publicidade, séries e documentários.', 'filters': {'all': 'Todas'}, 'seeDetail': 'Ver detalhe', 'detailComingSoon': 'Ficha completa em construção.'}),
            },
        },
        {
            'key': 'services_ui',
            'value': None,
            'translations': {
                'es': _json_text({'title': 'Servicios locales', 'subtitle': 'Una guía de producción del departamento: proveedores, técnicos y equipamientos verificados por la film commission.', 'filters': {'all': 'Todos', 'category': 'Categoría', 'locality': 'Localidad'}, 'verified': 'Verificado', 'pending': 'Pendiente', 'contactCta': 'Contactar'}),
                'en': _json_text({'title': 'Local services', 'subtitle': 'A production guide for the department: suppliers, technicians and equipment verified by the film commission.', 'filters': {'all': 'All', 'category': 'Category', 'locality': 'Locality'}, 'verified': 'Verified', 'pending': 'Pending', 'contactCta': 'Contact'}),
                'pt': _json_text({'title': 'Serviços locais', 'subtitle': 'Um guia de produção do departamento: fornecedores, técnicos e equipamentos verificados pela film commission.', 'filters': {'all': 'Todos', 'category': 'Categoria', 'locality': 'Localidade'}, 'verified': 'Verificado', 'pending': 'Pendente', 'contactCta': 'Contatar'}),
            },
        },
        {
            'key': 'contact_ui',
            'value': None,
            'translations': {
                'es': _json_text({'fields': {'name': 'Nombre', 'email': 'Correo', 'subject': 'Asunto', 'message': 'Mensaje', 'captcha': 'Verificación de seguridad'}, 'submit': 'Enviar mensaje', 'sending': 'Enviando…', 'success': 'Recibimos tu mensaje. Responderemos al correo indicado en breve.', 'error': 'No pudimos enviar el mensaje. Intentá nuevamente.'}),
                'en': _json_text({'fields': {'name': 'Name', 'email': 'Email', 'subject': 'Subject', 'message': 'Message', 'captcha': 'Security check'}, 'submit': 'Send message', 'sending': 'Sending…', 'success': 'We received your message. We will reply to your email shortly.', 'error': "We couldn't send the message. Please try again."}),
                'pt': _json_text({'fields': {'name': 'Nome', 'email': 'E-mail', 'subject': 'Assunto', 'message': 'Mensagem', 'captcha': 'Verificação de segurança'}, 'submit': 'Enviar mensagem', 'sending': 'Enviando…', 'success': 'Recebemos sua mensagem. Responderemos ao e-mail indicado em breve.', 'error': 'Não conseguimos enviar a mensagem. Tente novamente.'}),
            },
        },
        {
            'key': 'permits_ui',
            'value': None,
            'translations': {
                'es': _json_text({'step1': {'eyebrow': 'Paso 1 de 2', 'title': 'Solicitá tu enlace seguro', 'description': 'Dejanos tu correo y te enviamos un enlace personal e intransferible para completar el formulario de filmación. Vence en 24 horas.', 'emailLabel': 'Correo electrónico', 'emailPlaceholder': 'produccion@ejemplo.com', 'acceptLabel': 'Declaro que deseo iniciar una solicitud de filmación y acepto ser contactado por Lavalleja Filma.', 'captchaLabel': 'Verificación de seguridad', 'submit': 'Enviar enlace seguro', 'sending': 'Enviando…', 'success': 'Listo. Revisá tu casilla (y la carpeta de spam) y abrí el enlace para completar la solicitud.', 'error': 'No pudimos procesar la solicitud. Intentá nuevamente.'}, 'step2': {'eyebrow': 'Paso 2 de 2', 'title': 'Formulario de filmación', 'description': 'Completá la información de tu proyecto. La film commission te responderá por correo con los próximos pasos y la coordinación correspondiente.', 'sections': {'production': 'Datos de producción', 'logistics': 'Logística de rodaje', 'needs': 'Necesidades y locaciones', 'contact': 'Contacto y adjuntos'}, 'fields': {'applicantName': 'Nombre del responsable', 'companyName': 'Productora / empresa', 'country': 'País', 'productionType': 'Tipo de producción', 'projectTitle': 'Título del proyecto', 'projectDescription': 'Descripción breve del proyecto', 'shootingStart': 'Fecha estimada de inicio', 'shootingEnd': 'Fecha estimada de finalización', 'shootingDays': 'Cantidad de jornadas', 'crewSize': 'Cantidad de personas del equipo', 'requestedLocations': 'Locaciones solicitadas', 'technicalNeeds': 'Necesidades técnicas', 'contactName': 'Persona de contacto', 'contactEmail': 'Correo de contacto', 'contactPhone': 'Teléfono', 'externalLinks': 'Enlaces (Drive, dossier, storyboard…)', 'comments': 'Comentarios adicionales'}, 'productionTypes': {'feature': 'Largometraje', 'short': 'Corto', 'series': 'Serie', 'documentary': 'Documental', 'commercial': 'Publicidad', 'videoclip': 'Videoclip', 'institutional': 'Institucional', 'photography': 'Fotografía', 'other': 'Otro'}, 'yesNo': {'yes': 'Sí', 'no': 'No'}, 'flags': {'drones': 'Utilizará drones', 'streetClosure': 'Requiere cortes de calle', 'trafficSupport': 'Requiere apoyo de tránsito', 'publicSpace': 'Requiere uso de espacios públicos', 'municipalBuildings': 'Requiere edificios o dependencias municipales', 'specialScenes': 'Habrá escenas con fuego, armas simuladas, animales, efectos especiales, música amplificada o nocturnidad'}, 'next': 'Siguiente', 'previous': 'Anterior', 'submit': 'Enviar solicitud', 'sending': 'Enviando…', 'success': {'title': 'Solicitud enviada', 'subtitle': 'Recibimos tu pedido. La film commission de Lavalleja lo revisará y te responderá por correo en los próximos días hábiles.', 'code': 'Código de solicitud'}}, 'invalidToken': {'title': 'Enlace no válido', 'subtitle': 'El enlace que usaste no existe, ya fue utilizado o está vencido. Si querés iniciar una nueva solicitud, volvé al paso 1.', 'cta': 'Volver a iniciar'}}),
                'en': _json_text({'step1': {'eyebrow': 'Step 1 of 2', 'title': 'Request your secure link', 'description': 'Leave us your email and we will send you a personal, single-use link to complete the filming application form. It expires in 24 hours.', 'emailLabel': 'Email address', 'emailPlaceholder': 'production@example.com', 'acceptLabel': 'I declare I wish to start a filming application and accept to be contacted by Lavalleja Filma.', 'captchaLabel': 'Security check', 'submit': 'Send secure link', 'sending': 'Sending…', 'success': 'Done. Check your inbox (and your spam folder) and open the link to complete the application.', 'error': "We couldn't process the request. Please try again."}, 'step2': {'eyebrow': 'Step 2 of 2', 'title': 'Filming application form', 'description': 'Fill in the information about your project. The film commission will reply by email with the next steps and the corresponding coordination.', 'sections': {'production': 'Production data', 'logistics': 'Shooting logistics', 'needs': 'Needs and locations', 'contact': 'Contact and attachments'}, 'fields': {'applicantName': 'Applicant name', 'companyName': 'Production company', 'country': 'Country', 'productionType': 'Production type', 'projectTitle': 'Project title', 'projectDescription': 'Short project description', 'shootingStart': 'Estimated start date', 'shootingEnd': 'Estimated end date', 'shootingDays': 'Number of shooting days', 'crewSize': 'Approximate crew size', 'requestedLocations': 'Requested locations', 'technicalNeeds': 'Technical needs', 'contactName': 'Contact person', 'contactEmail': 'Contact email', 'contactPhone': 'Phone', 'externalLinks': 'Links (Drive, dossier, storyboard…)', 'comments': 'Additional comments'}, 'productionTypes': {'feature': 'Feature film', 'short': 'Short film', 'series': 'Series', 'documentary': 'Documentary', 'commercial': 'Commercial', 'videoclip': 'Music video', 'institutional': 'Institutional', 'photography': 'Photography', 'other': 'Other'}, 'yesNo': {'yes': 'Yes', 'no': 'No'}, 'flags': {'drones': 'Will use drones', 'streetClosure': 'Requires street closures', 'trafficSupport': 'Requires traffic support', 'publicSpace': 'Requires public spaces', 'municipalBuildings': 'Requires municipal buildings or facilities', 'specialScenes': 'Will include scenes with fire, simulated weapons, animals, special effects, amplified music or night shoots'}, 'next': 'Next', 'previous': 'Previous', 'submit': 'Submit application', 'sending': 'Sending…', 'success': {'title': 'Application submitted', 'subtitle': 'We received your request. The Lavalleja film commission will review it and reply by email in the next business days.', 'code': 'Application code'}}, 'invalidToken': {'title': 'Invalid link', 'subtitle': 'The link you used does not exist, has already been used, or has expired. If you want to start a new application, go back to step 1.', 'cta': 'Start over'}}),
                'pt': _json_text({'step1': {'eyebrow': 'Passo 1 de 2', 'title': 'Solicite seu link seguro', 'description': 'Deixe seu e-mail e enviaremos um link pessoal e intransferível para completar o formulário de filmagem. Expira em 24 horas.', 'emailLabel': 'E-mail', 'emailPlaceholder': 'producao@exemplo.com', 'acceptLabel': 'Declaro que desejo iniciar uma solicitação de filmagem e aceito ser contatado pela Lavalleja Filma.', 'captchaLabel': 'Verificação de segurança', 'submit': 'Enviar link seguro', 'sending': 'Enviando…', 'success': 'Pronto. Confira sua caixa de entrada (e a pasta de spam) e abra o link para completar a solicitação.', 'error': 'Não conseguimos processar a solicitação. Tente novamente.'}, 'step2': {'eyebrow': 'Passo 2 de 2', 'title': 'Formulário de filmagem', 'description': 'Preencha as informações do seu projeto. A film commission responderá por e-mail com os próximos passos e a coordenação correspondente.', 'sections': {'production': 'Dados de produção', 'logistics': 'Logística de filmagem', 'needs': 'Necessidades e locações', 'contact': 'Contato e anexos'}, 'fields': {'applicantName': 'Nome do responsável', 'companyName': 'Produtora / empresa', 'country': 'País', 'productionType': 'Tipo de produção', 'projectTitle': 'Título do projeto', 'projectDescription': 'Descrição breve do projeto', 'shootingStart': 'Data estimada de início', 'shootingEnd': 'Data estimada de conclusão', 'shootingDays': 'Quantidade de jornadas', 'crewSize': 'Tamanho aproximado da equipe', 'requestedLocations': 'Locações solicitadas', 'technicalNeeds': 'Necessidades técnicas', 'contactName': 'Pessoa de contato', 'contactEmail': 'E-mail de contato', 'contactPhone': 'Telefone', 'externalLinks': 'Links (Drive, dossier, storyboard…)', 'comments': 'Comentários adicionais'}, 'productionTypes': {'feature': 'Longa-metragem', 'short': 'Curta-metragem', 'series': 'Série', 'documentary': 'Documentário', 'commercial': 'Publicidade', 'videoclip': 'Videoclipe', 'institutional': 'Institucional', 'photography': 'Fotografia', 'other': 'Outro'}, 'yesNo': {'yes': 'Sim', 'no': 'Não'}, 'flags': {'drones': 'Utilizará drones', 'streetClosure': 'Requer cortes de rua', 'trafficSupport': 'Requer apoio de trânsito', 'publicSpace': 'Requer uso de espaços públicos', 'municipalBuildings': 'Requer edifícios ou dependências municipais', 'specialScenes': 'Haverá cenas com fogo, armas simuladas, animais, efeitos especiais, música amplificada ou filmagens noturnas'}, 'next': 'Próximo', 'previous': 'Anterior', 'submit': 'Enviar solicitação', 'sending': 'Enviando…', 'success': {'title': 'Solicitação enviada', 'subtitle': 'Recebemos seu pedido. A film commission de Lavalleja analisará e responderá por e-mail nos próximos dias úteis.', 'code': 'Código da solicitação'}}, 'invalidToken': {'title': 'Link inválido', 'subtitle': 'O link que você usou não existe, já foi utilizado ou está vencido. Se quiser iniciar uma nova solicitação, volte ao passo 1.', 'cta': 'Voltar ao início'}}),
            },
        },
        {
            'key': 'filming_ui',
            'value': None,
            'translations': {
                'es': _json_text({'faq': {'title': 'Preguntas frecuentes', 'items': [{'q': '¿Cuánto cuesta un permiso?', 'a': 'Los permisos municipales y departamentales pueden tener costos según el caso. La coordinación inicial con la film commission es gratuita y te informamos los valores antes de avanzar.'}, {'q': '¿Cuánto demora la habilitación?', 'a': 'Depende del tipo de rodaje, las locaciones y los organismos involucrados. Una solicitud simple puede resolverse en pocos días hábiles. Rodajes con cortes de calle, drones o escenas especiales requieren plazos mayores.'}, {'q': '¿Puedo filmar en cualquier lugar?', 'a': 'No. Espacios públicos municipales, dependencias del Estado, rutas nacionales, áreas protegidas y propiedades privadas tienen regímenes distintos. La film commission te orienta caso por caso.'}, {'q': '¿Atienden producciones internacionales?', 'a': 'Sí. Coordinamos con productoras extranjeras, gestionamos información sobre beneficios de ley audiovisual, y articulamos con el Instituto del Cine y el Audiovisual Nacional (ICAU) cuando corresponde.'}, {'q': '¿Trabajan con estudiantes?', 'a': 'Sí. La film commission acompaña proyectos académicos, cortos de escuelas y trabajos finales con tarifas reducidas o exentas según el caso.'}]}}),
                'en': _json_text({'faq': {'title': 'Frequently asked questions', 'items': [{'q': 'How much does a permit cost?', 'a': 'Municipal and departmental permits may have costs depending on the case. Initial coordination with the film commission is free and we share the values before moving forward.'}, {'q': 'How long does the authorization take?', 'a': 'It depends on the type of shoot, the locations and the agencies involved. A simple request can be resolved in a few business days. Shoots involving street closures, drones or special scenes need more time.'}, {'q': 'Can I film anywhere?', 'a': 'No. Municipal public spaces, state facilities, national routes, protected areas and private properties have different regimes. The film commission will guide you case by case.'}, {'q': 'Do you work with international productions?', 'a': 'Yes. We coordinate with foreign productions, share information on audiovisual law incentives, and connect with the national film institute (ICAU) when relevant.'}, {'q': 'Do you work with students?', 'a': 'Yes. The film commission supports academic projects, school short films and final degree works with reduced or waived fees depending on the case.'}]}}),
                'pt': _json_text({'faq': {'title': 'Perguntas frequentes', 'items': [{'q': 'Quanto custa uma permissão?', 'a': 'As permissões municipais e departamentais podem ter custos conforme o caso. A coordenação inicial com a film commission é gratuita e informamos os valores antes de avançar.'}, {'q': 'Quanto demora a habilitação?', 'a': 'Depende do tipo de filmagem, das locações e dos órgãos envolvidos. Uma solicitação simples pode ser resolvida em poucos dias úteis. Filmagens com cortes de rua, drones ou cenas especiais exigem prazos maiores.'}, {'q': 'Posso filmar em qualquer lugar?', 'a': 'Não. Espaços públicos municipais, dependências do Estado, rotas nacionais, áreas protegidas e propriedades privadas têm regimes diferentes. A film commission orienta caso a caso.'}, {'q': 'Atendem produções internacionais?', 'a': 'Sim. Coordenamos com produtoras estrangeiras, compartilhamos informações sobre os benefícios da lei audiovisual e articulamos com o Instituto do Cinema e Audiovisual Nacional (ICAU) quando necessário.'}, {'q': 'Trabalham com estudantes?', 'a': 'Sim. A film commission acompanha projetos acadêmicos, curtas de escolas e trabalhos de conclusão com tarifas reduzidas ou isentas conforme o caso.'}]}}),
            },
        },
    ]
    for entry in settings_def:
        s = SiteSetting.query.filter_by(key=entry['key']).first()
        if not s:
            s = SiteSetting(key=entry['key'])
            db.session.add(s)
            db.session.flush()
        s.value = entry.get('value') or None
        for tr in s.translations:
            db.session.delete(tr)
        db.session.flush()
        for lang, text in (entry.get('translations') or {}).items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(SiteSettingTranslation(
                setting_id=s.id, language=lang, text=text,
            ))
    db.session.flush()

    # ─── Location categories ──────────────────────────────────────────────
    location_categories = [
        ('sierras', {'es': 'Sierras', 'en': 'Hills', 'pt': 'Serras'}),
        ('agua', {'es': 'Agua', 'en': 'Water', 'pt': 'Água'}),
        ('villaSerrana', {'es': 'Villa Serrana', 'en': 'Villa Serrana', 'pt': 'Villa Serrana'}),
        ('minas', {'es': 'Minas', 'en': 'Minas', 'pt': 'Minas'}),
        ('patrimonio', {'es': 'Patrimonio', 'en': 'Heritage', 'pt': 'Patrimônio'}),
        ('rutas', {'es': 'Rutas', 'en': 'Routes', 'pt': 'Rotas'}),
        ('productivos', {'es': 'Productivo', 'en': 'Productive', 'pt': 'Produtivo'}),
        ('pueblos', {'es': 'Rural', 'en': 'Rural', 'pt': 'Rural'}),
        ('geoparque', {'es': 'Geoparque', 'en': 'Geopark', 'pt': 'Geoparque'}),
    ]
    cat_objs = {}
    for slug, trs in location_categories:
        existing = LocationCategory.query.filter_by(slug=slug).first()
        if existing:
            cat_objs[slug] = existing
            continue
        cat = LocationCategory(slug=slug)
        db.session.add(cat)
        db.session.flush()
        for lang, name in trs.items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(LocationCategoryTranslation(
                category_id=cat.id, language=lang, name=name,
            ))
        cat_objs[slug] = cat
    db.session.flush()

    # ─── Locations ────────────────────────────────────────────────────────
    location_data = [
        {
            'slug': 'villa-serrana',
            'category_slug': 'villaSerrana',
            'locality': 'Villa Serrana',
            'image_url': '/locaciones/villa-serrana/pagina_13_foto_05.webp',
            'best_light': 'Golden hour / atardecer',
            'order': 10,
            'translations': {
                'es': {
                    'name': 'Villa Serrana',
                    'description': (
                        'Pueblo serrano de arquitectura orgánica integrado al '
                        'paisaje de roca y bosque. Calles de piedra, casas '
                        'de piedra y tejados rojos, plaza central con vista a '
                        'las sierras. Icono del cine y la fotografía uruguayos.'
                    ),
                    'tags': 'arquitectura, pueblo, piedra, sierras, atardecer',
                },
                'en': {
                    'name': 'Villa Serrana',
                    'description': (
                        'Hill town with organic architecture blended into the '
                        'rock and forest landscape. Stone streets, stone '
                        'houses and red roofs, central square facing the '
                        'hills. An icon of Uruguayan film and photography.'
                    ),
                    'tags': 'architecture, village, stone, hills, golden hour',
                },
                'pt': {
                    'name': 'Villa Serrana',
                    'description': (
                        'Vila serrana de arquitetura orgânica integrada à '
                        'paisagem de rocha e bosque. Ruas de pedra, casas '
                        'de pedra e telhados vermelhos, praça central com '
                        'vista para as serras. Ícone do cinema e da fotografia '
                        'uruguaia.'
                    ),
                    'tags': 'arquitetura, vila, pedra, serras, pôr do sol',
                },
            },
        },
        {
            'slug': 'cerro-arequita',
            'category_slug': 'geoparque',
            'locality': 'Arequita',
            'image_url': '/locaciones/santa-lucia-arequita/pagina_02_foto_04.webp',
            'best_light': 'Mañana / late morning',
            'order': 20,
            'translations': {
                'es': {
                    'name': 'Cerro Arequita',
                    'description': (
                        'Formación volcánica aislada en plena sierra, '
                        'declarada paisaje natural protegido. Senderos entre '
                        'bloques de piedra, miradores a 360°, y al pie el '
                        'Parque Salus con su lago y forestación.'
                    ),
                    'tags': 'geoparque, volcán, mirador, senderismo',
                },
                'en': {
                    'name': 'Cerro Arequita',
                    'description': (
                        'Isolated volcanic formation in the heart of the '
                        'hills, declared a protected natural landscape. '
                        'Trails between stone blocks, 360° viewpoints and, '
                        'at its foot, Salus Park with its lake and woodland.'
                    ),
                    'tags': 'geopark, volcano, viewpoint, hiking',
                },
                'pt': {
                    'name': 'Cerro Arequita',
                    'description': (
                        'Formação vulcânica isolada no meio da serra, '
                        'declarada paisagem natural protegida. Trilhas entre '
                        'blocos de pedra, mirantes 360° e, ao pé, o Parque '
                        'Salus com seu lago e bosque.'
                    ),
                    'tags': 'geoparque, vulcão, mirante, trilhas',
                },
            },
        },
        {
            'slug': 'salto-del-penitente',
            'category_slug': 'agua',
            'locality': 'Minas',
            'image_url': '/locaciones/penitente/pagina_02_foto_03.webp',
            'best_light': 'Mediodía con sol filtrado',
            'order': 30,
            'translations': {
                'es': {
                    'name': 'Salto del Penitente',
                    'description': (
                        'Cascada de unos 60 metros sobre el arroyo Penitente, '
                        'enmarcada por paredes verticales de roca y monte '
                        'nativo. Una quebrada con acústica natural y luz '
                        'filtrada entre los árboles.'
                    ),
                    'tags': 'cascada, agua, quebrada, monte nativo',
                },
                'en': {
                    'name': 'Salto del Penitente',
                    'description': (
                        'Around 60 meters high waterfall over the Penitente '
                        'creek, framed by vertical rock walls and native '
                        'forest. A ravine with natural acoustics and filtered '
                        'light through the trees.'
                    ),
                    'tags': 'waterfall, water, ravine, native forest',
                },
                'pt': {
                    'name': 'Salto del Penitente',
                    'description': (
                        'Cachoeira de cerca de 60 metros sobre o arroio '
                        'Penitente, emoldurada por paredes verticais de rocha '
                        'e mata nativa. Uma quebrada com acústica natural e '
                        'luz filtrada entre as árvores.'
                    ),
                    'tags': 'cachoeira, água, quebrada, mata nativa',
                },
            },
        },
        {
            'slug': 'minas-centro',
            'category_slug': 'minas',
            'locality': 'Minas',
            'image_url': '/locaciones/plaza-libertad/pagina_37_foto_04.webp',
            'best_light': 'Atardecer / luz rasante',
            'order': 40,
            'translations': {
                'es': {
                    'name': 'Minas centro',
                    'description': (
                        'Casco histórico de la capital departamental. Plaza '
                        'Libertad, edificios de fachada continua, calles '
                        'empedradas, cafés antiguos y la explanada de la '
                        'Intendencia con vista a las sierras del Verdún.'
                    ),
                    'tags': 'urbano, patrimonio, plaza, fachadas',
                },
                'en': {
                    'name': 'Minas downtown',
                    'description': (
                        'Historic downtown of the departmental capital. '
                        'Plaza Libertad, continuous façade buildings, '
                        'cobblestone streets, old cafés and the Intendencia '
                        'esplanade facing the Verdún hills.'
                    ),
                    'tags': 'urban, heritage, square, façades',
                },
                'pt': {
                    'name': 'Minas centro',
                    'description': (
                        'Centro histórico da capital departamental. Praça '
                        'Libertad, prédios de fachada contínua, ruas de '
                        'pedra, cafés antigos e a esplanada da Intendência '
                        'com vista para as serras do Verdún.'
                    ),
                    'tags': 'urbano, patrimônio, praça, fachadas',
                },
            },
        },
        {
            'slug': 'parque-rodo',
            'category_slug': 'minas',
            'locality': 'Minas',
            'image_url': None,
            'best_light': 'Mañana con niebla',
            'order': 50,
            'translations': {
                'es': {
                    'name': 'Parque Rodó',
                    'description': (
                        'Parque público de monte y quebrada con saltos de '
                        'agua, senderos sombreados, antiguas construcciones '
                        'de piedra y un anfiteatro natural. El pulmón verde '
                        'de Minas.'
                    ),
                    'tags': 'parque, urbano, cascada, senderos',
                },
                'en': {
                    'name': 'Parque Rodó',
                    'description': (
                        'Public park with woodland and ravine, waterfalls, '
                        'shaded trails, old stone constructions and a '
                        'natural amphitheater. The green lung of Minas.'
                    ),
                    'tags': 'park, urban, waterfall, trails',
                },
                'pt': {
                    'name': 'Parque Rodó',
                    'description': (
                        'Parque público com bosque e quebrada, cachoeiras, '
                        'trilhas sombreadas, antigas construções de pedra e '
                        'um anfiteatro natural. O pulmão verde de Minas.'
                    ),
                    'tags': 'parque, urbano, cachoeira, trilhas',
                },
            },
        },
    ]
    for entry in location_data:
        if Location.query.filter_by(slug=entry['slug']).first():
            continue
        cat = cat_objs.get(entry['category_slug'])
        loc = Location(
            slug=entry['slug'],
            category_id=cat.id if cat else None,
            locality=entry.get('locality'),
            image_url=entry.get('image_url'),
            best_light=entry.get('best_light'),
            order=int(entry.get('order') or 0),
            is_active=True,
        )
        db.session.add(loc)
        db.session.flush()
        for lang, tr in entry['translations'].items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(LocationTranslation(
                location_id=loc.id, language=lang,
                name=tr['name'], description=tr['description'], tags=tr['tags'],
            ))
    db.session.flush()

    # ─── Service categories ───────────────────────────────────────────────
    service_categories = [
        ('fletes', {'es': 'Fletes y transporte', 'en': 'Transport and freight', 'pt': 'Fretes e transporte'}),
        ('backline', {'es': 'Backline', 'en': 'Backline', 'pt': 'Backline'}),
        ('sonido', {'es': 'Sonido', 'en': 'Sound', 'pt': 'Som'}),
        ('iluminacion', {'es': 'Iluminación', 'en': 'Lighting', 'pt': 'Iluminação'}),
        ('catering', {'es': 'Catering', 'en': 'Catering', 'pt': 'Catering'}),
        ('alojamiento', {'es': 'Alojamiento', 'en': 'Lodging', 'pt': 'Hospedagem'}),
        ('guias', {'es': 'Guías locales', 'en': 'Local guides', 'pt': 'Guias locais'}),
        ('seguridad', {'es': 'Seguridad', 'en': 'Security', 'pt': 'Segurança'}),
        ('banos', {'es': 'Baños químicos', 'en': 'Portable restrooms', 'pt': 'Banheiros químicos'}),
        ('generadores', {'es': 'Generadores', 'en': 'Generators', 'pt': 'Geradores'}),
        ('talleres', {'es': 'Talleres', 'en': 'Workshops', 'pt': 'Oficinas'}),
        ('maquillaje', {'es': 'Maquillaje y vestuario', 'en': 'Makeup and wardrobe', 'pt': 'Maquiagem e figurino'}),
        ('fotoVideo', {'es': 'Fotografía y video', 'en': 'Photo and video', 'pt': 'Fotografia e vídeo'}),
        ('drones', {'es': 'Drones', 'en': 'Drones', 'pt': 'Drones'}),
        ('productoras', {'es': 'Productoras y técnicos', 'en': 'Production companies and technicians', 'pt': 'Produtoras e técnicos'}),
    ]
    scat_objs = {}
    for slug, trs in service_categories:
        existing = ServiceCategory.query.filter_by(slug=slug).first()
        if existing:
            scat_objs[slug] = existing
            continue
        scat = ServiceCategory(slug=slug)
        db.session.add(scat)
        db.session.flush()
        for lang, name in trs.items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(ServiceCategoryTranslation(
                category_id=scat.id, language=lang, name=name,
            ))
        scat_objs[slug] = scat
    db.session.flush()

    # ─── Local services ───────────────────────────────────────────────────
    services_data = [
        {
            'name': 'Fletes y Transportes del Este',
            'category_slug': 'fletes',
            'locality': 'Minas',
            'contact': 'Esteban Rodríguez',
            'phone': '+598 99 123 456',
            'email': 'fletes@ejemplo.uy',
            'tags': 'transporte, camión, utilitario',
            'verified': True,
            'translations': {
                'es': 'Camiones y utilitarios para transporte de equipos, generadores y carga pesada. Disponibilidad para rodar en zonas rurales y caminos serranos.',
                'en': 'Trucks and utility vehicles for transporting gear, generators and heavy loads. Available for shoots in rural areas and hill roads.',
                'pt': 'Caminhões e utilitários para transporte de equipamentos, geradores e carga pesada. Disponibilidade para filmagens em áreas rurais e estradas de serra.',
            },
        },
        {
            'name': 'Backline Lavalleja',
            'category_slug': 'backline',
            'locality': 'Minas',
            'contact': 'Mariana Varela',
            'phone': '+598 99 222 333',
            'email': 'backline@ejemplo.uy',
            'tags': 'backline, instrumentos, sonido',
            'verified': True,
            'translations': {
                'es': 'Backline básico para producciones pequeñas y medianas. Amplificadores, batería, mic stands, cables y accesorios. Presupuesto por jornada.',
                'en': 'Basic backline for small and medium productions. Amps, drum kit, mic stands, cables and accessories. Daily rate available.',
                'pt': 'Backline básico para produções pequenas e médias. Amplificadores, bateria, pedestais de microfone, cabos e acessórios. Orçamento por diária.',
            },
        },
        {
            'name': 'Audio Serranías',
            'category_slug': 'sonido',
            'locality': 'Minas',
            'contact': 'Diego Sosa',
            'phone': '+598 99 333 444',
            'email': 'audio@ejemplo.uy',
            'tags': 'sonido, mezcla, grabación',
            'verified': True,
            'translations': {
                'es': 'Sonidistas, microfonía, mixer portátil y monitoreo para ficciones, documentales y piezas publicitarias. Grabación de ambientes en exteriores.',
                'en': 'Sound mixers, microphones, portable mixer and monitoring for fiction, documentary and advertising shoots. Field recording available.',
                'pt': 'Sonoplastas, microfones, mesa portátil e monitoramento para ficções, documentários e peças publicitárias. Gravação de ambientes externos.',
            },
        },
        {
            'name': 'La Olla Catering',
            'category_slug': 'catering',
            'locality': 'Minas',
            'contact': 'Camila Techera',
            'phone': '+598 99 555 666',
            'email': 'catering@ejemplo.uy',
            'tags': 'catering, comida, vegano',
            'verified': True,
            'translations': {
                'es': 'Catering para rodajes, opciones vegetarianas, celíacas y veganas. Comida casera, abundante y pensada para jornadas largas de filmación.',
                'en': 'Set catering for productions, with vegetarian, vegan and gluten-free options. Homemade, generous meals designed for long shooting days.',
                'pt': 'Catering para filmagens, com opções vegetarianas, veganas e sem glúten. Comida caseira, abundante e pensada para jornadas longas.',
            },
        },
        {
            'name': 'Aéreos Lavalleja',
            'category_slug': 'drones',
            'locality': 'Minas',
            'contact': 'Sebastián Núñez',
            'phone': '+598 99 606 707',
            'email': 'drones@ejemplo.uy',
            'tags': 'drone, aéreo, FPV',
            'verified': True,
            'translations': {
                'es': 'Operadores de drone habilitados DINACIA, equipos 4K y FPV. Tomas aéreas de sierras, quebradas, ríos y pueblos. Coordinación de vuelo y permisos.',
                'en': 'DINACIA licensed drone operators, 4K and FPV equipment. Aerial shots of hills, ravines, rivers and villages. Flight planning and permit handling.',
                'pt': 'Operadores de drone habilitados pela DINACIA, equipamentos 4K e FPV. Planos aéreos de serras, quebradas, rios e vilas. Planejamento de voo e licenças.',
            },
        },
    ]
    for entry in services_data:
        if LocalService.query.filter_by(name=entry['name']).first():
            continue
        cat = scat_objs.get(entry['category_slug'])
        svc = LocalService(
            name=entry['name'],
            category_id=cat.id if cat else None,
            locality=entry.get('locality'),
            contact=entry.get('contact'),
            phone=entry.get('phone'),
            email=entry.get('email'),
            tags=entry.get('tags'),
            verified=bool(entry.get('verified', False)),
            is_active=True,
        )
        db.session.add(svc)
        db.session.flush()
        for lang, desc in entry['translations'].items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(LocalServiceTranslation(
                service_id=svc.id, language=lang, description=desc,
            ))
    db.session.flush()

    # ─── Home page + sections ─────────────────────────────────────────────
    def upsert_page(slug, order, translations, sections):
        page = Page.query.filter_by(slug=slug).first()
        if not page:
            page = Page(slug=slug, is_active=True, order=order)
            db.session.add(page)
            db.session.flush()
        page.is_active = True
        page.order = order
        for tr in page.translations:
            db.session.delete(tr)
        db.session.flush()
        for lang, tr in translations.items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(PageTranslation(
                page_id=page.id,
                language=lang,
                title=tr['title'],
                summary=tr.get('summary'),
            ))
        for section in PageSection.query.filter_by(page_id=page.id).all():
            db.session.delete(section)
        db.session.flush()
        for section in sections:
            sec = PageSection(
                page_id=page.id,
                section_key=section['key'],
                image_url=section.get('image_url'),
                cta_url=section.get('cta_url'),
                cta_label=section.get('cta_label'),
                order=section['order'],
                is_active=True,
            )
            db.session.add(sec)
            db.session.flush()
            for lang, tr in section['translations'].items():
                if lang not in SUPPORTED_LANGUAGES:
                    continue
                db.session.add(PageSectionTranslation(
                    section_id=sec.id,
                    language=lang,
                    eyebrow=tr.get('eyebrow'),
                    title=tr.get('title'),
                    subtitle=tr.get('subtitle'),
                    body=tr.get('body'),
                ))
        return page

    home_translations = {
        'es': {'title': 'Inicio', 'summary': 'Sierras, memoria y paisaje para nuevas historias.'},
        'en': {'title': 'Home', 'summary': 'Hills, memory and landscape for new stories.'},
        'pt': {'title': 'Início', 'summary': 'Serras, memória e paisagem para novas histórias.'},
    }

    section_defs = [
        {
            'key': 'lavalleja',
            'order': 0,
            'image_url': '/locaciones/cerros-de-lavalleja/pagina_02_foto_01.webp',
            'cta_url': None,
            'cta_label': 'discover',
            'translations': {
                'es': {
                    'eyebrow': 'Lavalleja Filma',
                    'title': 'Un territorio para nuevas historias.',
                    'subtitle': 'Sierras, piedra, agua, niebla y pueblos. Una film commission moderna al servicio de tu próxima producción.',
                    'body': None,
                },
                'en': {
                    'eyebrow': 'Lavalleja Filma',
                    'title': 'A territory for new stories.',
                    'subtitle': 'Hills, stone, water, mist and small towns. A modern film commission at the service of your next production.',
                    'body': None,
                },
                'pt': {
                    'eyebrow': 'Lavalleja Filma',
                    'title': 'Um território para novas histórias.',
                    'subtitle': 'Serras, pedra, água, neblina e vilas. Uma film commission moderna a serviço da sua próxima produção.',
                    'body': None,
                },
            },
        },
        {
            'key': 'locations',
            'order': 10,
            'image_url': '/locaciones/santa-lucia-arequita/pagina_19_foto_01.webp',
            'cta_url': None,
            'cta_label': 'discover',
            'translations': {
                'es': {
                    'eyebrow': 'Locaciones',
                    'title': 'Paisajes que ya cuentan una historia.',
                    'subtitle': 'Villa Serrana, Cerro Arequita, el Salto del Penitente, Minas y la red de pueblos serranos.',
                    'body': None,
                },
                'en': {
                    'eyebrow': 'Locations',
                    'title': 'Landscapes that already tell a story.',
                    'subtitle': 'Villa Serrana, Cerro Arequita, Salto del Penitente, the city of Minas and the network of hill towns.',
                    'body': None,
                },
                'pt': {
                    'eyebrow': 'Locações',
                    'title': 'Paisagens que já contam uma história.',
                    'subtitle': 'Villa Serrana, Cerro Arequita, Salto del Penitente, a cidade de Minas e a rede de vilas serranas.',
                    'body': None,
                },
            },
        },
        {
            'key': 'services',
            'order': 20,
            'image_url': '/locaciones/hotel-parque-de-minas/pagina_26_foto_02.webp',
            'cta_url': None,
            'cta_label': 'discover',
            'translations': {
                'es': {
                    'eyebrow': 'Servicios de producción',
                    'title': 'Equipos, técnicos y proveedores locales.',
                    'subtitle': 'Fletes, catering, alojamiento, sonido, iluminación, maquillaje, drones y más.',
                    'body': None,
                },
                'en': {
                    'eyebrow': 'Production services',
                    'title': 'Local crews, technicians and suppliers.',
                    'subtitle': 'Transport, catering, lodging, sound, lighting, makeup, drones and more.',
                    'body': None,
                },
                'pt': {
                    'eyebrow': 'Serviços de produção',
                    'title': 'Equipes, técnicos e fornecedores locais.',
                    'subtitle': 'Fretes, catering, hospedagem, som, iluminação, maquiagem, drones e mais.',
                    'body': None,
                },
            },
        },
        {
            'key': 'permits',
            'order': 30,
            'image_url': '/locaciones/teatro-lavalleja/pagina_36_foto_02.webp',
            'cta_url': None,
            'cta_label': 'apply',
            'translations': {
                'es': {
                    'eyebrow': 'Permisos',
                    'title': 'Habilitaciones claras, en dos pasos.',
                    'subtitle': 'Solicitá un enlace seguro, completá el formulario y coordiná con la film commission.',
                    'body': None,
                },
                'en': {
                    'eyebrow': 'Permits',
                    'title': 'Clear permits, in two steps.',
                    'subtitle': 'Request a secure link, complete the form and coordinate with the film commission.',
                    'body': None,
                },
                'pt': {
                    'eyebrow': 'Permissões',
                    'title': 'Habilitações claras, em duas etapas.',
                    'subtitle': 'Solicite um link seguro, preencha o formulário e coordene com a film commission.',
                    'body': None,
                },
            },
        },
        {
            'key': 'contact',
            'order': 40,
            'image_url': '/locaciones/plaza-libertad/pagina_37_foto_05.webp',
            'cta_url': None,
            'cta_label': 'discover',
            'translations': {
                'es': {
                    'eyebrow': 'Contacto',
                    'title': 'Hablemos de tu próxima película.',
                    'subtitle': 'Asesoramiento gratuito para productoras, scouts, locadores y estudiantes.',
                    'body': None,
                },
                'en': {
                    'eyebrow': 'Contact',
                    'title': "Let's talk about your next film.",
                    'subtitle': 'Free advisory for producers, scouts, location managers and students.',
                    'body': None,
                },
                'pt': {
                    'eyebrow': 'Contato',
                    'title': 'Vamos falar do seu próximo filme.',
                    'subtitle': 'Atendimento gratuito para produtoras, scouts, locadores e estudantes.',
                    'body': None,
                },
            },
        },
    ]
    upsert_page('home', 0, home_translations, section_defs)

    upsert_page(
        'filming',
        10,
        {
            'es': {'title': 'Cómo filmar en Lavalleja', 'summary': 'Todo lo que necesitás saber para producir en el departamento: territorio, logística, permisos y red local.'},
            'en': {'title': 'Filming in Lavalleja', 'summary': 'Everything you need to know to produce in the department: territory, logistics, permits and the local network.'},
            'pt': {'title': 'Como filmar em Lavalleja', 'summary': 'Tudo o que você precisa saber para produzir no departamento: território, logística, permissões e rede local.'},
        },
        [
            {
                'key': 'why', 'order': 0, 'translations': {
                    'es': {'title': 'Por qué Lavalleja', 'body': 'A poco más de una hora y media de Montevideo, Lavalleja ofrece un mosaico único de sierras, piedra, quebradas de agua, pueblos detenidos en el tiempo y una capital departamental activa. El departamento combina accesibilidad operativa con una variedad visual que pocas regiones del país pueden igualar.'},
                    'en': {'title': 'Why Lavalleja', 'body': 'Just over an hour and a half from Montevideo, Lavalleja offers a unique mosaic of hills, stone, water ravines, towns frozen in time and a lively departmental capital. The department combines operational accessibility with a visual variety that few regions in the country can match.'},
                    'pt': {'title': 'Por que Lavalleja', 'body': 'A pouco mais de uma hora e meia de Montevidéu, Lavalleja oferece um mosaico único de serras, pedra, quebradas de água, vilas suspensas no tempo e uma capital departamental ativa. O departamento combina acessibilidade operacional com uma variedade visual que poucas regiões do país podem igualar.'},
                },
            },
            {
                'key': 'territory', 'order': 10, 'translations': {
                    'es': {'title': 'Un territorio compacto y diverso', 'body': 'En un radio de pocos kilómetros pasás de la plaza central de Minas a las formaciones graníticas del Cerro Arequita, a la arquitectura orgánica de Villa Serrana, a las cascadas del Penitente y a la ruralidad profunda del Geoparque Manantiales Serranos. Eso reduce logística, reduce tiempos de traslado y multiplica planos posibles por jornada.'},
                    'en': {'title': 'A compact, diverse territory', 'body': 'Within a few kilometers you go from the central square of Minas to the granite formations of Cerro Arequita, to the organic architecture of Villa Serrana, to the waterfalls of Penitente, and to the deep rurality of the Manantiales Serranos Geopark. Less logistics, shorter moves, more shots per day.'},
                    'pt': {'title': 'Um território compacto e diverso', 'body': 'Em poucos quilômetros você passa da praça central de Minas às formações graníticas do Cerro Arequita, à arquitetura orgânica de Villa Serrana, às cachoeiras do Penitente e à ruralidade profunda do Geoparque Manantiales Serranos. Menos logística, menos deslocamento, mais planos por jornada.'},
                },
            },
            {
                'key': 'proximity', 'order': 20, 'translations': {
                    'es': {'title': 'Cercanía con Montevideo', 'body': 'Desde la capital del país, la producción se instala en Lavalleja y vuelve en el día si hace falta. Los equipos pueden dormir en Minas, en Villa Serrana o en el campo, y mantener base logística a una distancia razonable del puerto, los aeropuertos y los proveedores nacionales.'},
                    'en': {'title': 'Close to Montevideo', 'body': 'From the capital, your crew can set up base in Lavalleja and return the same day if needed. Teams can sleep in Minas, in Villa Serrana or in the countryside, while keeping logistics reasonably close to the port, airports and national suppliers.'},
                    'pt': {'title': 'Proximidade com Montevidéu', 'body': 'A partir da capital, a produção se instala em Lavalleja e volta no mesmo dia, se necessário. As equipes podem dormir em Minas, em Villa Serrana ou no campo, mantendo base logística a uma distância razoável do porto, aeroportos e fornecedores nacionais.'},
                },
            },
            {
                'key': 'support', 'order': 30, 'translations': {
                    'es': {'title': 'Apoyo institucional', 'body': 'Lavalleja Filma funciona como nexo entre la producción y las áreas municipales, departamentales y nacionales necesarias para filmar. Coordinamos permisos, articulamos con la Intendencia, la Dirección de Tránsito, la Dirección de Cultura y otros organismos según el caso.'},
                    'en': {'title': 'Institutional support', 'body': 'Lavalleja Filma acts as the bridge between the production and the municipal, departmental and national areas required to film. We coordinate permits and connect you with the Intendencia, the Transit Authority, the Culture Directorate and other agencies as needed.'},
                    'pt': {'title': 'Apoio institucional', 'body': 'A Lavalleja Filma funciona como ponte entre a produção e as áreas municipais, departamentais e nacionais necessárias para filmar. Coordenamos permissões e articulamos com a Intendência, a Direção de Trânsito, a Direção de Cultura e outros órgãos conforme o caso.'},
                },
            },
            {
                'key': 'services', 'order': 40, 'translations': {
                    'es': {'title': 'Servicios locales', 'body': 'Trabajamos con proveedores y técnicos del departamento. Fleteros, alojamientos, catering, sonido, iluminación, maquillaje, vestuario, talleres, generadores, baños químicos y más. La guía de servicios se actualiza permanentemente.'},
                    'en': {'title': 'Local services', 'body': 'We work with local suppliers and technicians from the department. Freight, lodging, catering, sound, lighting, makeup, wardrobe, workshops, generators, portable restrooms and more. The services guide is constantly updated.'},
                    'pt': {'title': 'Serviços locais', 'body': 'Trabalhamos com fornecedores e técnicos do departamento. Fretes, hospedagem, catering, som, iluminação, maquiagem, figurino, oficinas, geradores, banheiros químicos e mais. O guia de serviços é atualizado permanentemente.'},
                },
            },
            {
                'key': 'permits', 'order': 50, 'translations': {
                    'es': {'title': 'Permisos y coordinación', 'body': 'El sistema de solicitudes de Lavalleja Filma se gestiona en dos pasos: un correo verificado que da acceso a un formulario completo, y una respuesta personalizada de la film commission con la coordinación de permisos según el caso.'},
                    'en': {'title': 'Permits and coordination', 'body': 'The Lavalleja Filma application system is managed in two steps: a verified email that grants access to a complete form, and a personalized response from the film commission with the corresponding permit coordination.'},
                    'pt': {'title': 'Permissões e coordenação', 'body': 'O sistema de solicitações da Lavalleja Filma é gerido em duas etapas: um e-mail verificado que dá acesso a um formulário completo, e uma resposta personalizada da film commission com a coordenação das permissões conforme o caso.'},
                },
            },
        ],
    )

    upsert_page(
        'contact',
        20,
        {
            'es': {'title': 'Contacto', 'summary': 'Escribinos para consultas generales, asesoría de locaciones, coordinación con la film commission o para sumar tu servicio a la guía.'},
            'en': {'title': 'Contact', 'summary': 'Write to us for general inquiries, location advice, coordination with the film commission, or to add your service to the guide.'},
            'pt': {'title': 'Contato', 'summary': 'Escreva para dúvidas gerais, assessoria de locações, coordenação com a film commission ou para incluir seu serviço no guia.'},
        },
        [],
    )

    upsert_page(
        'permits',
        30,
        {
            'es': {'title': 'Permisos para filmar', 'summary': 'Coordinamos habilitaciones municipales, de tránsito y uso de espacios públicos para rodajes en el departamento de Lavalleja.'},
            'en': {'title': 'Filming permits', 'summary': 'We coordinate municipal, traffic and public space permits for shootings across the department of Lavalleja.'},
            'pt': {'title': 'Permissões para filmar', 'summary': 'Coordenamos habilitações municipais, de trânsito e uso de espaços públicos para filmagens no departamento de Lavalleja.'},
        },
        [],
    )
    db.session.commit()

    click.echo('[+] Lavalleja Filma baseline content seeded.')


# ─── seed-locations ───────────────────────────────────────────────────────────

@click.command('seed-locations')
@click.option('--force', is_flag=True, help='Delete existing locations and categories before seeding.')
@with_appcontext
def seed_locations(force: bool):
    """Seed location categories and filming locations with trilingual data.

    Usage:
        flask seed-locations
        flask seed-locations --force
    """
    from .models import (
        SUPPORTED_LANGUAGES,
        LocationCategory, LocationCategoryTranslation,
        Location, LocationTranslation,
        SiteSetting, SiteSettingTranslation,
    )

    if force:
        click.echo('[*] Removing existing locations and categories...')
        db.session.query(LocationTranslation).delete()
        db.session.query(Location).delete()
        db.session.query(LocationCategoryTranslation).delete()
        db.session.query(LocationCategory).delete()
        db.session.commit()

    # ─── Location categories ──────────────────────────────────────────────
    categories = [
        {
            'slug': 'sierras-y-formaciones-rocosas',
            'order': 10,
            'translations': {
                'es': 'Sierras y formaciones rocosas',
                'en': 'Hills and rock formations',
                'pt': 'Serras e formações rochosas',
            },
        },
        {
            'slug': 'agua-y-sierras',
            'order': 20,
            'translations': {
                'es': 'Agua y sierras',
                'en': 'Water and hills',
                'pt': 'Água e serras',
            },
        },
        {
            'slug': 'pueblo-serrano',
            'order': 30,
            'translations': {
                'es': 'Pueblo serrano',
                'en': 'Hill village',
                'pt': 'Vila serrana',
            },
        },
        {
            'slug': 'arquitectura-patrimonial',
            'order': 40,
            'translations': {
                'es': 'Arquitectura patrimonial',
                'en': 'Heritage architecture',
                'pt': 'Arquitetura patrimonial',
            },
        },
        {
            'slug': 'lagos-y-embalses',
            'order': 50,
            'translations': {
                'es': 'Lagos y embalses',
                'en': 'Lakes and reservoirs',
                'pt': 'Lagos e represas',
            },
        },
        {
            'slug': 'miradores-y-monumentos',
            'order': 60,
            'translations': {
                'es': 'Miradores y monumentos',
                'en': 'Viewpoints and monuments',
                'pt': 'Mirantes e monumentos',
            },
        },
        {
            'slug': 'centro-historico-urbano',
            'order': 70,
            'translations': {
                'es': 'Centro histórico urbano',
                'en': 'Historic urban center',
                'pt': 'Centro histórico urbano',
            },
        },
        {
            'slug': 'religioso-y-panoramico',
            'order': 80,
            'translations': {
                'es': 'Religioso y panorámico',
                'en': 'Religious and panoramic',
                'pt': 'Religioso e panorâmico',
            },
        },
        {
            'slug': 'bosques-y-patrimonio-productivo',
            'order': 90,
            'translations': {
                'es': 'Bosques y patrimonio productivo',
                'en': 'Forests and productive heritage',
                'pt': 'Bosques e patrimônio produtivo',
            },
        },
        {
            'slug': 'cultura-y-escenarios',
            'order': 100,
            'translations': {
                'es': 'Cultura y escenarios',
                'en': 'Culture and stages',
                'pt': 'Cultura e palcos',
            },
        },
        {
            'slug': 'misticismo-y-ruinas',
            'order': 110,
            'translations': {
                'es': 'Misticismo y ruinas',
                'en': 'Mysticism and ruins',
                'pt': 'Misticismo e ruínas',
            },
        },
        {
            'slug': 'rural-y-productivo',
            'order': 120,
            'translations': {
                'es': 'Rural y productivo',
                'en': 'Rural and productive',
                'pt': 'Rural e produtivo',
            },
        },
        {
            'slug': 'industrial',
            'order': 130,
            'translations': {
                'es': 'Industrial',
                'en': 'Industrial',
                'pt': 'Industrial',
            },
        },
    ]

    cat_map = {}
    for entry in categories:
        cat = LocationCategory.query.filter_by(slug=entry['slug']).first()
        if not cat:
            cat = LocationCategory(slug=entry['slug'], order=entry.get('order', 0))
            db.session.add(cat)
            db.session.flush()
            for lang, name in entry['translations'].items():
                if lang not in SUPPORTED_LANGUAGES:
                    continue
                db.session.add(LocationCategoryTranslation(
                    category_id=cat.id, language=lang, name=name,
                ))
        else:
            for lang, name in entry['translations'].items():
                if lang not in SUPPORTED_LANGUAGES:
                    continue
                tr = LocationCategoryTranslation.query.filter_by(
                    category_id=cat.id, language=lang,
                ).first()
                if tr:
                    tr.name = name
                else:
                    db.session.add(LocationCategoryTranslation(
                        category_id=cat.id, language=lang, name=name,
                    ))
        cat_map[entry['slug']] = cat
    db.session.commit()
    click.echo(f'[+] {len(categories)} location categories seeded.')

    # ─── Locations ────────────────────────────────────────────────────────
    locations = [
        {
            'slug': 'cerro-arequita',
            'name': 'Cerro Arequita',
            'category_slug': 'sierras-y-formaciones-rocosas',
            'locality': 'Minas / zona rural',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 10,
            'is_published': True,
            'image_search_query': 'Cerro Arequita Lavalleja Uruguay',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/cerro-arequita/',
            'source_note': 'El portal oficial de Turismo Lavalleja presenta Cerro Arequita como uno de los íconos naturales del departamento.',
            'rights_note': 'Usar imágenes propias, municipales o con licencia confirmada antes de producción.',
            'translations': {
                'es': {
                    'name': 'Cerro Arequita',
                    'description': 'Gigante de piedra, agreste y místico, uno de los íconos naturales de Lavalleja.',
                    'film_value': 'Ideal para fantasía rural, aventura, western criollo, documental de naturaleza, escenas contemplativas, secuencias de ascenso, planos abiertos con textura geológica y atmósfera ancestral.',
                    'production_notes': 'Requiere relevamiento de accesos, permisos según zonas específicas, seguridad para ascensos y evaluación climática.',
                    'tags': 'roca, sierra, misticismo, cuevas, paisaje agreste, naturaleza',
                    'best_for': 'documental, ficción histórica, fantasía, aventura, videoclip',
                },
                'en': {
                    'name': 'Cerro Arequita',
                    'description': "A rugged and mystical stone landmark, one of Lavalleja's natural icons.",
                    'film_value': 'Ideal for rural fantasy, adventure, local western-style stories, nature documentaries, contemplative scenes, climbing sequences and wide shots with geological texture and ancestral atmosphere.',
                    'production_notes': 'Requires access scouting, permissions depending on the specific areas, climbing safety planning and weather assessment.',
                    'tags': 'rock, hills, mysticism, caves, rugged landscape, nature',
                    'best_for': 'documentary, historical fiction, fantasy, adventure, music video',
                },
                'pt': {
                    'name': 'Cerro Arequita',
                    'description': 'Gigante de pedra, agreste e místico, um dos ícones naturais de Lavalleja.',
                    'film_value': 'Ideal para fantasia rural, aventura, western crioulo, documentário de natureza, cenas contemplativas, sequências de subida e planos abertos com textura geológica e atmosfera ancestral.',
                    'production_notes': 'Requer levantamento de acessos, autorizações conforme as áreas específicas, segurança para subidas e avaliação climática.',
                    'tags': 'rocha, serra, misticismo, cavernas, paisagem agreste, natureza',
                    'best_for': 'documentário, ficção histórica, fantasia, aventura, videoclipe',
                },
            },
        },
        {
            'slug': 'salto-del-penitente',
            'name': 'Parque Salto del Penitente',
            'category_slug': 'agua-y-sierras',
            'locality': 'Ruta 8, zona serrana próxima a Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 20,
            'is_published': True,
            'image_search_query': 'Salto del Penitente Lavalleja Uruguay cascada',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/salto-del-penitente/',
            'source_note': 'La fuente oficial describe una cascada de 60 metros de longitud, lagunas cristalinas y entorno de piedra y vegetación serrana.',
            'rights_note': 'No usar imágenes de terceros sin autorización. Priorizar banco fotográfico propio.',
            'translations': {
                'es': {
                    'name': 'Parque Salto del Penitente',
                    'description': 'Cascada entre piedra y vegetación serrana, con lagunas de agua cristalina y paisaje de aventura.',
                    'film_value': 'Locación fuerte para escenas de naturaleza dramática, aventura, introspección, romance agreste, turismo activo, persecuciones en senderos, planos con agua, piedra y altura.',
                    'production_notes': 'El parque tiene actividades como tirolesa, rappel, cabalgatas y senderos. Conviene coordinar horarios, seguridad, flujo de visitantes y permisos con la administración del parque.',
                    'tags': 'cascada, lagunas, rocas, senderos, tirolesa, naturaleza',
                    'best_for': 'aventura, publicidad outdoor, documental, videoclip, ficción',
                },
                'en': {
                    'name': 'Salto del Penitente Park',
                    'description': 'A waterfall set among rock formations and hill vegetation, with clear water pools and an adventure landscape.',
                    'film_value': 'A strong location for dramatic nature scenes, adventure, introspection, rugged romance, active tourism, trail sequences and shots combining water, rock and height.',
                    'production_notes': 'The park offers activities such as ziplining, rappel, horseback riding and trails. Coordinate schedules, safety, visitor flow and permits with park management.',
                    'tags': 'waterfall, pools, rocks, trails, zipline, nature',
                    'best_for': 'adventure, outdoor advertising, documentary, music video, fiction',
                },
                'pt': {
                    'name': 'Parque Salto del Penitente',
                    'description': 'Cachoeira entre pedras e vegetação serrana, com lagoas de água cristalina e paisagem de aventura.',
                    'film_value': 'Locação forte para cenas de natureza dramática, aventura, introspecção, romance agreste, turismo ativo, perseguições em trilhas e planos com água, pedra e altura.',
                    'production_notes': 'O parque oferece atividades como tirolesa, rapel, cavalgadas e trilhas. Convém coordenar horários, segurança, fluxo de visitantes e autorizações com a administração do parque.',
                    'tags': 'cachoeira, lagoas, rochas, trilhas, tirolesa, natureza',
                    'best_for': 'aventura, publicidade outdoor, documentário, videoclipe, ficção',
                },
            },
        },
        {
            'slug': 'villa-serrana',
            'name': 'Villa Serrana',
            'category_slug': 'pueblo-serrano',
            'locality': 'Ruta 8 km 145',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 30,
            'is_published': True,
            'image_search_query': 'Villa Serrana Lavalleja Uruguay Ventorrillo lago',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/villa-serrana/',
            'source_note': 'La web oficial indica acceso por Ruta 8 km 145, diseño de Julio Vilamajó en 1945, lago, área de picnic, embalse y actividades como trekking, cabalgatas y mountain bike.',
            'rights_note': 'Priorizar banco fotográfico propio de Lavalleja Filma.',
            'translations': {
                'es': {
                    'name': 'Villa Serrana',
                    'description': 'Villa de descanso diseñada por Julio Vilamajó, con lago, embalse, naturaleza, trazados serranos y arquitectura singular.',
                    'film_value': 'Excelente para historias intimistas, cine contemplativo, turismo premium, escenas de retiro creativo, romance, misterio rural, wellness, slow cinema y narrativa de pueblo escondido.',
                    'production_notes': 'Tiene oferta gastronómica, almacenes, baños públicos, cabalgatas, trekking, mountain bike y opciones de alojamiento. Buena candidata para base de rodaje serrana.',
                    'tags': 'villa, sierras, lago, embalse, arquitectura, naturaleza, retiro',
                    'best_for': 'ficción, publicidad turística, wellness, drama, documental',
                },
                'en': {
                    'name': 'Villa Serrana',
                    'description': 'A hill retreat designed by Julio Vilamajó, with a lake, reservoir, nature, winding hill roads and distinctive architecture.',
                    'film_value': 'Excellent for intimate stories, contemplative cinema, premium tourism, creative retreat scenes, romance, rural mystery, wellness and hidden-village narratives.',
                    'production_notes': 'It offers food services, stores, public restrooms, horseback riding, trekking, mountain biking and lodging options. A strong candidate for a hill-region production base.',
                    'tags': 'village, hills, lake, reservoir, architecture, nature, retreat',
                    'best_for': 'fiction, tourism advertising, wellness, drama, documentary',
                },
                'pt': {
                    'name': 'Villa Serrana',
                    'description': 'Vila de descanso projetada por Julio Vilamajó, com lago, represa, natureza, traçados serranos e arquitetura singular.',
                    'film_value': 'Excelente para histórias intimistas, cinema contemplativo, turismo premium, cenas de retiro criativo, romance, mistério rural, wellness e narrativa de vila escondida.',
                    'production_notes': 'Conta com oferta gastronômica, armazéns, banheiros públicos, cavalgadas, trekking, mountain bike e hospedagem. Boa candidata para base de filmagem serrana.',
                    'tags': 'vila, serras, lago, represa, arquitetura, natureza, retiro',
                    'best_for': 'ficção, publicidade turística, wellness, drama, documentário',
                },
            },
        },
        {
            'slug': 'ventorrillo-de-la-buena-vista',
            'name': 'Ventorrillo de la Buena Vista',
            'category_slug': 'arquitectura-patrimonial',
            'locality': 'Villa Serrana',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 40,
            'is_published': True,
            'image_search_query': 'Ventorrillo de la Buena Vista Villa Serrana Lavalleja',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/villa-serrana/',
            'source_note': 'La web oficial lo identifica como símbolo de Villa Serrana, obra de Vilamajó construida en 1946 y declarada Monumento Histórico Nacional en 1979.',
            'rights_note': 'Fotografiar o filmar con autorización del establecimiento.',
            'translations': {
                'es': {
                    'name': 'Ventorrillo de la Buena Vista',
                    'description': 'Obra emblemática de Villa Serrana, construida en 1946 y declarada Monumento Histórico Nacional en 1979.',
                    'film_value': 'Una joya para escenas de arquitectura, época, gastronomía, encuentros íntimos, turismo sofisticado y planos con identidad de autor.',
                    'production_notes': 'Al ser Monumento Histórico Nacional, cualquier rodaje debe coordinarse cuidadosamente con responsables del lugar y eventuales permisos patrimoniales.',
                    'tags': 'Vilamajó, patrimonio, arquitectura, restaurante, sierras, historia',
                    'best_for': 'cine de época, drama, publicidad, gastronomía, documental arquitectónico',
                },
                'en': {
                    'name': 'Ventorrillo de la Buena Vista',
                    'description': 'An emblematic Villa Serrana building, built in 1946 and declared a National Historic Monument in 1979.',
                    'film_value': 'A gem for architectural scenes, period atmospheres, gastronomy, intimate encounters, refined tourism and authorial visual identity.',
                    'production_notes': 'As a National Historic Monument, any filming should be carefully coordinated with site managers and possible heritage authorities.',
                    'tags': 'Vilamajó, heritage, architecture, restaurant, hills, history',
                    'best_for': 'period film, drama, advertising, gastronomy, architectural documentary',
                },
                'pt': {
                    'name': 'Ventorrillo de la Buena Vista',
                    'description': 'Obra emblemática de Villa Serrana, construída em 1946 e declarada Monumento Histórico Nacional em 1979.',
                    'film_value': 'Uma joia para cenas de arquitetura, época, gastronomia, encontros íntimos, turismo sofisticado e planos com identidade autoral.',
                    'production_notes': 'Por ser Monumento Histórico Nacional, qualquer filmagem deve ser cuidadosamente coordenada com os responsáveis pelo local e eventuais autoridades patrimoniais.',
                    'tags': 'Vilamajó, patrimônio, arquitetura, restaurante, serras, história',
                    'best_for': 'cinema de época, drama, publicidade, gastronomia, documentário arquitetônico',
                },
            },
        },
        {
            'slug': 'represa-y-lago-villa-serrana',
            'name': 'Represa y lago de Villa Serrana',
            'category_slug': 'lagos-y-embalses',
            'locality': 'Villa Serrana',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 50,
            'is_published': True,
            'image_search_query': 'Represa lago Villa Serrana Lavalleja Uruguay',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/villa-serrana/',
            'source_note': 'El portal oficial destaca Villa Serrana como destino serrano con lago, embalse y contacto con la naturaleza.',
            'rights_note': 'Crear galería propia para uso promocional.',
            'translations': {
                'es': {
                    'name': 'Represa y lago de Villa Serrana',
                    'description': 'Lago y embalse serrano sobre el arroyo Miraflores, rodeado de naturaleza.',
                    'film_value': 'Funciona muy bien para escenas calmas, amaneceres, atardeceres, exteriores familiares, ficción romántica, viajes interiores y piezas institucionales de alta belleza visual.',
                    'production_notes': 'Revisar accesos, niveles de agua, época del año, tránsito turístico y condiciones de luz.',
                    'tags': 'lago, embalse, reflejos, sierras, picnic, naturaleza',
                    'best_for': 'publicidad, ficción romántica, documental, turismo, videoclip acústico',
                },
                'en': {
                    'name': 'Villa Serrana reservoir and lake',
                    'description': 'A hill lake and reservoir on the Miraflores stream, surrounded by nature.',
                    'film_value': 'Works very well for calm scenes, sunrises, sunsets, family exteriors, romantic fiction, inner journeys and visually polished institutional pieces.',
                    'production_notes': 'Check access, water levels, seasonality, tourist traffic and lighting conditions.',
                    'tags': 'lake, reservoir, reflections, hills, picnic, nature',
                    'best_for': 'advertising, romantic fiction, documentary, tourism, acoustic music video',
                },
                'pt': {
                    'name': 'Represa e lago de Villa Serrana',
                    'description': 'Lago e represa serrana sobre o arroio Miraflores, rodeados pela natureza.',
                    'film_value': 'Funciona muito bem para cenas calmas, amanheceres, entardeceres, exteriores familiares, ficção romântica, jornadas interiores e peças institucionais de grande beleza visual.',
                    'production_notes': 'Verificar acessos, níveis de água, época do ano, circulação turística e condições de luz.',
                    'tags': 'lago, represa, reflexos, serras, piquenique, natureza',
                    'best_for': 'publicidade, ficção romântica, documentário, turismo, videoclipe acústico',
                },
            },
        },
        {
            'slug': 'cerro-y-parque-artigas',
            'name': 'Cerro y Parque Artigas',
            'category_slug': 'miradores-y-monumentos',
            'locality': 'Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 60,
            'is_published': True,
            'image_search_query': 'Cerro Artigas Minas Lavalleja monumento ecuestre',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/cerro-y-parque-artigas/',
            'source_note': 'La web oficial indica que en su cima, a 280 metros, se ubica un monumento ecuestre de casi 18 metros de altura y 9 metros de ancho; también menciona miradores, museo y servicios.',
            'rights_note': 'Coordinar con administración municipal para tomas con dron o eventos.',
            'translations': {
                'es': {
                    'name': 'Cerro y Parque Artigas',
                    'description': 'Cerro con monumento ecuestre monumental al Gral. José Artigas, miradores, museo y eventos tradicionales.',
                    'film_value': 'Locación potente para épica cívica, planos heroicos, ceremonias, música popular, identidad nacional, tomas aéreas y escenas con escala monumental.',
                    'production_notes': 'Tiene acceso vehicular, estacionamiento, baños y miradores. Ideal para producción controlada, pero coordinar eventos como Noche de los Fogones.',
                    'tags': 'monumento, Artigas, mirador, cerro, épica, patrimonio',
                    'best_for': 'institucional, histórico, documental, videoclip, publicidad',
                },
                'en': {
                    'name': 'Cerro and Parque Artigas',
                    'description': 'A hill with a monumental equestrian statue of General José Artigas, viewpoints, a museum and traditional events.',
                    'film_value': 'A powerful location for civic epic, heroic shots, ceremonies, popular music, national identity, aerial footage and scenes with monumental scale.',
                    'production_notes': 'It has vehicle access, parking, restrooms and viewpoints. Suitable for controlled production, but coordinate around major events such as Noche de los Fogones.',
                    'tags': 'monument, Artigas, viewpoint, hill, epic, heritage',
                    'best_for': 'institutional, historical, documentary, music video, advertising',
                },
                'pt': {
                    'name': 'Cerro e Parque Artigas',
                    'description': 'Cerro com monumento equestre monumental ao General José Artigas, mirantes, museu e eventos tradicionais.',
                    'film_value': 'Locação potente para épica cívica, planos heroicos, cerimônias, música popular, identidade nacional, tomadas aéreas e cenas com escala monumental.',
                    'production_notes': 'Conta com acesso veicular, estacionamento, banheiros e mirantes. Ideal para produção controlada, mas é preciso coordenar eventos como a Noche de los Fogones.',
                    'tags': 'monumento, Artigas, mirante, morro, épica, patrimônio',
                    'best_for': 'institucional, histórico, documentário, videoclipe, publicidade',
                },
            },
        },
        {
            'slug': 'plaza-libertad-minas',
            'name': 'Plaza Libertad',
            'category_slug': 'centro-historico-urbano',
            'locality': 'Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 70,
            'is_published': True,
            'image_search_query': 'Plaza Libertad Minas Lavalleja Uruguay Catedral',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/plaza-libertad/',
            'source_note': 'La fuente oficial la describe como plaza principal de Minas, con monumento a Juan Antonio Lavalleja de 1902 y remodelación completa en 2018 con iluminación, fuente e integración peatonal.',
            'rights_note': 'Usar imágenes propias o municipales.',
            'translations': {
                'es': {
                    'name': 'Plaza Libertad',
                    'description': 'Plaza principal de Minas, con monumento ecuestre, fuente, Catedral cercana y entorno urbano peatonal.',
                    'film_value': 'Sirve para escenas urbanas de ciudad del interior, vida cotidiana, encuentros, campañas institucionales, planos nocturnos con iluminación y atmósfera de plaza colonial renovada.',
                    'production_notes': 'Buena accesibilidad, pero requiere coordinar cortes, horarios de baja circulación, sonido directo y permisos para uso de espacio público.',
                    'tags': 'plaza, ciudad, fuente, monumento, catedral, peatonal',
                    'best_for': 'ficción urbana, institucional, publicidad, documental social',
                },
                'en': {
                    'name': 'Plaza Libertad',
                    'description': "Minas' main square, with an equestrian monument, fountain, nearby Cathedral and pedestrian urban surroundings.",
                    'film_value': 'Useful for small-city urban scenes, everyday life, encounters, institutional campaigns, night shots and the atmosphere of a renewed colonial-style square.',
                    'production_notes': 'Good accessibility, but street control, low-traffic hours, direct sound and public-space permits should be coordinated.',
                    'tags': 'square, city, fountain, monument, cathedral, pedestrian',
                    'best_for': 'urban fiction, institutional, advertising, social documentary',
                },
                'pt': {
                    'name': 'Plaza Libertad',
                    'description': 'Praça principal de Minas, com monumento equestre, fonte, Catedral próxima e entorno urbano de pedestres.',
                    'film_value': 'Serve para cenas urbanas de cidade do interior, vida cotidiana, encontros, campanhas institucionais, planos noturnos com iluminação e atmosfera de praça colonial renovada.',
                    'production_notes': 'Boa acessibilidade, mas requer coordenação de cortes, horários de baixa circulação, som direto e autorizações para uso do espaço público.',
                    'tags': 'praça, cidade, fonte, monumento, catedral, pedestre',
                    'best_for': 'ficção urbana, institucional, publicidade, documentário social',
                },
            },
        },
        {
            'slug': 'catedral-de-minas',
            'name': 'Catedral de la Inmaculada Concepción de Minas',
            'category_slug': 'arquitectura-patrimonial',
            'locality': 'Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 80,
            'is_published': True,
            'image_search_query': 'Catedral de Minas Lavalleja Uruguay',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/plaza-libertad/',
            'source_note': 'La página oficial de Plaza Libertad la recomienda como visita cercana e indica que la actual Catedral de Minas fue inaugurada en 1892.',
            'rights_note': 'Solicitar permisos para interiores.',
            'translations': {
                'es': {
                    'name': 'Catedral de la Inmaculada Concepción de Minas',
                    'description': 'Catedral histórica frente al eje urbano central de Minas.',
                    'film_value': 'Gran fondo para escenas patrimoniales, ceremonias, entrevistas, documentales históricos, recorridos culturales y planos de centro urbano con identidad.',
                    'production_notes': 'Requiere autorización eclesiástica para interiores o uso específico del edificio. Exteriores coordinables como espacio urbano.',
                    'tags': 'catedral, iglesia, patrimonio, centro, religioso, historia',
                    'best_for': 'documental, ficción histórica, institucional, cultural',
                },
                'en': {
                    'name': 'Minas Cathedral',
                    'description': 'A historic cathedral facing the central urban axis of Minas.',
                    'film_value': 'A strong background for heritage scenes, ceremonies, interviews, historical documentaries, cultural routes and city-center shots with identity.',
                    'production_notes': 'Requires church authorization for interiors or specific use of the building. Exteriors can be coordinated as urban public space.',
                    'tags': 'cathedral, church, heritage, downtown, religious, history',
                    'best_for': 'documentary, historical fiction, institutional, cultural',
                },
                'pt': {
                    'name': 'Catedral de Minas',
                    'description': 'Catedral histórica diante do eixo urbano central de Minas.',
                    'film_value': 'Grande cenário para cenas patrimoniais, cerimônias, entrevistas, documentários históricos, roteiros culturais e planos de centro urbano com identidade.',
                    'production_notes': 'Requer autorização eclesiástica para interiores ou uso específico do edifício. Exteriores podem ser coordenados como espaço urbano.',
                    'tags': 'catedral, igreja, patrimônio, centro, religioso, história',
                    'best_for': 'documentário, ficção histórica, institucional, cultural',
                },
            },
        },
        {
            'slug': 'cerro-verdun',
            'name': 'Cerro Verdún / Santuario Virgen del Verdún',
            'category_slug': 'religioso-y-panoramico',
            'locality': 'Ruta 12, a 6 km de Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 90,
            'is_published': True,
            'image_search_query': 'Cerro Verdun Minas Lavalleja Virgen del Verdun',
            'source_url': 'https://lavalleja.uy/bienestar-y-espiritualidad/cerro-verdun/',
            'source_note': 'La web oficial lo ubica en Ruta 12, a 6 km del centro de Minas; lo describe como el cerro más alto del valle, de 326 metros, con santuario desde 1901 y peregrinación cada 19 de abril.',
            'rights_note': 'Coordinar permisos religiosos y municipales.',
            'translations': {
                'es': {
                    'name': 'Cerro Verdún / Santuario Virgen del Verdún',
                    'description': 'Cerro religioso y panorámico con santuario en la cima, peregrinación anual y fuerte valor simbólico.',
                    'film_value': 'Excelente para escenas de peregrinación, fe popular, drama espiritual, planos de ascenso, amanecer, vistas de valle y documental religioso.',
                    'production_notes': 'Coordinar especialmente en fechas de peregrinación. El 19 de abril concentra miles de personas, útil para documental pero complejo para ficción controlada.',
                    'tags': 'santuario, peregrinación, cerro, virgen, mirador, espiritualidad',
                    'best_for': 'documental, drama, religioso, institucional, fotografía aérea',
                },
                'en': {
                    'name': 'Cerro Verdún / Virgen del Verdún Sanctuary',
                    'description': 'A religious and panoramic hill with a sanctuary at the top, an annual pilgrimage and strong symbolic value.',
                    'film_value': 'Excellent for pilgrimage scenes, popular faith, spiritual drama, ascent shots, sunrise, valley views and religious documentary.',
                    'production_notes': 'Coordinate carefully around pilgrimage dates. April 19 attracts thousands of people, useful for documentary but complex for controlled fiction.',
                    'tags': 'sanctuary, pilgrimage, hill, virgin, viewpoint, spirituality',
                    'best_for': 'documentary, drama, religious, institutional, aerial photography',
                },
                'pt': {
                    'name': 'Cerro Verdún / Santuário Virgem do Verdún',
                    'description': 'Cerro religioso e panorâmico com santuário no topo, peregrinação anual e forte valor simbólico.',
                    'film_value': 'Excelente para cenas de peregrinação, fé popular, drama espiritual, planos de subida, amanhecer, vistas do vale e documentário religioso.',
                    'production_notes': 'Coordenar especialmente em datas de peregrinação. O dia 19 de abril concentra milhares de pessoas, útil para documentário mas complexo para ficção controlada.',
                    'tags': 'santuário, peregrinação, morro, virgem, mirante, espiritualidade',
                    'best_for': 'documentário, drama, religioso, institucional, fotografia aérea',
                },
            },
        },
        {
            'slug': 'parque-salus',
            'name': 'Parque Salus / Fuente del Puma',
            'category_slug': 'bosques-y-patrimonio-productivo',
            'locality': 'Zona Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 100,
            'is_published': True,
            'image_search_query': 'Parque Salus Fuente del Puma Minas Lavalleja',
            'source_url': 'https://uruguaynatural.com/es/places/7016/',
            'source_note': 'Uruguay Natural menciona la Reserva Salus dentro de los lugares de Lavalleja para desconectar en tranquilidad.',
            'rights_note': 'Requiere confirmación de permisos y derechos de imagen del predio.',
            'translations': {
                'es': {
                    'name': 'Parque Salus / Fuente del Puma',
                    'description': 'Reserva asociada a la marca Salus, con vegetación, caminos, fuente y fuerte identidad visual.',
                    'film_value': 'Puede funcionar para escenas de bosque, marca país, naturaleza accesible, memoria industrial, publicidad de bienestar, recorridos familiares y estética de parque antiguo.',
                    'production_notes': 'Verificar condiciones actuales de acceso, permisos privados o institucionales y disponibilidad de áreas filmables.',
                    'tags': 'bosque, puma, fuente, reserva, eucaliptos, camino',
                    'best_for': 'publicidad, documental, ficción familiar, bienestar, institucional',
                },
                'en': {
                    'name': 'Salus Park / Fuente del Puma',
                    'description': 'A reserve associated with the Salus brand, with vegetation, paths, a fountain and strong visual identity.',
                    'film_value': 'Can work for forest scenes, country-brand imagery, accessible nature, industrial memory, wellness advertising, family routes and old-park aesthetics.',
                    'production_notes': 'Verify current access conditions, private or institutional permits and availability of filmable areas.',
                    'tags': 'forest, puma, fountain, reserve, eucalyptus, path',
                    'best_for': 'advertising, documentary, family fiction, wellness, institutional',
                },
                'pt': {
                    'name': 'Parque Salus / Fonte del Puma',
                    'description': 'Reserva associada à marca Salus, com vegetação, caminhos, fonte e forte identidade visual.',
                    'film_value': 'Pode funcionar para cenas de bosque, marca país, natureza acessível, memória industrial, publicidade de bem-estar, percursos familiares e estética de parque antigo.',
                    'production_notes': 'Verificar condições atuais de acesso, autorizações privadas ou institucionais e disponibilidade de áreas filmáveis.',
                    'tags': 'bosque, puma, fonte, reserva, eucaliptos, caminho',
                    'best_for': 'publicidade, documentário, ficção familiar, bem-estar, institucional',
                },
            },
        },
        {
            'slug': 'teatro-lavalleja',
            'name': 'Teatro Lavalleja',
            'category_slug': 'cultura-y-escenarios',
            'locality': 'Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 110,
            'is_published': True,
            'image_search_query': 'Teatro Lavalleja Minas Uruguay',
            'source_url': 'https://www.tripadvisor.com.ar/Tourism-g2697407-Lavalleja_Department-Vacations.html',
            'source_note': 'Tripadvisor lo lista entre los atractivos de arte e historia del departamento. Usar solo como fuente auxiliar, no como fuente institucional principal.',
            'rights_note': 'Usar fotografías propias del teatro y gestionar permisos de interior.',
            'translations': {
                'es': {
                    'name': 'Teatro Lavalleja',
                    'description': 'Espacio teatral y cultural de Minas.',
                    'film_value': 'Locación útil para escenas de escenario, backstage, entrevistas culturales, ficción artística, documental musical y piezas institucionales sobre cultura local.',
                    'production_notes': 'Coordinar disponibilidad, iluminación, sonido, restricciones de montaje y preservación del espacio.',
                    'tags': 'teatro, escenario, cultura, butacas, arte, interior',
                    'best_for': 'ficción, documental cultural, videoclip, entrevistas, teatro filmado',
                },
                'en': {
                    'name': 'Lavalleja Theater',
                    'description': 'A theater and cultural venue in Minas.',
                    'film_value': 'Useful for stage scenes, backstage, cultural interviews, artistic fiction, music documentary and institutional pieces about local culture.',
                    'production_notes': 'Coordinate availability, lighting, sound, setup restrictions and preservation of the space.',
                    'tags': 'theater, stage, culture, seats, art, interior',
                    'best_for': 'fiction, cultural documentary, music video, interviews, filmed theater',
                },
                'pt': {
                    'name': 'Teatro Lavalleja',
                    'description': 'Espaço teatral e cultural de Minas.',
                    'film_value': 'Locação útil para cenas de palco, bastidores, entrevistas culturais, ficção artística, documentário musical e peças institucionais sobre cultura local.',
                    'production_notes': 'Coordenar disponibilidade, iluminação, som, restrições de montagem e preservação do espaço.',
                    'tags': 'teatro, palco, cultura, poltronas, arte, interior',
                    'best_for': 'ficção, documentário cultural, videoclipe, entrevistas, teatro filmado',
                },
            },
        },
        {
            'slug': 'valle-del-hilo-de-la-vida',
            'name': 'Valle del Hilo de la Vida',
            'category_slug': 'misticismo-y-ruinas',
            'locality': 'Lavalleja',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 120,
            'is_published': True,
            'image_search_query': 'Valle del Hilo de la Vida Lavalleja Uruguay',
            'source_url': 'https://www.tripadvisor.com.ar/Tourism-g2697407-Lavalleja_Department-Vacations.html',
            'source_note': 'Tripadvisor lo lista entre los atractivos de arte e historia de Lavalleja, categorizado como ruinas antiguas. Fuente auxiliar, requiere verificación institucional.',
            'rights_note': 'Confirmar titularidad y permisos antes de promoción formal.',
            'translations': {
                'es': {
                    'name': 'Valle del Hilo de la Vida',
                    'description': 'Sitio asociado a ruinas, espiritualidad y paisaje alternativo.',
                    'film_value': 'Interesante para ficción mística, documental alternativo, escenas oníricas, misterio, new age, arqueología imaginaria y estética ritual.',
                    'production_notes': 'Verificar propiedad, acceso, permisos y sensibilidad del sitio. Ideal hacer scouting presencial antes de ofrecerlo como locación premium.',
                    'tags': 'ruinas, místico, valle, piedra, espiritualidad, misterio',
                    'best_for': 'fantasía, documental, misterio, videoclip, experimental',
                },
                'en': {
                    'name': 'Valle del Hilo de la Vida',
                    'description': 'A site associated with ruins, spirituality and an alternative landscape.',
                    'film_value': 'Interesting for mystical fiction, alternative documentary, dreamlike scenes, mystery, new age, imagined archaeology and ritual aesthetics.',
                    'production_notes': 'Verify ownership, access, permissions and site sensitivity. On-site scouting is recommended before promoting it as a premium location.',
                    'tags': 'ruins, mystical, valley, stone, spirituality, mystery',
                    'best_for': 'fantasy, documentary, mystery, music video, experimental',
                },
                'pt': {
                    'name': 'Valle del Hilo de la Vida',
                    'description': 'Local associado a ruínas, espiritualidade e paisagem alternativa.',
                    'film_value': 'Interessante para ficção mística, documentário alternativo, cenas oníricas, mistério, new age, arqueologia imaginária e estética ritual.',
                    'production_notes': 'Verificar propriedade, acesso, autorizações e sensibilidade do local. Ideal fazer scouting presencial antes de oferecê-lo como locação premium.',
                    'tags': 'ruínas, místico, vale, pedra, espiritualidade, mistério',
                    'best_for': 'fantasia, documentário, mistério, videoclipe, experimental',
                },
            },
        },
        {
            'slug': 'estancia-la-pilona',
            'name': 'Estancia La Pilona',
            'category_slug': 'rural-y-productivo',
            'locality': 'Lavalleja rural',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 130,
            'is_published': True,
            'image_search_query': 'Estancia La Pilona Lavalleja Uruguay',
            'source_url': 'https://www.tripadvisor.com.ar/Tourism-g2697407-Lavalleja_Department-Vacations.html',
            'source_note': 'Tripadvisor la lista entre las cosas que hacer en Lavalleja, categorizada como granja. Fuente auxiliar, requiere verificación institucional.',
            'rights_note': 'Gestionar autorización privada.',
            'translations': {
                'es': {
                    'name': 'Estancia La Pilona',
                    'description': 'Estancia / granja turística dentro del paisaje rural de Lavalleja.',
                    'film_value': 'Útil para representar campo uruguayo, vida rural, producción, caballos, familia, tradición, gastronomía y escenas de trabajo agropecuario.',
                    'production_notes': 'Requiere contacto directo con propietarios. Buena candidata para locación privada con control de rodaje.',
                    'tags': 'estancia, campo, granja, caballos, ruralidad, tradición',
                    'best_for': 'publicidad, ficción rural, documental, gastronomía, turismo',
                },
                'en': {
                    'name': 'Estancia La Pilona',
                    'description': "A ranch / farm tourism location within Lavalleja's rural landscape.",
                    'film_value': 'Useful for representing Uruguayan countryside, rural life, production, horses, family, tradition, gastronomy and agricultural work scenes.',
                    'production_notes': 'Requires direct contact with owners. A good candidate for a private location with controlled filming conditions.',
                    'tags': 'ranch, countryside, farm, horses, rural life, tradition',
                    'best_for': 'advertising, rural fiction, documentary, gastronomy, tourism',
                },
                'pt': {
                    'name': 'Estancia La Pilona',
                    'description': 'Estância / fazenda turística dentro da paisagem rural de Lavalleja.',
                    'film_value': 'Útil para representar o campo uruguaio, vida rural, produção, cavalos, família, tradição, gastronomia e cenas de trabalho agropecuário.',
                    'production_notes': 'Requer contato direto com proprietários. Boa candidata para locação privada com controle de filmagem.',
                    'tags': 'estância, campo, fazenda, cavalos, ruralidade, tradição',
                    'best_for': 'publicidade, ficção rural, documentário, gastronomia, turismo',
                },
            },
        },
        {
            'slug': 'planta-cementos-artigas',
            'name': 'Planta Cementos Artigas',
            'category_slug': 'industrial',
            'locality': 'Ruta 8, km 114, zona Minas',
            'department': 'Lavalleja',
            'country': 'Uruguay',
            'order': 140,
            'is_published': False,
            'image_search_query': 'Planta Cementos Artigas Lavalleja Minas Uruguay',
            'source_url': 'https://lavalleja.uy/',
            'source_note': 'Locación productiva/industrial de interés audiovisual. Verificar información específica y permisos antes de promoción pública.',
            'rights_note': 'No incluir en catálogo público sin autorización empresarial expresa.',
            'translations': {
                'es': {
                    'name': 'Planta Cementos Artigas',
                    'description': 'Paisaje industrial de gran escala con silos, torres, cintas y entorno serrano-productivo.',
                    'film_value': 'Perfecta para estética industrial, documental productivo, publicidad institucional, escenas distópicas suaves, contraste naturaleza-industria y narrativa laboral.',
                    'production_notes': 'Locación de alta complejidad: seguridad industrial, permisos empresariales, seguros, protocolos y planificación estricta.',
                    'tags': 'industria, cemento, silos, torres, cantera, trabajo',
                    'best_for': 'documental industrial, publicidad corporativa, ficción, institucional',
                },
                'en': {
                    'name': 'Cementos Artigas Plant',
                    'description': 'A large-scale industrial landscape with silos, towers, conveyor structures and a hill-production environment.',
                    'film_value': 'Perfect for industrial aesthetics, production documentaries, institutional advertising, soft dystopian scenes, nature-industry contrast and labor narratives.',
                    'production_notes': 'High-complexity location: industrial safety, corporate permissions, insurance, protocols and strict planning are required.',
                    'tags': 'industry, cement, silos, towers, quarry, labor',
                    'best_for': 'industrial documentary, corporate advertising, fiction, institutional',
                },
                'pt': {
                    'name': 'Planta Cementos Artigas',
                    'description': 'Paisagem industrial de grande escala com silos, torres, esteiras e entorno serrano-produtivo.',
                    'film_value': 'Perfeita para estética industrial, documentário produtivo, publicidade institucional, cenas distópicas leves, contraste natureza-indústria e narrativa laboral.',
                    'production_notes': 'Locação de alta complexidade: segurança industrial, autorizações empresariais, seguros, protocolos e planejamento rigoroso.',
                    'tags': 'indústria, cimento, silos, torres, pedreira, trabalho',
                    'best_for': 'documentário industrial, publicidade corporativa, ficção, institucional',
                },
            },
        },
    ]

    created = 0
    updated = 0
    for entry in locations:
        loc = Location.query.filter_by(slug=entry['slug']).first()
        cat = cat_map.get(entry['category_slug'])

        if not loc:
            loc = Location(slug=entry['slug'])
            db.session.add(loc)
            created += 1
        else:
            updated += 1

        loc.category_id = cat.id if cat else None
        loc.locality = entry.get('locality')
        loc.department = entry.get('department')
        loc.country = entry.get('country', 'Uruguay')
        loc.image_search_query = entry.get('image_search_query')
        loc.source_url = entry.get('source_url')
        loc.source_note = entry.get('source_note')
        loc.rights_note = entry.get('rights_note')
        loc.is_published = entry.get('is_published', True)
        loc.is_active = True
        loc.order = entry.get('order', 0)

        db.session.flush()

        for lang, tr_data in entry['translations'].items():
            if lang not in SUPPORTED_LANGUAGES:
                continue
            tr = LocationTranslation.query.filter_by(
                location_id=loc.id, language=lang,
            ).first()
            if not tr:
                tr = LocationTranslation(
                    location_id=loc.id, language=lang,
                )
                db.session.add(tr)
            tr.name = tr_data['name']
            tr.description = tr_data.get('description')
            tr.film_value = tr_data.get('film_value')
            tr.production_notes = tr_data.get('production_notes')
            tr.tags = tr_data.get('tags')
            tr.best_for = tr_data.get('best_for')

    db.session.commit()
    click.echo(f'[+] {created} locations created, {updated} updated.')

    # ─── Site setting: film positioning ───────────────────────────────────
    positioning = {
        'key': 'lavalleja_film_positioning',
        'translations': {
            'es': {
                'title': 'Lavalleja como territorio audiovisual',
                'description': 'Lavalleja combina sierras, cascadas, quebradas, pueblos serranos, patrimonio urbano, espiritualidad popular, ruralidad, arquitectura singular y paisajes industriales. Es una base ideal para rodajes de ficción, documental, publicidad, videoclips, turismo y contenidos institucionales.',
            },
            'en': {
                'title': 'Lavalleja as an audiovisual territory',
                'description': 'Lavalleja combines hills, waterfalls, ravines, hill villages, urban heritage, popular spirituality, rural landscapes, distinctive architecture and industrial settings. It is an ideal base for fiction, documentary, advertising, music videos, tourism and institutional content.',
            },
            'pt': {
                'title': 'Lavalleja como território audiovisual',
                'description': 'Lavalleja combina serras, cachoeiras, quebradas, vilas serranas, patrimônio urbano, espiritualidade popular, ruralidade, arquitetura singular e paisagens industriais. É uma base ideal para filmagens de ficção, documentário, publicidade, videoclipes, turismo e conteúdos institucionais.',
            },
        },
    }

    setting = SiteSetting.query.filter_by(key=positioning['key']).first()
    if not setting:
        setting = SiteSetting(key=positioning['key'])
        db.session.add(setting)
        db.session.flush()

    setting.value = 'https://uruguayaudiovisual.com/en/find-your-location/'

    for tr in setting.translations:
        db.session.delete(tr)
    db.session.flush()

    for lang, data in positioning['translations'].items():
        if lang not in SUPPORTED_LANGUAGES:
            continue
        text = json.dumps(data, ensure_ascii=False)
        db.session.add(SiteSettingTranslation(
            setting_id=setting.id, language=lang, text=text,
        ))
    db.session.commit()
    click.echo('[+] Film positioning site setting seeded.')
    click.echo('[+] Seed complete.')


# ─── repair-alembic ───────────────────────────────────────────────────────────

@click.command('repair-alembic')
@with_appcontext
def repair_alembic():
    """Stamp alembic_version to head (use when migrations are out of sync)."""
    from flask_migrate import stamp
    stamp()
    click.echo('[+] Alembic stamped to head.')
