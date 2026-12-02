"""
Administrative API for Lavalleja Filma.

All endpoints are mounted under `/api/admin/` and require:
  - a valid `Authorization: Bearer <jwt>` with claim `type: "access"`
  - admin or super_admin role

The endpoints follow the same helpers/style as the public API and the
sample-backend admin endpoints, adapted to the multilingual content model.
"""
from pathlib import Path
from datetime import datetime, timezone

from flask import request
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from sqlalchemy import or_
from werkzeug.utils import secure_filename

from . import api_bp
from ..extensions import db
from ..models import (
    SUPPORTED_LANGUAGES,
    User, ActivityLog,
    Page, PageTranslation, PageSection, PageSectionTranslation,
    LocationCategory, LocationCategoryTranslation,
    Location, LocationTranslation,
    ServiceCategory, ServiceCategoryTranslation,
    LocalService, LocalServiceTranslation,
    PermitRequest, PERMIT_STATUSES,
    ContactMessage,
    SiteSetting, SiteSettingTranslation,
)
from ..services import storage_service, StorageConfigurationError


# ─── shared helpers ───────────────────────────────────────────────────────


def _bad(msg: str, code: int = 400):
    return {"error": msg}, code


def _ok(data: dict, code: int = 200):
    return data, code


def _require_admin_full_token():
    """Reject 2fa_pending tokens and non-admin roles."""
    claims = get_jwt()
    if claims.get("type") == "2fa_pending":
        return _bad("Autenticación incompleta. Verifique su código 2FA.", 403)
    if claims.get("role") not in ("admin", "super_admin"):
        return _bad("Acceso denegado.", 403)
    return None


def _log(action, entity_type, entity_id=None, details=None):
    import json as _json
    detail_str = None
    if details or entity_id is not None:
        d = {"entity_type": entity_type}
        if entity_id is not None:
            d["entity_id"] = entity_id
        if details:
            d.update(details)
        detail_str = _json.dumps(d, ensure_ascii=False)
    db.session.add(ActivityLog(
        user_id=int(get_jwt_identity()), action=action,
        details=detail_str, ip_address=request.remote_addr,
    ))


def _normalize_media_folder(value: str | None) -> str:
    raw = (value or '').strip().strip('/').replace('\\', '/')
    if not raw:
        return 'general'
    clean_parts = [
        part for part in raw.split('/')
        if part not in ('', '.', '..')
    ]
    return '/'.join(clean_parts) or 'general'


# ─── Pages ────────────────────────────────────────────────────────────────


