"""
Public read-only API used by the Lavalleja Filma Astro frontend.

All endpoints:
  - are anonymous (no auth) so the static site can call them
  - return JSON shaped to match the multilingual content model
  - accept `?lang=es|en|pt` (default: es)
  - never break the page: they always return a structured payload
    (possibly with empty items) instead of raising.

Endpoints:
  GET /api/public/home                       – bundle: home + sections + panels
  GET /api/public/pages                      – list page slugs (admin/debug)
  GET /api/public/pages/<slug>               – full page (translations + sections)
  GET /api/public/locations                  – list of locations
  GET /api/public/locations/<slug>           – single location detail
  GET /api/public/location-categories        – list of location categories
  GET /api/public/services                   – list of local services
  GET /api/public/service-categories         – list of service categories
  GET /api/public/settings                   – public site settings
  POST /api/public/contact                   – contact form submission
  POST /api/public/permit/request-token      – permit step 1 (placeholder
                                                for the existing frontend
                                                contract; stores the
                                                pre-application email so
                                                the film commission gets
                                                notified)
  GET  /api/public/permit/validate-token     – reserved for future use
  POST /api/public/permit/application        – permit step 2 (full form)
"""
import re
import secrets
import string
from datetime import datetime, timezone

from flask import request
from sqlalchemy import or_

from . import api_bp
from ..extensions import db
from ..models import (
    SUPPORTED_LANGUAGES,
    Page, PageSection,
    Location, LocationCategory,
    LocalService, ServiceCategory,
    PermitRequest,
    ContactMessage,
    SiteSetting,
)
from ..services.email_service import (
    send_permit_request_email,
    send_contact_message_email,
)


# ─── helpers ───────────────────────────────────────────────────────────────


def _bad(msg: str, code: int = 400):
    return {"error": msg}, code


def _ok(data: dict, code: int = 200):
    return data, code


def _resolve_lang() -> str:
    """Return a supported language code, defaulting to 'es'."""
    raw = (request.args.get("lang") or request.args.get("locale") or "es").lower()
    return raw if raw in SUPPORTED_LANGUAGES else "es"


def _generate_permit_code() -> str:
    """Human-friendly permit code, e.g. LF-2026-AB12CD."""
    year = datetime.now(timezone.utc).year
    alphabet = string.ascii_uppercase + string.digits
    suffix = "".join(secrets.choice(alphabet) for _ in range(6))
    return f"LF-{year}-{suffix}"


# ─── home bundle ───────────────────────────────────────────────────────────


@api_bp.route("/public/home", methods=["GET"], strict_slashes=False)
def public_home():
    """
    Returns the bundle the frontend needs to render the home page:
    - the `home` page (with all sections in every language)
    - the list of site settings used by the home (e.g. institutional text)

    The frontend typically calls this once per locale change.
    """
    lang = _resolve_lang()
    page = Page.query.filter_by(slug="home", is_active=True).first()
    if not page:
        return _ok({"language": lang, "page": None, "sections": []})

    sections = [s.to_dict(lang) for s in page.sections if s.is_active]
    return _ok({
        "language": lang,
        "page": page.to_dict(lang),
        "sections": sections,
    })


@api_bp.route("/public/site-bundle", methods=["GET"], strict_slashes=False)
def public_site_bundle():
    """
    Returns the frontend content bundle for a locale in a single request.

    This is the public source of truth for site copy that used to live in the
    Astro dictionaries. The frontend can hydrate navigation, metadata, footer
    blocks, and content pages from this payload without shipping hardcoded copy.
    """
    lang = _resolve_lang()
    page_slugs = ("home", "filming", "contact", "permits")
    pages = (
        Page.query
        .filter(Page.slug.in_(page_slugs), Page.is_active.is_(True))
        .order_by(Page.order, Page.id)
        .all()
    )
    settings = (
        SiteSetting.query
        .filter_by(is_active=True)
        .order_by(SiteSetting.order, SiteSetting.id)
        .all()
    )

    return _ok({
        "language": lang,
        "pages": {
            page.slug: {
                **page.to_dict(lang),
                "sections": [section.to_dict(lang) for section in page.sections if section.is_active],
            }
            for page in pages
        },
        "settings": [setting.to_dict(lang) for setting in settings],
    })


# ─── pages ────────────────────────────────────────────────────────────────


@api_bp.route("/public/pages", methods=["GET"], strict_slashes=False)
def public_pages_index():
    """List all active page slugs. Useful for build-time validation."""
    pages = Page.query.filter_by(is_active=True).order_by(Page.order).all()
    return _ok({
        "pages": [
            {
                "slug": p.slug,
                "translations": [t.to_dict() for t in p.translations],
            } for p in pages
        ]
    })


@api_bp.route("/public/pages/<slug>", methods=["GET"], strict_slashes=False)
def public_page_detail(slug: str):
    lang = _resolve_lang()
    page = Page.query.filter_by(slug=slug, is_active=True).first()
    if not page:
        return _bad("Página no encontrada.", 404)
    return _ok({
        "language": lang,
        "page": page.to_dict(lang),
        "sections": [s.to_dict(lang) for s in page.sections if s.is_active],
    })


# ─── locations ────────────────────────────────────────────────────────────


@api_bp.route("/public/location-categories", methods=["GET"], strict_slashes=False)
def public_location_categories():
    lang = _resolve_lang()
    cats = (
        LocationCategory.query
        .filter_by(is_active=True)
        .order_by(LocationCategory.order, LocationCategory.id)
        .all()
    )
    return _ok({
        "language": lang,
        "categories": [c.to_dict(lang) for c in cats],
    })


@api_bp.route("/public/locations", methods=["GET"], strict_slashes=False)
def public_locations():
    lang = _resolve_lang()
    category = (request.args.get("category") or "").strip()
    q = Location.query.filter_by(is_active=True)
    if category:
        q = q.join(LocationCategory, isouter=True).filter(
            or_(
                LocationCategory.slug == category,
                LocationCategory.id == category if category.isdigit() else False,
            )
        )
    items = q.order_by(Location.order, Location.id).all()
    return _ok({
        "language": lang,
        "items": [l.to_dict(lang) for l in items],
    })


@api_bp.route("/public/locations/<slug>", methods=["GET"], strict_slashes=False)
def public_location_detail(slug: str):
    lang = _resolve_lang()
    loc = Location.query.filter_by(slug=slug, is_active=True).first()
    if not loc:
        return _bad("Locación no encontrada.", 404)
    return _ok({"language": lang, "location": loc.to_dict(lang)})


# ─── services ─────────────────────────────────────────────────────────────


@api_bp.route("/public/service-categories", methods=["GET"], strict_slashes=False)
def public_service_categories():
    lang = _resolve_lang()
    cats = (
        ServiceCategory.query
        .filter_by(is_active=True)
        .order_by(ServiceCategory.order, ServiceCategory.id)
        .all()
    )
    return _ok({
        "language": lang,
        "categories": [c.to_dict(lang) for c in cats],
    })


@api_bp.route("/public/services", methods=["GET"], strict_slashes=False)
def public_services():
    lang = _resolve_lang()
    category = (request.args.get("category") or "").strip()
    q = LocalService.query.filter_by(is_active=True)
    if category:
        q = q.join(ServiceCategory, isouter=True).filter(
            or_(
                ServiceCategory.slug == category,
                ServiceCategory.id == category if category.isdigit() else False,
            )
        )
    items = q.order_by(LocalService.order, LocalService.id).all()
    return _ok({
        "language": lang,
        "items": [s.to_dict(lang) for s in items],
    })


# ─── site settings ────────────────────────────────────────────────────────


@api_bp.route("/public/settings", methods=["GET"], strict_slashes=False)
def public_settings():
    lang = _resolve_lang()
    items = (
        SiteSetting.query
        .filter_by(is_active=True)
        .order_by(SiteSetting.order, SiteSetting.id)
        .all()
    )
    return _ok({
        "language": lang,
        "settings": [s.to_dict(lang) for s in items],
    })