@api_bp.route("/admin/pages", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_pages():
    err = _require_admin_full_token()
    if err:
        return err
    pages = Page.query.order_by(Page.order, Page.id).all()
    return _ok({"pages": [p.to_dict() for p in pages]})


@api_bp.route("/admin/pages", methods=["POST"], strict_slashes=False)
@jwt_required()
def admin_create_page():
    err = _require_admin_full_token()
    if err:
        return err

    body = request.get_json(silent=True) or {}
    slug = (body.get("slug") or "").strip().lower()
    if not slug:
        return _bad("El slug es obligatorio.", 400)
    if Page.query.filter_by(slug=slug).first():
        return _bad("Ya existe una página con ese slug.", 409)

    page = Page(
        slug=slug,
        is_active=bool(body.get("is_active", True)),
        order=int(body.get("order") or 0),
    )
    db.session.add(page)
    db.session.flush()

    translations = body.get("translations") or []
    for tr in translations:
        lang = (tr.get("language") or "").lower()
        if lang not in SUPPORTED_LANGUAGES:
            continue
        db.session.add(PageTranslation(
            page_id=page.id,
            language=lang,
            title=(tr.get("title") or "").strip()[:200] or f"({lang})",
            summary=tr.get("summary"),
        ))

    sections = body.get("sections") or []
    for sec in sections:
        section = PageSection(
            page_id=page.id,
            section_key=(sec.get("section_key") or "").strip()[:80],
            image_url=(sec.get("image_url") or "").strip()[:500] or None,
            cta_url=(sec.get("cta_url") or "").strip()[:500] or None,
            cta_label=(sec.get("cta_label") or "").strip()[:80] or None,
            order=int(sec.get("order") or 0),
            is_active=bool(sec.get("is_active", True)),
        )
        db.session.add(section)
        db.session.flush()
        for tr in sec.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(PageSectionTranslation(
                section_id=section.id,
                language=lang,
                eyebrow=(tr.get("eyebrow") or "").strip()[:120] or None,
                title=(tr.get("title") or "").strip()[:200] or None,
                subtitle=(tr.get("subtitle") or "").strip()[:400] or None,
                body=tr.get("body"),
            ))

    _log("create_page", "page", page.id, {"slug": slug})
    db.session.commit()
    return _ok({"page": page.to_dict()}, 201)


@api_bp.route("/admin/pages/<int:page_id>", methods=["PUT"], strict_slashes=False)
@jwt_required()
def admin_update_page(page_id: int):
    err = _require_admin_full_token()
    if err:
        return err

    page = Page.query.get_or_404(page_id)
    body = request.get_json(silent=True) or {}

    if "is_active" in body:
        page.is_active = bool(body["is_active"])
    if "order" in body:
        page.order = int(body["order"] or 0)

    if "translations" in body:
        # Replace the translation set with what was sent.
        for tr in page.translations:
            db.session.delete(tr)
        db.session.flush()
        for tr in body.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(PageTranslation(
                page_id=page.id,
                language=lang,
                title=(tr.get("title") or "").strip()[:200] or f"({lang})",
                summary=tr.get("summary"),
            ))

    if "sections" in body:
        for sec in page.sections:
            db.session.delete(sec)
        db.session.flush()
        for sec in body.get("sections") or []:
            section = PageSection(
                page_id=page.id,
                section_key=(sec.get("section_key") or "").strip()[:80],
                image_url=(sec.get("image_url") or "").strip()[:500] or None,
                cta_url=(sec.get("cta_url") or "").strip()[:500] or None,
                cta_label=(sec.get("cta_label") or "").strip()[:80] or None,
                order=int(sec.get("order") or 0),
                is_active=bool(sec.get("is_active", True)),
            )
            db.session.add(section)
            db.session.flush()
            for tr in sec.get("translations") or []:
                lang = (tr.get("language") or "").lower()
                if lang not in SUPPORTED_LANGUAGES:
                    continue
                db.session.add(PageSectionTranslation(
                    section_id=section.id,
                    language=lang,
                    eyebrow=(tr.get("eyebrow") or "").strip()[:120] or None,
                    title=(tr.get("title") or "").strip()[:200] or None,
                    subtitle=(tr.get("subtitle") or "").strip()[:400] or None,
                    body=tr.get("body"),
                ))

    _log("update_page", "page", page.id)
    db.session.commit()
    return _ok({"page": page.to_dict()})


@api_bp.route("/admin/pages/<int:page_id>", methods=["DELETE"], strict_slashes=False)
@jwt_required()
def admin_delete_page(page_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    page = Page.query.get_or_404(page_id)
    slug = page.slug
    db.session.delete(page)
    _log("delete_page", "page", page_id, {"slug": slug})
    db.session.commit()
    return _ok({"message": f"Página «{slug}» eliminada."})


# ─── Location categories ──────────────────────────────────────────────────


@api_bp.route("/admin/location-categories", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_location_categories():
    err = _require_admin_full_token()
    if err:
        return err
    cats = LocationCategory.query.order_by(LocationCategory.order).all()
    return _ok({"categories": [c.to_dict() for c in cats]})


@api_bp.route("/admin/location-categories", methods=["POST"], strict_slashes=False)
@jwt_required()
def admin_create_location_category():
    err = _require_admin_full_token()
    if err:
        return err
    body = request.get_json(silent=True) or {}
    slug = (body.get("slug") or "").strip().lower()
    if not slug:
        return _bad("El slug es obligatorio.", 400)
    if LocationCategory.query.filter_by(slug=slug).first():
        return _bad("Ya existe una categoría con ese slug.", 409)

    cat = LocationCategory(
        slug=slug,
        order=int(body.get("order") or 0),
        is_active=bool(body.get("is_active", True)),
    )
    db.session.add(cat)
    db.session.flush()
    for tr in body.get("translations") or []:
        lang = (tr.get("language") or "").lower()
        if lang not in SUPPORTED_LANGUAGES:
            continue
        db.session.add(LocationCategoryTranslation(
            category_id=cat.id,
            language=lang,
            name=(tr.get("name") or "").strip()[:120],
        ))
    _log("create_location_category", "location_category", cat.id, {"slug": slug})
    db.session.commit()
    return _ok({"category": cat.to_dict()}, 201)


@api_bp.route(
    "/admin/location-categories/<int:cat_id>", methods=["PUT"], strict_slashes=False
)
@jwt_required()
def admin_update_location_category(cat_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    cat = LocationCategory.query.get_or_404(cat_id)
    body = request.get_json(silent=True) or {}
    if "is_active" in body:
        cat.is_active = bool(body["is_active"])
    if "order" in body:
        cat.order = int(body["order"] or 0)
    if "translations" in body:
        for tr in cat.translations:
            db.session.delete(tr)
        db.session.flush()
        for tr in body.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(LocationCategoryTranslation(
                category_id=cat.id,
                language=lang,
                name=(tr.get("name") or "").strip()[:120],
            ))
    _log("update_location_category", "location_category", cat.id)
    db.session.commit()
    return _ok({"category": cat.to_dict()})


@api_bp.route(
    "/admin/location-categories/<int:cat_id>", methods=["DELETE"], strict_slashes=False
)
@jwt_required()
def admin_delete_location_category(cat_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    cat = LocationCategory.query.get_or_404(cat_id)
    db.session.delete(cat)
    _log("delete_location_category", "location_category", cat_id)
    db.session.commit()
    return _ok({"message": "Categoría eliminada."})


# ─── Locations ────────────────────────────────────────────────────────────


@api_bp.route("/admin/locations", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_locations():
    err = _require_admin_full_token()
    if err:
        return err
    lang = (request.args.get("lang") or "es").lower()
    if lang not in SUPPORTED_LANGUAGES:
        lang = "es"
    items = Location.query.order_by(Location.order, Location.id).all()
    return _ok({"language": lang, "items": [l.to_dict(lang) for l in items]})


@api_bp.route("/admin/locations", methods=["POST"], strict_slashes=False)
@jwt_required()
def admin_create_location():
    err = _require_admin_full_token()
    if err:
        return err
    body = request.get_json(silent=True) or {}
    slug = (body.get("slug") or "").strip().lower()
    if not slug:
        return _bad("El slug es obligatorio.", 400)
    if Location.query.filter_by(slug=slug).first():
        return _bad("Ya existe una locación con ese slug.", 409)

    loc = Location(
        slug=slug,
        category_id=body.get("category_id"),
        locality=(body.get("locality") or "").strip()[:150] or None,
        image_url=(body.get("image_url") or "").strip()[:500] or None,
        best_light=(body.get("best_light") or "").strip()[:120] or None,
        is_active=bool(body.get("is_active", True)),
        order=int(body.get("order") or 0),
    )
    db.session.add(loc)
    db.session.flush()
    for tr in body.get("translations") or []:
        lang = (tr.get("language") or "").lower()
        if lang not in SUPPORTED_LANGUAGES:
            continue
        db.session.add(LocationTranslation(
            location_id=loc.id,
            language=lang,
            name=(tr.get("name") or "").strip()[:200] or f"({lang})",
            description=tr.get("description"),
            tags=(tr.get("tags") or "").strip()[:800] or None,
        ))
    _log("create_location", "location", loc.id, {"slug": slug})
    db.session.commit()
    return _ok({"location": loc.to_dict()}, 201)


@api_bp.route("/admin/locations/<int:loc_id>", methods=["PUT"], strict_slashes=False)
@jwt_required()
def admin_update_location(loc_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    loc = Location.query.get_or_404(loc_id)
    body = request.get_json(silent=True) or {}
    for field in ("category_id", "locality", "image_url", "best_light"):
        if field in body:
            setattr(loc, field, body[field] or None)
    if "is_active" in body:
        loc.is_active = bool(body["is_active"])
    if "order" in body:
        loc.order = int(body["order"] or 0)
    if "translations" in body:
        for tr in loc.translations:
            db.session.delete(tr)
        db.session.flush()
        for tr in body.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(LocationTranslation(
                location_id=loc.id,
                language=lang,
                name=(tr.get("name") or "").strip()[:200] or f"({lang})",
                description=tr.get("description"),
                tags=(tr.get("tags") or "").strip()[:800] or None,
            ))
    _log("update_location", "location", loc.id)
    db.session.commit()
    return _ok({"location": loc.to_dict()})


@api_bp.route(
    "/admin/locations/<int:loc_id>", methods=["DELETE"], strict_slashes=False
)
@jwt_required()
def admin_delete_location(loc_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    loc = Location.query.get_or_404(loc_id)
    db.session.delete(loc)
    _log("delete_location", "location", loc_id)
    db.session.commit()
    return _ok({"message": "Locación eliminada."})


# ─── Service categories ──────────────────────────────────────────────────


@api_bp.route("/admin/service-categories", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_service_categories():
    err = _require_admin_full_token()
    if err:
        return err
    cats = ServiceCategory.query.order_by(ServiceCategory.order).all()
    return _ok({"categories": [c.to_dict() for c in cats]})


@api_bp.route("/admin/service-categories", methods=["POST"], strict_slashes=False)
@jwt_required()
def admin_create_service_category():
    err = _require_admin_full_token()
    if err:
        return err
    body = request.get_json(silent=True) or {}
    slug = (body.get("slug") or "").strip().lower()
    if not slug:
        return _bad("El slug es obligatorio.", 400)
    if ServiceCategory.query.filter_by(slug=slug).first():
        return _bad("Ya existe una categoría con ese slug.", 409)

    cat = ServiceCategory(
        slug=slug,
        order=int(body.get("order") or 0),
        is_active=bool(body.get("is_active", True)),
    )
    db.session.add(cat)
    db.session.flush()
    for tr in body.get("translations") or []:
        lang = (tr.get("language") or "").lower()
        if lang not in SUPPORTED_LANGUAGES:
            continue
        db.session.add(ServiceCategoryTranslation(
            category_id=cat.id,
            language=lang,
            name=(tr.get("name") or "").strip()[:120],
        ))
    _log("create_service_category", "service_category", cat.id, {"slug": slug})
    db.session.commit()
    return _ok({"category": cat.to_dict()}, 201)


@api_bp.route(
    "/admin/service-categories/<int:cat_id>", methods=["PUT"], strict_slashes=False
)
@jwt_required()
def admin_update_service_category(cat_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    cat = ServiceCategory.query.get_or_404(cat_id)
    body = request.get_json(silent=True) or {}
    if "is_active" in body:
        cat.is_active = bool(body["is_active"])
    if "order" in body:
        cat.order = int(body["order"] or 0)
    if "translations" in body:
        for tr in cat.translations:
            db.session.delete(tr)
        db.session.flush()
        for tr in body.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(ServiceCategoryTranslation(
                category_id=cat.id,
                language=lang,
                name=(tr.get("name") or "").strip()[:120],
            ))
    _log("update_service_category", "service_category", cat.id)
    db.session.commit()
    return _ok({"category": cat.to_dict()})


@api_bp.route(
    "/admin/service-categories/<int:cat_id>", methods=["DELETE"], strict_slashes=False
)
@jwt_required()
def admin_delete_service_category(cat_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    cat = ServiceCategory.query.get_or_404(cat_id)
    db.session.delete(cat)
    _log("delete_service_category", "service_category", cat_id)
    db.session.commit()
    return _ok({"message": "Categoría eliminada."})


# ─── Local services ──────────────────────────────────────────────────────


@api_bp.route("/admin/services", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_services():
    err = _require_admin_full_token()
    if err:
        return err
    lang = (request.args.get("lang") or "es").lower()
    if lang not in SUPPORTED_LANGUAGES:
        lang = "es"
    items = LocalService.query.order_by(LocalService.order, LocalService.id).all()
    return _ok({"language": lang, "items": [s.to_dict(lang) for s in items]})


@api_bp.route("/admin/services", methods=["POST"], strict_slashes=False)
@jwt_required()
def admin_create_service():
    err = _require_admin_full_token()
    if err:
        return err
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    if not name:
        return _bad("El nombre es obligatorio.", 400)

    svc = LocalService(
        name=name[:200],
        category_id=body.get("category_id"),
        locality=(body.get("locality") or "").strip()[:150] or None,
        contact=(body.get("contact") or "").strip()[:200] or None,
        phone=(body.get("phone") or "").strip()[:80] or None,
        email=(body.get("email") or "").strip()[:200] or None,
        website=(body.get("website") or "").strip()[:500] or None,
        tags=(body.get("tags") or "").strip()[:500] or None,
        verified=bool(body.get("verified", False)),
        is_active=bool(body.get("is_active", True)),
        order=int(body.get("order") or 0),
    )
    db.session.add(svc)
    db.session.flush()
    for tr in body.get("translations") or []:
        lang = (tr.get("language") or "").lower()
        if lang not in SUPPORTED_LANGUAGES:
            continue
        db.session.add(LocalServiceTranslation(
            service_id=svc.id,
            language=lang,
            description=tr.get("description"),
        ))
    _log("create_service", "local_service", svc.id, {"name": name})
    db.session.commit()
    return _ok({"service": svc.to_dict()}, 201)


@api_bp.route("/admin/services/<int:svc_id>", methods=["PUT"], strict_slashes=False)
@jwt_required()
def admin_update_service(svc_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    svc = LocalService.query.get_or_404(svc_id)
    body = request.get_json(silent=True) or {}
    for field in (
        "category_id", "locality", "contact", "phone",
        "email", "website", "tags",
    ):
        if field in body:
            value = body[field]
            if isinstance(value, str):
                value = value.strip()
            setattr(svc, field, value or None)
    if "name" in body:
        name = (body["name"] or "").strip()
        if not name:
            return _bad("El nombre es obligatorio.", 400)
        svc.name = name[:200]
    if "verified" in body:
        svc.verified = bool(body["verified"])
    if "is_active" in body:
        svc.is_active = bool(body["is_active"])
    if "order" in body:
        svc.order = int(body["order"] or 0)
    if "translations" in body:
        for tr in svc.translations:
            db.session.delete(tr)
        db.session.flush()
        for tr in body.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(LocalServiceTranslation(
                service_id=svc.id,
                language=lang,
                description=tr.get("description"),
            ))
    _log("update_service", "local_service", svc.id)
    db.session.commit()
    return _ok({"service": svc.to_dict()})


@api_bp.route("/admin/services/<int:svc_id>", methods=["DELETE"], strict_slashes=False)
@jwt_required()
def admin_delete_service(svc_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    svc = LocalService.query.get_or_404(svc_id)
    db.session.delete(svc)
    _log("delete_service", "local_service", svc_id)
    db.session.commit()
    return _ok({"message": "Servicio eliminado."})


# ─── Site settings ──────────────────────────────────────────────────────


@api_bp.route("/admin/settings", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_settings():
    err = _require_admin_full_token()
    if err:
        return err
    items = SiteSetting.query.order_by(SiteSetting.order, SiteSetting.id).all()
    return _ok({"settings": [s.to_dict() for s in items]})


@api_bp.route("/admin/settings", methods=["POST"], strict_slashes=False)
@jwt_required()
def admin_create_setting():
    err = _require_admin_full_token()
    if err:
        return err
    body = request.get_json(silent=True) or {}
    key = (body.get("key") or "").strip().lower()
    if not key:
        return _bad("La clave es obligatoria.", 400)
    if SiteSetting.query.filter_by(key=key).first():
        return _bad("Ya existe una configuración con esa clave.", 409)

    setting = SiteSetting(
        key=key,
        value=(body.get("value") or "").strip()[:500] or None,
        order=int(body.get("order") or 0),
        is_active=bool(body.get("is_active", True)),
    )
    db.session.add(setting)
    db.session.flush()
    for tr in body.get("translations") or []:
        lang = (tr.get("language") or "").lower()
        if lang not in SUPPORTED_LANGUAGES:
            continue
        db.session.add(SiteSettingTranslation(
            setting_id=setting.id,
            language=lang,
            text=tr.get("text"),
        ))
    _log("create_setting", "site_setting", setting.id, {"key": key})
    db.session.commit()
    return _ok({"setting": setting.to_dict()}, 201)


@api_bp.route("/admin/settings/<int:setting_id>", methods=["PUT"], strict_slashes=False)
@jwt_required()
def admin_update_setting(setting_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    setting = SiteSetting.query.get_or_404(setting_id)
    body = request.get_json(silent=True) or {}
    if "value" in body:
        setting.value = (body["value"] or "").strip()[:500] or None
    if "is_active" in body:
        setting.is_active = bool(body["is_active"])
    if "order" in body:
        setting.order = int(body["order"] or 0)
    if "translations" in body:
        for tr in setting.translations:
            db.session.delete(tr)
        db.session.flush()
        for tr in body.get("translations") or []:
            lang = (tr.get("language") or "").lower()
            if lang not in SUPPORTED_LANGUAGES:
                continue
            db.session.add(SiteSettingTranslation(
                setting_id=setting.id,
                language=lang,
                text=tr.get("text"),
            ))
    _log("update_setting", "site_setting", setting.id)
    db.session.commit()
    return _ok({"setting": setting.to_dict()})


@api_bp.route(
    "/admin/settings/<int:setting_id>", methods=["DELETE"], strict_slashes=False
)
@jwt_required()
def admin_delete_setting(setting_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    setting = SiteSetting.query.get_or_404(setting_id)
    db.session.delete(setting)
    _log("delete_setting", "site_setting", setting_id)
    db.session.commit()
    return _ok({"message": "Configuración eliminada."})


@api_bp.route('/admin/media/upload', methods=['POST'], strict_slashes=False)
@jwt_required()
def admin_media_upload():
    err = _require_admin_full_token()
    if err:
        return err

    uploaded_file = request.files.get('file')
    if not uploaded_file or not uploaded_file.filename:
        return _bad('Debes adjuntar un archivo.', 400)

    filename = secure_filename(uploaded_file.filename)
    if not filename:
        return _bad('Nombre de archivo inválido.', 400)

    folder = _normalize_media_folder(request.form.get('folder'))
    stem = Path(filename).stem[:80] or 'archivo'
    suffix = Path(filename).suffix[:20].lower()
    timestamp = datetime.now(timezone.utc).strftime('%Y/%m/%d/%H%M%S')
    object_name = f"{folder}/{timestamp}-{stem}{suffix}"

    try:
        media = storage_service.upload_file(
            uploaded_file.stream,
            object_name=object_name,
            content_type=uploaded_file.mimetype or 'application/octet-stream',
            size=uploaded_file.content_length,
        )
    except StorageConfigurationError as exc:
        return _bad(str(exc), 500)
    except Exception as exc:
        return _bad(f'No se pudo subir el archivo: {exc}', 502)

    _log('upload_media', 'media_asset', details={
        'object_name': media['object_name'],
        'bucket': media['bucket'],
        'folder': folder,
        'filename': filename,
    })
    db.session.commit()
    return _ok({'media': media}, 201)


# ─── Permit requests ─────────────────────────────────────────────────────


@api_bp.route("/admin/permit-requests", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_permit_requests():
    err = _require_admin_full_token()
    if err:
        return err

    status = (request.args.get("status") or "").strip()
    search = (request.args.get("search") or "").strip()
    page = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", 25, type=int)))

    q = PermitRequest.query
    if status and status in PERMIT_STATUSES:
        q = q.filter_by(status=status)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(
            PermitRequest.code.ilike(like),
            PermitRequest.applicant_email.ilike(like),
            PermitRequest.applicant_name.ilike(like),
            PermitRequest.project_title.ilike(like),
            PermitRequest.company_name.ilike(like),
        ))
    q = q.order_by(PermitRequest.created_at.desc())
    pagination = q.paginate(page=page, per_page=per_page, error_out=False)
    return _ok({
        "items": [p.to_dict() for p in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "pages": pagination.pages,
    })


@api_bp.route(
    "/admin/permit-requests/<int:permit_id>", methods=["GET"], strict_slashes=False
)
@jwt_required()
def admin_get_permit_request(permit_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    permit = PermitRequest.query.get_or_404(permit_id)
    return _ok({"permit": permit.to_dict()})


@api_bp.route(
    "/admin/permit-requests/<int:permit_id>/status", methods=["PATCH"],
    strict_slashes=False,
)
@jwt_required()
def admin_update_permit_status(permit_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    permit = PermitRequest.query.get_or_404(permit_id)
    body = request.get_json(silent=True) or {}
    new_status = (body.get("status") or "").strip()
    if new_status not in PERMIT_STATUSES:
        return _bad("Estado inválido.", 400)
    permit.status = new_status
    if "admin_notes" in body:
        permit.admin_notes = (body["admin_notes"] or "").strip() or None
    permit.reviewed_by_id = int(get_jwt_identity())
    permit.reviewed_at = datetime.now(timezone.utc)
    _log("update_permit_status", "permit_request", permit.id, {"status": new_status})
    db.session.commit()
    return _ok({"permit": permit.to_dict()})


@api_bp.route(
    "/admin/permit-requests/<int:permit_id>", methods=["DELETE"],
    strict_slashes=False,
)
@jwt_required()
def admin_delete_permit_request(permit_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    permit = PermitRequest.query.get_or_404(permit_id)
    code = permit.code
    db.session.delete(permit)
    _log("delete_permit_request", "permit_request", permit_id, {"code": code})
    db.session.commit()
    return _ok({"message": f"Solicitud «{code}» eliminada."})


# ─── Contact messages ─────────────────────────────────────────────────────


@api_bp.route("/admin/contact-messages", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_list_contact_messages():
    err = _require_admin_full_token()
    if err:
        return err
    page = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", 25, type=int)))
    pagination = (
        ContactMessage.query
        .order_by(ContactMessage.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )
    return _ok({
        "items": [m.to_dict() for m in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "pages": pagination.pages,
    })


@api_bp.route(
    "/admin/contact-messages/<int:message_id>/read", methods=["PATCH"],
    strict_slashes=False,
)
@jwt_required()
def admin_mark_contact_message_read(message_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    message = ContactMessage.query.get_or_404(message_id)
    message.is_read = True
    _log("mark_contact_read", "contact_message", message_id)
    db.session.commit()
    return _ok({"message": message.to_dict()})


@api_bp.route(
    "/admin/contact-messages/<int:message_id>", methods=["DELETE"],
    strict_slashes=False,
)
@jwt_required()
def admin_delete_contact_message(message_id: int):
    err = _require_admin_full_token()
    if err:
        return err
    message = ContactMessage.query.get_or_404(message_id)
    db.session.delete(message)
    _log("delete_contact_message", "contact_message", message_id)
    db.session.commit()
    return _ok({"message": "Mensaje eliminado."})


# ─── Admin dashboard summary ────────────────────────────────────────────


@api_bp.route("/admin/dashboard", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_dashboard():
    err = _require_admin_full_token()
    if err:
        return err
    from datetime import datetime, timezone
    return _ok({
        "totals": {
            "users": User.query.filter_by(is_active=True).count(),
            "pages": Page.query.filter_by(is_active=True).count(),
            "locations": Location.query.filter_by(is_active=True).count(),
            "location_categories": LocationCategory.query.filter_by(is_active=True).count(),
            "services": LocalService.query.filter_by(is_active=True).count(),
            "service_categories": ServiceCategory.query.filter_by(is_active=True).count(),
            "permit_requests": PermitRequest.query.count(),
            "permit_requests_new": PermitRequest.query.filter_by(status="new").count(),
            "contact_messages": ContactMessage.query.count(),
            "unread_contact_messages": ContactMessage.query.filter_by(is_read=False).count(),
        },
        "permit_status_breakdown": {
            s: PermitRequest.query.filter_by(status=s).count()
            for s in PERMIT_STATUSES
        },
        "recent_permit_requests": [
            p.to_dict() for p in PermitRequest.query
            .order_by(PermitRequest.created_at.desc()).limit(5).all()
        ],
        "recent_activity": [
            a.to_dict() for a in ActivityLog.query
            .order_by(ActivityLog.timestamp.desc()).limit(15).all()
        ],
        "now": datetime.now(timezone.utc).isoformat(),
    })


# ─── Activity log (super_admin only) ────────────────────────────────────


@api_bp.route("/admin/logs", methods=["GET"], strict_slashes=False)
@jwt_required()
def admin_logs():
    err = _require_admin_full_token()
    if err:
        return err
    claims = get_jwt()
    if claims.get("role") != "super_admin":
        return _bad("Acceso denegado.", 403)

    page = max(1, request.args.get("page", 1, type=int))
    per_page = min(200, max(1, request.args.get("per_page", 50, type=int)))
    action_filter = (request.args.get("action") or "").strip()
    user_filter = (request.args.get("user_id") or "").strip()

    q = ActivityLog.query
    if action_filter:
        q = q.filter(ActivityLog.action.ilike(f"%{action_filter}%"))
    if user_filter.isdigit():
        q = q.filter(ActivityLog.user_id == int(user_filter))
    pagination = q.order_by(ActivityLog.timestamp.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return _ok({
        "items": [l.to_dict() for l in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "pages": pagination.pages,
    })