# ─── contact form ─────────────────────────────────────────────────────────


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@api_bp.route("/public/contact", methods=["POST"], strict_slashes=False)
def public_contact():
    """Receive the public contact form and forward it to the commission."""
    body = request.get_json(silent=True) or {}

    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    subject = (body.get("subject") or "").strip()
    message = (body.get("message") or "").strip()
    locale = (body.get("locale") or "es").lower()
    if locale not in SUPPORTED_LANGUAGES:
        locale = "es"

    # Math captcha – the frontend sends a, b and the answer; we re-verify.
    try:
        captcha_a = int(body.get("captcha_a"))
        captcha_b = int(body.get("captcha_b"))
        captcha_answer = int(body.get("captcha_answer"))
    except (TypeError, ValueError):
        return _bad("Verificación de seguridad inválida.", 400)
    if captcha_a + captcha_b != captcha_answer:
        return _bad("Verificación de seguridad incorrecta.", 400)

    if not name or not email or not message:
        return _bad("Nombre, correo y mensaje son requeridos.", 400)
    if not _EMAIL_RE.match(email):
        return _bad("Correo electrónico inválido.", 400)
    if len(message) > 5000:
        return _bad("El mensaje es demasiado largo.", 400)

    cm = ContactMessage(
        name=name[:200],
        email=email[:200],
        subject=subject[:250] or None,
        message=message,
        locale=locale,
        ip_address=request.remote_addr,
    )
    db.session.add(cm)
    db.session.commit()

    try:
        send_contact_message_email(cm)
    except Exception:
        # Email failures must not break the public form.
        pass

    return _ok({"ok": True, "message": "Mensaje recibido."})


# ─── permit flow (step 1: pre-application) ───────────────────────────────


@api_bp.route("/public/permit/request-token", methods=["POST"], strict_slashes=False)
def public_permit_request_token():
    """
    Step 1 of the permit flow: the applicant shares their email and accepts
    the disclaimer. We register the lead so the commission can follow up
    even if the applicant never finishes step 2.

    The frontend expects `ok` and optionally `message`/`error`; this matches
    the existing `requestPermitToken()` contract in `src/lib/api.ts`.
    """
    body = request.get_json(silent=True) or {}

    email = (body.get("email") or "").strip().lower()
    if not email or not _EMAIL_RE.match(email):
        return _bad("Correo electrónico inválido.", 400)
    if not body.get("accept"):
        return _bad("Debes aceptar la declaración para continuar.", 400)

    try:
        captcha_a = int(body.get("captcha_a"))
        captcha_b = int(body.get("captcha_b"))
        captcha_answer = int(body.get("captcha_answer"))
    except (TypeError, ValueError):
        return _bad("Verificación de seguridad inválida.", 400)
    if captcha_a + captcha_b != captcha_answer:
        return _bad("Verificación de seguridad incorrecta.", 400)

    locale = (body.get("locale") or "es").lower()
    if locale not in SUPPORTED_LANGUAGES:
        locale = "es"

    code = _generate_permit_code()
    lead = PermitRequest(
        code=code,
        status="new",
        locale=locale,
        applicant_email=email,
        # Step 2 fields remain null until the applicant finishes the form.
    )
    db.session.add(lead)
    db.session.commit()

    try:
        send_permit_request_email(lead)
    except Exception:
        pass

    return _ok({
        "ok": True,
        "message": "Hemos registrado tu correo. Completá el formulario para finalizar la solicitud.",
        "code": code,
    })


@api_bp.route(
    "/public/permit/validate-token", methods=["GET"], strict_slashes=False
)
def public_permit_validate_token():
    """
    Reserved endpoint. The current frontend uses tokens but the public
    form flow in this backend is email-driven; we return a soft 200 so
    the contract is preserved if the frontend calls it.
    """
    return _ok({"valid": False, "reason": "no_token_required"})


# ─── permit flow (step 2: full application) ──────────────────────────────


@api_bp.route("/public/permit/application", methods=["POST"], strict_slashes=False)
def public_permit_application():
    """
    Step 2 of the permit flow: store the full filming application.

    The frontend sends the same fields it already collects. We associate
    the submission with the lead created in step 1 when the email matches,
    or we simply create a new record if no lead exists.
    """
    body = request.get_json(silent=True) or {}

    email = (body.get("contact_email") or body.get("applicant_email") or "").strip().lower()
    if not email or not _EMAIL_RE.match(email):
        return _bad("Correo electrónico de contacto inválido.", 400)

    project_title = (body.get("project_title") or "").strip()
    applicant_name = (body.get("applicant_name") or body.get("contact_name") or "").strip()
    production_type = (body.get("production_type") or "").strip()
    country = (body.get("country") or "").strip()
    contact_name = (body.get("contact_name") or applicant_name).strip()

    if not project_title:
        return _bad("El título del proyecto es obligatorio.", 400)
    if not applicant_name:
        return _bad("El nombre del responsable es obligatorio.", 400)
    if not contact_name:
        return _bad("La persona de contacto es obligatoria.", 400)
    if not country:
        return _bad("El país es obligatorio.", 400)
    if not production_type:
        return _bad("El tipo de producción es obligatorio.", 400)

    from ..models import PRODUCTION_TYPES
    if production_type not in PRODUCTION_TYPES:
        return _bad("Tipo de producción inválido.", 400)

    locale = (body.get("locale") or "es").lower()
    if locale not in SUPPORTED_LANGUAGES:
        locale = "es"

    def _to_date(value):
        if not value:
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return None

    def _to_int(value):
        if value in (None, ""):
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    # Try to find a lead with this email, otherwise create a new one.
    permit = (
        PermitRequest.query
        .filter_by(applicant_email=email, status="new")
        .order_by(PermitRequest.id.desc())
        .first()
    )
    if not permit:
        permit = PermitRequest(
            code=_generate_permit_code(),
            status="new",
            locale=locale,
            applicant_email=email,
        )
        db.session.add(permit)

    permit.applicant_name = applicant_name[:200]
    permit.company_name = (body.get("company_name") or "").strip()[:200] or None
    permit.country = country[:120]
    permit.production_type = production_type
    permit.project_title = project_title[:250]
    permit.project_description = (body.get("project_description") or "").strip() or None
    permit.shooting_start_date = _to_date(body.get("shooting_start_date"))
    permit.shooting_end_date = _to_date(body.get("shooting_end_date"))
    permit.shooting_days = _to_int(body.get("shooting_days"))
    permit.crew_size = _to_int(body.get("crew_size"))
    permit.requested_locations = (body.get("requested_locations") or "").strip() or None
    permit.public_space_required = bool(body.get("public_space_required"))
    permit.street_closure_required = bool(body.get("street_closure_required"))
    permit.traffic_support_required = bool(body.get("traffic_support_required"))
    permit.drones_required = bool(body.get("drones_required"))
    permit.municipal_buildings_required = bool(body.get("municipal_buildings_required"))
    permit.special_scenes = bool(body.get("special_scenes"))
    permit.technical_needs = (body.get("technical_needs") or "").strip() or None
    permit.external_links = (body.get("external_links") or "").strip() or None
    permit.contact_name = contact_name[:200]
    permit.contact_email = email[:200]
    permit.contact_phone = (body.get("contact_phone") or "").strip()[:80] or None
    permit.comments = (body.get("comments") or "").strip() or None
    permit.locale = locale
    # Move to in_review so admins know the application is complete.
    permit.status = "in_review"

    db.session.commit()

    try:
        send_permit_request_email(permit)
    except Exception:
        pass

    return _ok({
        "ok": True,
        "code": permit.code,
        "message": "Solicitud recibida. La film commission la revisará y te responderá por correo.",
    })
