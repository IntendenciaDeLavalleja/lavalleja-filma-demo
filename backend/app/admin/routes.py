"""
Lavalleja Filma – Flask HTML Admin Panel
Routes at /admin/...

Pattern inherited from sample-backend:
  GET/POST /admin/login    – email + password + math captcha → sends 2FA code
  GET/POST /admin/2fa      – verify 6-digit code → Flask-Login session
  GET      /admin/logout   – clear session

Protected routes (login_required + admin/super_admin role):
  GET      /admin/              → /admin/dashboard
  GET      /admin/dashboard     – KPI cards + recent activity
  GET      /admin/permits       – list of permit requests (read-only link)
  GET      /admin/logs          – activity log (super_admin only)
"""
import random
from datetime import datetime, timezone
from functools import wraps

from flask import (
    render_template,
    redirect,
    url_for,
    request,
    flash,
    session,
    current_app,
    abort,
)
from flask_login import login_user, logout_user, login_required, current_user

from . import admin_bp
from .helpers import (
    validate_slug,
    validate_section_key,
    validate_language,
    validate_url,
    get_form_translations,
    save_translations,
    handle_integrity_error,
    get_order_value,
    get_boolean_value,
)
from ..extensions import db
from ..models import User, TwoFactorCode, ActivityLog
from ..services.email_service import send_2fa_email

# ─── helpers ────────────────────────────────────────────────────────────────


def _require_admin_role(f):
    """Decorator: allow only admin and super_admin users."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def _require_super_admin(f):
    """Decorator: allow only super_admin users."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_super_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def _log_admin(action: str, details: str | None = None):
    log = ActivityLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        username=current_user.name if current_user.is_authenticated else "SISTEMA",
        action=f"admin:{action}",
        details=details,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string,
    )
    db.session.add(log)


# ─── login ──────────────────────────────────────────────────────────────────


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for("admin.dashboard"))

    # Generate fresh math captcha on every GET
    if request.method == "GET" or "captcha_answer" not in session:
        a, b = random.randint(1, 20), random.randint(1, 20)
        session["captcha_answer"] = a + b
        session["captcha_question"] = f"{a} + {b} = ?"

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        captcha_raw = request.form.get("captcha") or ""

        # Validate captcha first (before DB hit)
        try:
            captcha_int = int(captcha_raw)
        except (TypeError, ValueError):
            captcha_int = -1
        if captcha_int != session.get("captcha_answer"):
            flash("Verificación de seguridad incorrecta.", "error")
            a, b = random.randint(1, 20), random.randint(1, 20)
            session["captcha_answer"] = a + b
            session["captcha_question"] = f"{a} + {b} = ?"
            return render_template(
                "admin/login.html",
                captcha_question=session["captcha_question"],
                email=email,
            )

        user: User | None = User.query.filter_by(
            email=email, is_active=True
        ).first()

        if not user or not user.check_password(password):
            flash("Credenciales incorrectas.", "error")
            a, b = random.randint(1, 20), random.randint(1, 20)
            session["captcha_answer"] = a + b
            session["captcha_question"] = f"{a} + {b} = ?"
            return render_template(
                "admin/login.html",
                captcha_question=session["captcha_question"],
                email=email,
            )

        if not user.is_admin:
            flash("No tienes permisos de administrador.", "error")
            a, b = random.randint(1, 20), random.randint(1, 20)
            session["captcha_answer"] = a + b
            session["captcha_question"] = f"{a} + {b} = ?"
            return render_template(
                "admin/login.html",
                captcha_question=session["captcha_question"],
                email=email,
            )

        # Invalidate old pending codes, generate new
        TwoFactorCode.query.filter_by(user_id=user.id).filter(
            TwoFactorCode.consumed_at.is_(None)
        ).delete(synchronize_session=False)
        code_entry = TwoFactorCode.generate(user)
        db.session.commit()

        try:
            send_2fa_email(
                user.email, user.name, code_entry.code,
                current_app._get_current_object(),
            )
        except Exception as exc:
            current_app.logger.error(f"Admin 2FA email error for {user.email}: {exc}")

        session["admin_pending_user_id"] = user.id
        session.pop("captcha_answer", None)
        session.pop("captcha_question", None)
        return redirect(url_for("admin.verify_2fa"))

    return render_template(
        "admin/login.html",
        captcha_question=session.get("captcha_question", "? + ? = ?"),
        email="",
    )


# ─── 2FA verification ───────────────────────────────────────────────────────


@admin_bp.route("/2fa", methods=["GET", "POST"])
def verify_2fa():
    pending_id = session.get("admin_pending_user_id")
    if not pending_id:
        return redirect(url_for("admin.login"))

    if request.method == "POST":
        submitted = (request.form.get("code") or "").strip()
        code_entry: TwoFactorCode | None = (
            TwoFactorCode.query
            .filter_by(user_id=pending_id)
            .filter(TwoFactorCode.consumed_at.is_(None))
            .order_by(TwoFactorCode.id.desc())
            .first()
        )
        if not code_entry or not code_entry.is_valid(submitted):
            flash("Código inválido o expirado.", "error")
            return render_template("admin/verify_2fa.html")

        code_entry.used = True
        user: User = User.query.get(pending_id)
        user.last_login = datetime.now(timezone.utc)

        login_user(user, remember=False)
        session.pop("admin_pending_user_id", None)

        _log_admin("login_success")
        db.session.commit()

        return redirect(url_for("admin.dashboard"))

    return render_template("admin/verify_2fa.html")


# ─── logout ─────────────────────────────────────────────────────────────────


@admin_bp.route("/logout")
@login_required
def logout():
    _log_admin("logout")
    db.session.commit()
    logout_user()
    flash("Sesión cerrada.", "success")
    return redirect(url_for("admin.login"))


# ─── dashboard ──────────────────────────────────────────────────────────────


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@login_required
@_require_admin_role
def dashboard():
    from ..models import (
        Page, Location, LocationCategory, LocalService, ServiceCategory,
        PermitRequest, ContactMessage, SiteSetting,
    )
    totals = {
        'users': User.query.filter_by(is_active=True).count(),
        'pages': Page.query.filter_by(is_active=True).count(),
        'locations': Location.query.filter_by(is_active=True).count(),
        'locations_published': Location.query.filter_by(is_published=True).count(),
        'location_categories': LocationCategory.query.filter_by(is_active=True).count(),
        'services': LocalService.query.filter_by(is_active=True).count(),
        'services_verified': LocalService.query.filter_by(verified=True).count(),
        'service_categories': ServiceCategory.query.filter_by(is_active=True).count(),
        'permit_requests': PermitRequest.query.count(),
        'permit_requests_new': PermitRequest.query.filter_by(status="new").count(),
        'permit_requests_in_review': PermitRequest.query.filter_by(status="in_review").count(),
        'contact_messages': ContactMessage.query.count(),
        'unread_contact_messages': ContactMessage.query.filter_by(is_read=False).count(),
        'site_settings': SiteSetting.query.filter_by(is_active=True).count(),
    }
    recent_permits = (
        PermitRequest.query
        .order_by(PermitRequest.created_at.desc())
        .limit(10)
        .all()
    )
    recent_messages = (
        ContactMessage.query
        .filter_by(is_read=False)
        .order_by(ContactMessage.created_at.desc())
        .limit(5)
        .all()
    )
    recent_logs = (
        ActivityLog.query
        .order_by(ActivityLog.timestamp.desc())
        .limit(15)
        .all()
    )
    return render_template(
        "admin/dashboard.html",
        totals=totals,
        recent_permits=recent_permits,
        recent_messages=recent_messages,
        recent_logs=recent_logs,
    )


# ─── permit requests (read-only list / status) ──────────────────────────────


@admin_bp.route("/permits")
@login_required
@_require_admin_role
def permits():
    from ..models import PermitRequest, PERMIT_STATUSES
    status = (request.args.get("status") or "").strip()
    q = PermitRequest.query
    if status and status in PERMIT_STATUSES:
        q = q.filter_by(status=status)
    items = q.order_by(PermitRequest.created_at.desc()).limit(100).all()
    return render_template(
        "admin/permits.html",
        items=items,
        statuses=PERMIT_STATUSES,
        status_filter=status,
    )


# ─── users list (read-only) ────────────────────────────────────────────────


@admin_bp.route("/users")
@login_required
@_require_admin_role
def users():
    page = request.args.get("page", 1, type=int)
    per_page = 20
    pagination = (
        User.query
        .order_by(User.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )
    return render_template(
        "admin/users.html",
        users=pagination.items,
        pagination=pagination,
    )


# ─── logs (super_admin only) ───────────────────────────────────────────────


@admin_bp.route("/logs")
@login_required
@_require_super_admin
def logs():
    page = request.args.get("page", 1, type=int)
    per_page = 50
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
    all_users = User.query.order_by(User.name).all()
    return render_template(
        "admin/logs.html",
        logs=pagination.items,
        pagination=pagination,
        action_filter=action_filter,
        user_filter=user_filter,
        all_users=all_users,
    )


# ─── pages ───────────────────────────────────────────────────────────────────


@admin_bp.route("/pages")
@login_required
@_require_admin_role
def pages():
    from ..models import Page
    items = Page.query.order_by(Page.order, Page.slug).all()
    return render_template("admin/pages.html", items=items)


@admin_bp.route("/pages/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def page_new():
    from ..models import Page, PageTranslation, SUPPORTED_LANGUAGES
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido. Usá solo minúsculas, números y guiones.", "error")
            return render_template(
                "admin/page_form.html",
                page=None,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        page = Page(
            slug=slug,
            is_active=get_boolean_value(request.form.get("is_active")),
            order=get_order_value(request.form.get("order")),
        )
        db.session.add(page)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(page, PageTranslation, translations, "page_id")
            db.session.commit()
            _log_admin("page_create", f"slug={slug}")
            db.session.commit()
            flash("Página creada correctamente.", "success")
            return redirect(url_for("admin.pages"))
        except Exception as exc:
            if handle_integrity_error(exc, "página"):
                return render_template(
                    "admin/page_form.html",
                    page=None,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/page_form.html",
        page=None,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/pages/<int:page_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def page_edit(page_id: int):
    from ..models import Page, PageTranslation, SUPPORTED_LANGUAGES
    
    page = Page.query.get_or_404(page_id)
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/page_form.html",
                page=page,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        page.slug = slug
        page.is_active = get_boolean_value(request.form.get("is_active"))
        page.order = get_order_value(request.form.get("order"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(page, PageTranslation, translations, "page_id")
            db.session.commit()
            _log_admin("page_update", f"slug={slug}")
            db.session.commit()
            flash("Página actualizada correctamente.", "success")
            return redirect(url_for("admin.pages"))
        except Exception as exc:
            if handle_integrity_error(exc, "página"):
                return render_template(
                    "admin/page_form.html",
                    page=page,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/page_form.html",
        page=page,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/pages/<int:page_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def page_delete(page_id: int):
    from ..models import Page
    
    page = Page.query.get_or_404(page_id)
    slug = page.slug
    
    if page.sections:
        flash("No se puede eliminar: la página tiene secciones asociadas.", "error")
        return redirect(url_for("admin.pages"))
    
    db.session.delete(page)
    _log_admin("page_delete", f"slug={slug}")
    db.session.commit()
    flash("Página eliminada.", "success")
    return redirect(url_for("admin.pages"))


@admin_bp.route("/pages/<int:page_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def page_toggle_active(page_id: int):
    from ..models import Page
    
    page = Page.query.get_or_404(page_id)
    page.is_active = not page.is_active
    _log_admin("page_toggle_active", f"slug={page.slug} active={page.is_active}")
    db.session.commit()
    flash(f"Página {'activada' if page.is_active else 'desactivada'}.", "success")
    return redirect(url_for("admin.pages"))


# ─── page sections ───────────────────────────────────────────────────────────


@admin_bp.route("/page-sections")
@login_required
@_require_admin_role
def page_sections():
    from ..models import PageSection, Page
    
    page_filter = request.args.get("page_id", type=int)
    q = PageSection.query
    if page_filter:
        q = q.filter_by(page_id=page_filter)
    
    items = q.order_by(PageSection.page_id, PageSection.order).all()
    pages = Page.query.order_by(Page.slug).all()
    
    return render_template(
        "admin/page_sections.html",
        items=items,
        pages=pages,
        page_filter=page_filter,
    )


@admin_bp.route("/page-sections/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def page_section_new():
    from ..models import PageSection, PageSectionTranslation, Page, SUPPORTED_LANGUAGES
    
    pages = Page.query.order_by(Page.slug).all()
    
    if request.method == "POST":
        page_id = request.form.get("page_id", type=int)
        if not page_id:
            flash("Seleccioná una página.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=None,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        is_valid, section_key = validate_section_key(request.form.get("section_key", ""))
        if not is_valid:
            flash("Section key inválida. Usá solo minúsculas, números, guiones o guiones bajos.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=None,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        image_url = request.form.get("image_url", "").strip()
        if image_url and not validate_url(image_url):
            flash("URL de imagen inválida.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=None,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        cta_url = request.form.get("cta_url", "").strip()
        if cta_url and not validate_url(cta_url):
            flash("URL de CTA inválida.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=None,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        section = PageSection(
            page_id=page_id,
            section_key=section_key,
            image_url=image_url or None,
            cta_url=cta_url or None,
            cta_label=request.form.get("cta_label", "").strip() or None,
            order=get_order_value(request.form.get("order")),
            is_active=get_boolean_value(request.form.get("is_active")),
        )
        db.session.add(section)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(section, PageSectionTranslation, translations, "section_id")
            db.session.commit()
            _log_admin("page_section_create", f"key={section_key}")
            db.session.commit()
            flash("Sección creada correctamente.", "success")
            return redirect(url_for("admin.page_sections"))
        except Exception as exc:
            if handle_integrity_error(exc, "sección"):
                return render_template(
                    "admin/page_section_form.html",
                    section=None,
                    pages=pages,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/page_section_form.html",
        section=None,
        pages=pages,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/page-sections/<int:section_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def page_section_edit(section_id: int):
    from ..models import PageSection, PageSectionTranslation, Page, SUPPORTED_LANGUAGES
    
    section = PageSection.query.get_or_404(section_id)
    pages = Page.query.order_by(Page.slug).all()
    
    if request.method == "POST":
        page_id = request.form.get("page_id", type=int)
        if not page_id:
            flash("Seleccioná una página.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=section,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        is_valid, section_key = validate_section_key(request.form.get("section_key", ""))
        if not is_valid:
            flash("Section key inválida.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=section,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        image_url = request.form.get("image_url", "").strip()
        if image_url and not validate_url(image_url):
            flash("URL de imagen inválida.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=section,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        cta_url = request.form.get("cta_url", "").strip()
        if cta_url and not validate_url(cta_url):
            flash("URL de CTA inválida.", "error")
            return render_template(
                "admin/page_section_form.html",
                section=section,
                pages=pages,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        section.page_id = page_id
        section.section_key = section_key
        section.image_url = image_url or None
        section.cta_url = cta_url or None
        section.cta_label = request.form.get("cta_label", "").strip() or None
        section.order = get_order_value(request.form.get("order"))
        section.is_active = get_boolean_value(request.form.get("is_active"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(section, PageSectionTranslation, translations, "section_id")
            db.session.commit()
            _log_admin("page_section_update", f"key={section_key}")
            db.session.commit()
            flash("Sección actualizada correctamente.", "success")
            return redirect(url_for("admin.page_sections"))
        except Exception as exc:
            if handle_integrity_error(exc, "sección"):
                return render_template(
                    "admin/page_section_form.html",
                    section=section,
                    pages=pages,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/page_section_form.html",
        section=section,
        pages=pages,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/page-sections/<int:section_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def page_section_delete(section_id: int):
    from ..models import PageSection
    
    section = PageSection.query.get_or_404(section_id)
    key = section.section_key
    
    db.session.delete(section)
    _log_admin("page_section_delete", f"key={key}")
    db.session.commit()
    flash("Sección eliminada.", "success")
    return redirect(url_for("admin.page_sections"))


@admin_bp.route("/page-sections/<int:section_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def page_section_toggle_active(section_id: int):
    from ..models import PageSection
    
    section = PageSection.query.get_or_404(section_id)
    section.is_active = not section.is_active
    _log_admin("page_section_toggle_active", f"key={section.section_key} active={section.is_active}")
    db.session.commit()
    flash(f"Sección {'activada' if section.is_active else 'desactivada'}.", "success")
    return redirect(url_for("admin.page_sections"))


# ─── location categories ─────────────────────────────────────────────────────


@admin_bp.route("/location-categories")
@login_required
@_require_admin_role
def location_categories():
    from ..models import LocationCategory
    items = LocationCategory.query.order_by(LocationCategory.order, LocationCategory.slug).all()
    return render_template("admin/location_categories.html", items=items)


@admin_bp.route("/location-categories/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def location_category_new():
    from ..models import LocationCategory, LocationCategoryTranslation, SUPPORTED_LANGUAGES
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/location_category_form.html",
                category=None,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        category = LocationCategory(
            slug=slug,
            order=get_order_value(request.form.get("order")),
            is_active=get_boolean_value(request.form.get("is_active")),
        )
        db.session.add(category)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(category, LocationCategoryTranslation, translations, "category_id")
            db.session.commit()
            _log_admin("location_category_create", f"slug={slug}")
            db.session.commit()
            flash("Categoría creada correctamente.", "success")
            return redirect(url_for("admin.location_categories"))
        except Exception as exc:
            if handle_integrity_error(exc, "categoría"):
                return render_template(
                    "admin/location_category_form.html",
                    category=None,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/location_category_form.html",
        category=None,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/location-categories/<int:category_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def location_category_edit(category_id: int):
    from ..models import LocationCategory, LocationCategoryTranslation, SUPPORTED_LANGUAGES
    
    category = LocationCategory.query.get_or_404(category_id)
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/location_category_form.html",
                category=category,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        category.slug = slug
        category.order = get_order_value(request.form.get("order"))
        category.is_active = get_boolean_value(request.form.get("is_active"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(category, LocationCategoryTranslation, translations, "category_id")
            db.session.commit()
            _log_admin("location_category_update", f"slug={slug}")
            db.session.commit()
            flash("Categoría actualizada correctamente.", "success")
            return redirect(url_for("admin.location_categories"))
        except Exception as exc:
            if handle_integrity_error(exc, "categoría"):
                return render_template(
                    "admin/location_category_form.html",
                    category=category,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/location_category_form.html",
        category=category,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/location-categories/<int:category_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def location_category_delete(category_id: int):
    from ..models import LocationCategory
    
    category = LocationCategory.query.get_or_404(category_id)
    slug = category.slug
    
    if category.locations:
        flash("No se puede eliminar: la categoría tiene locaciones asociadas.", "error")
        return redirect(url_for("admin.location_categories"))
    
    db.session.delete(category)
    _log_admin("location_category_delete", f"slug={slug}")
    db.session.commit()
    flash("Categoría eliminada.", "success")
    return redirect(url_for("admin.location_categories"))


@admin_bp.route("/location-categories/<int:category_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def location_category_toggle_active(category_id: int):
    from ..models import LocationCategory
    
    category = LocationCategory.query.get_or_404(category_id)
    category.is_active = not category.is_active
    _log_admin("location_category_toggle_active", f"slug={category.slug} active={category.is_active}")
    db.session.commit()
    flash(f"Categoría {'activada' if category.is_active else 'desactivada'}.", "success")
    return redirect(url_for("admin.location_categories"))


# ─── locations ───────────────────────────────────────────────────────────────


@admin_bp.route("/locations")
@login_required
@_require_admin_role
def locations():
    from ..models import Location, LocationCategory
    
    category_filter = request.args.get("category_id", type=int)
    published_filter = request.args.get("published")
    active_filter = request.args.get("active")
    search = (request.args.get("search") or "").strip()
    
    q = Location.query
    if category_filter:
        q = q.filter_by(category_id=category_filter)
    if published_filter == "yes":
        q = q.filter_by(is_published=True)
    elif published_filter == "no":
        q = q.filter_by(is_published=False)
    if active_filter == "yes":
        q = q.filter_by(is_active=True)
    elif active_filter == "no":
        q = q.filter_by(is_active=False)
    if search:
        q = q.filter(
            db.or_(
                Location.slug.ilike(f"%{search}%"),
                Location.locality.ilike(f"%{search}%"),
            )
        )
    
    items = q.order_by(Location.order, Location.slug).limit(200).all()
    categories = LocationCategory.query.order_by(LocationCategory.slug).all()
    
    return render_template(
        "admin/locations.html",
        items=items,
        categories=categories,
        category_filter=category_filter,
        published_filter=published_filter,
        active_filter=active_filter,
        search=search,
    )


@admin_bp.route("/locations/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def location_new():
    from ..models import Location, LocationTranslation, LocationCategory, SUPPORTED_LANGUAGES
    
    categories = LocationCategory.query.order_by(LocationCategory.slug).all()
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/location_form.html",
                location=None,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        image_url = request.form.get("image_url", "").strip()
        if image_url and not validate_url(image_url):
            flash("URL de imagen inválida.", "error")
            return render_template(
                "admin/location_form.html",
                location=None,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        source_url = request.form.get("source_url", "").strip()
        if source_url and not validate_url(source_url):
            flash("URL de fuente inválida.", "error")
            return render_template(
                "admin/location_form.html",
                location=None,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        location = Location(
            slug=slug,
            category_id=request.form.get("category_id", type=int) or None,
            locality=request.form.get("locality", "").strip() or None,
            department=request.form.get("department", "").strip() or None,
            country=request.form.get("country", "Uruguay").strip() or "Uruguay",
            image_url=image_url or None,
            best_light=request.form.get("best_light", "").strip() or None,
            image_search_query=request.form.get("image_search_query", "").strip() or None,
            source_url=source_url or None,
            source_note=request.form.get("source_note", "").strip() or None,
            rights_note=request.form.get("rights_note", "").strip() or None,
            is_active=get_boolean_value(request.form.get("is_active")),
            is_published=get_boolean_value(request.form.get("is_published")),
            order=get_order_value(request.form.get("order")),
        )
        db.session.add(location)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(location, LocationTranslation, translations, "location_id")
            db.session.commit()
            _log_admin("location_create", f"slug={slug}")
            db.session.commit()
            flash("Locación creada correctamente.", "success")
            return redirect(url_for("admin.locations"))
        except Exception as exc:
            if handle_integrity_error(exc, "locación"):
                return render_template(
                    "admin/location_form.html",
                    location=None,
                    categories=categories,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/location_form.html",
        location=None,
        categories=categories,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/locations/<int:location_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def location_edit(location_id: int):
    from ..models import Location, LocationTranslation, LocationCategory, SUPPORTED_LANGUAGES
    
    location = Location.query.get_or_404(location_id)
    categories = LocationCategory.query.order_by(LocationCategory.slug).all()
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/location_form.html",
                location=location,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        image_url = request.form.get("image_url", "").strip()
        if image_url and not validate_url(image_url):
            flash("URL de imagen inválida.", "error")
            return render_template(
                "admin/location_form.html",
                location=location,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        source_url = request.form.get("source_url", "").strip()
        if source_url and not validate_url(source_url):
            flash("URL de fuente inválida.", "error")
            return render_template(
                "admin/location_form.html",
                location=location,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        location.slug = slug
        location.category_id = request.form.get("category_id", type=int) or None
        location.locality = request.form.get("locality", "").strip() or None
        location.department = request.form.get("department", "").strip() or None
        location.country = request.form.get("country", "Uruguay").strip() or "Uruguay"
        location.image_url = image_url or None
        location.best_light = request.form.get("best_light", "").strip() or None
        location.image_search_query = request.form.get("image_search_query", "").strip() or None
        location.source_url = source_url or None
        location.source_note = request.form.get("source_note", "").strip() or None
        location.rights_note = request.form.get("rights_note", "").strip() or None
        location.is_active = get_boolean_value(request.form.get("is_active"))
        location.is_published = get_boolean_value(request.form.get("is_published"))
        location.order = get_order_value(request.form.get("order"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(location, LocationTranslation, translations, "location_id")
            db.session.commit()
            _log_admin("location_update", f"slug={slug}")
            db.session.commit()
            flash("Locación actualizada correctamente.", "success")
            return redirect(url_for("admin.locations"))
        except Exception as exc:
            if handle_integrity_error(exc, "locación"):
                return render_template(
                    "admin/location_form.html",
                    location=location,
                    categories=categories,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/location_form.html",
        location=location,
        categories=categories,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/locations/<int:location_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def location_delete(location_id: int):
    from ..models import Location
    
    location = Location.query.get_or_404(location_id)
    slug = location.slug
    
    db.session.delete(location)
    _log_admin("location_delete", f"slug={slug}")
    db.session.commit()
    flash("Locación eliminada.", "success")
    return redirect(url_for("admin.locations"))


@admin_bp.route("/locations/<int:location_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def location_toggle_active(location_id: int):
    from ..models import Location
    
    location = Location.query.get_or_404(location_id)
    location.is_active = not location.is_active
    _log_admin("location_toggle_active", f"slug={location.slug} active={location.is_active}")
    db.session.commit()
    flash(f"Locación {'activada' if location.is_active else 'desactivada'}.", "success")
    return redirect(url_for("admin.locations"))


@admin_bp.route("/locations/<int:location_id>/toggle-published", methods=["POST"])
@login_required
@_require_admin_role
def location_toggle_published(location_id: int):
    from ..models import Location
    
    location = Location.query.get_or_404(location_id)
    location.is_published = not location.is_published
    _log_admin("location_toggle_published", f"slug={location.slug} published={location.is_published}")
    db.session.commit()
    flash(f"Locación {'publicada' if location.is_published else 'despublicada'}.", "success")
    return redirect(url_for("admin.locations"))


# ─── service categories ──────────────────────────────────────────────────────


@admin_bp.route("/service-categories")
@login_required
@_require_admin_role
def service_categories():
    from ..models import ServiceCategory
    items = ServiceCategory.query.order_by(ServiceCategory.order, ServiceCategory.slug).all()
    return render_template("admin/service_categories.html", items=items)


@admin_bp.route("/service-categories/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def service_category_new():
    from ..models import ServiceCategory, ServiceCategoryTranslation, SUPPORTED_LANGUAGES
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/service_category_form.html",
                category=None,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        category = ServiceCategory(
            slug=slug,
            order=get_order_value(request.form.get("order")),
            is_active=get_boolean_value(request.form.get("is_active")),
        )
        db.session.add(category)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(category, ServiceCategoryTranslation, translations, "category_id")
            db.session.commit()
            _log_admin("service_category_create", f"slug={slug}")
            db.session.commit()
            flash("Categoría creada correctamente.", "success")
            return redirect(url_for("admin.service_categories"))
        except Exception as exc:
            if handle_integrity_error(exc, "categoría"):
                return render_template(
                    "admin/service_category_form.html",
                    category=None,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/service_category_form.html",
        category=None,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/service-categories/<int:category_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def service_category_edit(category_id: int):
    from ..models import ServiceCategory, ServiceCategoryTranslation, SUPPORTED_LANGUAGES
    
    category = ServiceCategory.query.get_or_404(category_id)
    
    if request.method == "POST":
        is_valid, slug = validate_slug(request.form.get("slug", ""))
        if not is_valid:
            flash("Slug inválido.", "error")
            return render_template(
                "admin/service_category_form.html",
                category=category,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        category.slug = slug
        category.order = get_order_value(request.form.get("order"))
        category.is_active = get_boolean_value(request.form.get("is_active"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(category, ServiceCategoryTranslation, translations, "category_id")
            db.session.commit()
            _log_admin("service_category_update", f"slug={slug}")
            db.session.commit()
            flash("Categoría actualizada correctamente.", "success")
            return redirect(url_for("admin.service_categories"))
        except Exception as exc:
            if handle_integrity_error(exc, "categoría"):
                return render_template(
                    "admin/service_category_form.html",
                    category=category,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/service_category_form.html",
        category=category,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/service-categories/<int:category_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def service_category_delete(category_id: int):
    from ..models import ServiceCategory
    
    category = ServiceCategory.query.get_or_404(category_id)
    slug = category.slug
    
    if category.services:
        flash("No se puede eliminar: la categoría tiene servicios asociados.", "error")
        return redirect(url_for("admin.service_categories"))
    
    db.session.delete(category)
    _log_admin("service_category_delete", f"slug={slug}")
    db.session.commit()
    flash("Categoría eliminada.", "success")
    return redirect(url_for("admin.service_categories"))


@admin_bp.route("/service-categories/<int:category_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def service_category_toggle_active(category_id: int):
    from ..models import ServiceCategory
    
    category = ServiceCategory.query.get_or_404(category_id)
    category.is_active = not category.is_active
    _log_admin("service_category_toggle_active", f"slug={category.slug} active={category.is_active}")
    db.session.commit()
    flash(f"Categoría {'activada' if category.is_active else 'desactivada'}.", "success")
    return redirect(url_for("admin.service_categories"))


# ─── local services ──────────────────────────────────────────────────────────


@admin_bp.route("/local-services")
@login_required
@_require_admin_role
def local_services():
    from ..models import LocalService, ServiceCategory
    
    category_filter = request.args.get("category_id", type=int)
    verified_filter = request.args.get("verified")
    active_filter = request.args.get("active")
    search = (request.args.get("search") or "").strip()
    
    q = LocalService.query
    if category_filter:
        q = q.filter_by(category_id=category_filter)
    if verified_filter == "yes":
        q = q.filter_by(verified=True)
    elif verified_filter == "no":
        q = q.filter_by(verified=False)
    if active_filter == "yes":
        q = q.filter_by(is_active=True)
    elif active_filter == "no":
        q = q.filter_by(is_active=False)
    if search:
        q = q.filter(
            db.or_(
                LocalService.name.ilike(f"%{search}%"),
                LocalService.locality.ilike(f"%{search}%"),
                LocalService.tags.ilike(f"%{search}%"),
            )
        )
    
    items = q.order_by(LocalService.order, LocalService.name).limit(200).all()
    categories = ServiceCategory.query.order_by(ServiceCategory.slug).all()
    
    return render_template(
        "admin/local_services.html",
        items=items,
        categories=categories,
        category_filter=category_filter,
        verified_filter=verified_filter,
        active_filter=active_filter,
        search=search,
    )


@admin_bp.route("/local-services/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def local_service_new():
    from ..models import LocalService, LocalServiceTranslation, ServiceCategory, SUPPORTED_LANGUAGES
    
    categories = ServiceCategory.query.order_by(ServiceCategory.slug).all()
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("El nombre es obligatorio.", "error")
            return render_template(
                "admin/local_service_form.html",
                service=None,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        email = request.form.get("email", "").strip()
        if email and not validate_email(email):
            flash("Email inválido.", "error")
            return render_template(
                "admin/local_service_form.html",
                service=None,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        website = request.form.get("website", "").strip()
        if website and not validate_url(website):
            flash("Website inválido.", "error")
            return render_template(
                "admin/local_service_form.html",
                service=None,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        service = LocalService(
            name=name,
            category_id=request.form.get("category_id", type=int) or None,
            locality=request.form.get("locality", "").strip() or None,
            contact=request.form.get("contact", "").strip() or None,
            phone=request.form.get("phone", "").strip() or None,
            email=email or None,
            website=website or None,
            tags=request.form.get("tags", "").strip() or None,
            verified=get_boolean_value(request.form.get("verified")),
            is_active=get_boolean_value(request.form.get("is_active")),
            order=get_order_value(request.form.get("order")),
        )
        db.session.add(service)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(service, LocalServiceTranslation, translations, "service_id")
            db.session.commit()
            _log_admin("local_service_create", f"name={name}")
            db.session.commit()
            flash("Servicio creado correctamente.", "success")
            return redirect(url_for("admin.local_services"))
        except Exception as exc:
            if handle_integrity_error(exc, "servicio"):
                return render_template(
                    "admin/local_service_form.html",
                    service=None,
                    categories=categories,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/local_service_form.html",
        service=None,
        categories=categories,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/local-services/<int:service_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def local_service_edit(service_id: int):
    from ..models import LocalService, LocalServiceTranslation, ServiceCategory, SUPPORTED_LANGUAGES
    
    service = LocalService.query.get_or_404(service_id)
    categories = ServiceCategory.query.order_by(ServiceCategory.slug).all()
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("El nombre es obligatorio.", "error")
            return render_template(
                "admin/local_service_form.html",
                service=service,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        email = request.form.get("email", "").strip()
        if email and not validate_email(email):
            flash("Email inválido.", "error")
            return render_template(
                "admin/local_service_form.html",
                service=service,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        website = request.form.get("website", "").strip()
        if website and not validate_url(website):
            flash("Website inválido.", "error")
            return render_template(
                "admin/local_service_form.html",
                service=service,
                categories=categories,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        service.name = name
        service.category_id = request.form.get("category_id", type=int) or None
        service.locality = request.form.get("locality", "").strip() or None
        service.contact = request.form.get("contact", "").strip() or None
        service.phone = request.form.get("phone", "").strip() or None
        service.email = email or None
        service.website = website or None
        service.tags = request.form.get("tags", "").strip() or None
        service.verified = get_boolean_value(request.form.get("verified"))
        service.is_active = get_boolean_value(request.form.get("is_active"))
        service.order = get_order_value(request.form.get("order"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(service, LocalServiceTranslation, translations, "service_id")
            db.session.commit()
            _log_admin("local_service_update", f"name={name}")
            db.session.commit()
            flash("Servicio actualizado correctamente.", "success")
            return redirect(url_for("admin.local_services"))
        except Exception as exc:
            if handle_integrity_error(exc, "servicio"):
                return render_template(
                    "admin/local_service_form.html",
                    service=service,
                    categories=categories,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/local_service_form.html",
        service=service,
        categories=categories,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/local-services/<int:service_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def local_service_delete(service_id: int):
    from ..models import LocalService
    
    service = LocalService.query.get_or_404(service_id)
    name = service.name
    
    db.session.delete(service)
    _log_admin("local_service_delete", f"name={name}")
    db.session.commit()
    flash("Servicio eliminado.", "success")
    return redirect(url_for("admin.local_services"))


@admin_bp.route("/local-services/<int:service_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def local_service_toggle_active(service_id: int):
    from ..models import LocalService
    
    service = LocalService.query.get_or_404(service_id)
    service.is_active = not service.is_active
    _log_admin("local_service_toggle_active", f"name={service.name} active={service.is_active}")
    db.session.commit()
    flash(f"Servicio {'activado' if service.is_active else 'desactivado'}.", "success")
    return redirect(url_for("admin.local_services"))


@admin_bp.route("/local-services/<int:service_id>/toggle-verified", methods=["POST"])
@login_required
@_require_admin_role
def local_service_toggle_verified(service_id: int):
    from ..models import LocalService
    
    service = LocalService.query.get_or_404(service_id)
    service.verified = not service.verified
    _log_admin("local_service_toggle_verified", f"name={service.name} verified={service.verified}")
    db.session.commit()
    flash(f"Servicio {'verificado' if service.verified else 'no verificado'}.", "success")
    return redirect(url_for("admin.local_services"))


# ─── site settings ───────────────────────────────────────────────────────────


@admin_bp.route("/site-settings")
@login_required
@_require_admin_role
def site_settings():
    from ..models import SiteSetting
    items = SiteSetting.query.order_by(SiteSetting.order, SiteSetting.key).all()
    return render_template("admin/site_settings.html", items=items)


@admin_bp.route("/site-settings/new", methods=["GET", "POST"])
@login_required
@_require_admin_role
def site_setting_new():
    from ..models import SiteSetting, SiteSettingTranslation, SUPPORTED_LANGUAGES
    
    if request.method == "POST":
        is_valid, key = validate_setting_key(request.form.get("key", ""))
        if not is_valid:
            flash("Key inválida. Usá solo minúsculas, números y guiones bajos.", "error")
            return render_template(
                "admin/site_setting_form.html",
                setting=None,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        setting = SiteSetting(
            key=key,
            value=request.form.get("value", "").strip() or None,
            order=get_order_value(request.form.get("order")),
            is_active=get_boolean_value(request.form.get("is_active")),
        )
        db.session.add(setting)
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(setting, SiteSettingTranslation, translations, "setting_id")
            db.session.commit()
            _log_admin("site_setting_create", f"key={key}")
            db.session.commit()
            flash("Configuración creada correctamente.", "success")
            return redirect(url_for("admin.site_settings"))
        except Exception as exc:
            if handle_integrity_error(exc, "configuración"):
                return render_template(
                    "admin/site_setting_form.html",
                    setting=None,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/site_setting_form.html",
        setting=None,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/site-settings/<int:setting_id>/edit", methods=["GET", "POST"])
@login_required
@_require_admin_role
def site_setting_edit(setting_id: int):
    from ..models import SiteSetting, SiteSettingTranslation, SUPPORTED_LANGUAGES
    
    setting = SiteSetting.query.get_or_404(setting_id)
    
    if request.method == "POST":
        is_valid, key = validate_setting_key(request.form.get("key", ""))
        if not is_valid:
            flash("Key inválida.", "error")
            return render_template(
                "admin/site_setting_form.html",
                setting=setting,
                languages=SUPPORTED_LANGUAGES,
                form_data=request.form,
            )
        
        setting.key = key
        setting.value = request.form.get("value", "").strip() or None
        setting.order = get_order_value(request.form.get("order"))
        setting.is_active = get_boolean_value(request.form.get("is_active"))
        
        try:
            db.session.flush()
            translations = get_form_translations()
            save_translations(setting, SiteSettingTranslation, translations, "setting_id")
            db.session.commit()
            _log_admin("site_setting_update", f"key={key}")
            db.session.commit()
            flash("Configuración actualizada correctamente.", "success")
            return redirect(url_for("admin.site_settings"))
        except Exception as exc:
            if handle_integrity_error(exc, "configuración"):
                return render_template(
                    "admin/site_setting_form.html",
                    setting=setting,
                    languages=SUPPORTED_LANGUAGES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/site_setting_form.html",
        setting=setting,
        languages=SUPPORTED_LANGUAGES,
        form_data={},
    )


@admin_bp.route("/site-settings/<int:setting_id>/delete", methods=["POST"])
@login_required
@_require_admin_role
def site_setting_delete(setting_id: int):
    from ..models import SiteSetting
    
    setting = SiteSetting.query.get_or_404(setting_id)
    key = setting.key
    
    db.session.delete(setting)
    _log_admin("site_setting_delete", f"key={key}")
    db.session.commit()
    flash("Configuración eliminada.", "success")
    return redirect(url_for("admin.site_settings"))


@admin_bp.route("/site-settings/<int:setting_id>/toggle-active", methods=["POST"])
@login_required
@_require_admin_role
def site_setting_toggle_active(setting_id: int):
    from ..models import SiteSetting
    
    setting = SiteSetting.query.get_or_404(setting_id)
    setting.is_active = not setting.is_active
    _log_admin("site_setting_toggle_active", f"key={setting.key} active={setting.is_active}")
    db.session.commit()
    flash(f"Configuración {'activada' if setting.is_active else 'desactivada'}.", "success")
    return redirect(url_for("admin.site_settings"))


# ─── contact messages ────────────────────────────────────────────────────────


@admin_bp.route("/contact-messages")
@login_required
@_require_admin_role
def contact_messages():
    from ..models import ContactMessage
    
    read_filter = request.args.get("read")
    search = (request.args.get("search") or "").strip()
    
    q = ContactMessage.query
    if read_filter == "yes":
        q = q.filter_by(is_read=True)
    elif read_filter == "no":
        q = q.filter_by(is_read=False)
    if search:
        q = q.filter(
            db.or_(
                ContactMessage.name.ilike(f"%{search}%"),
                ContactMessage.email.ilike(f"%{search}%"),
                ContactMessage.subject.ilike(f"%{search}%"),
                ContactMessage.message.ilike(f"%{search}%"),
            )
        )
    
    items = q.order_by(ContactMessage.created_at.desc()).limit(200).all()
    
    return render_template(
        "admin/contact_messages.html",
        items=items,
        read_filter=read_filter,
        search=search,
    )


@admin_bp.route("/contact-messages/<int:message_id>")
@login_required
@_require_admin_role
def contact_message_view(message_id: int):
    from ..models import ContactMessage
    
    message = ContactMessage.query.get_or_404(message_id)
    
    if not message.is_read:
        message.is_read = True
        db.session.commit()
    
    return render_template("admin/contact_message_view.html", message=message)


@admin_bp.route("/contact-messages/<int:message_id>/mark-read", methods=["POST"])
@login_required
@_require_admin_role
def contact_message_mark_read(message_id: int):
    from ..models import ContactMessage
    
    message = ContactMessage.query.get_or_404(message_id)
    message.is_read = True
    db.session.commit()
    flash("Mensaje marcado como leído.", "success")
    return redirect(url_for("admin.contact_messages"))


@admin_bp.route("/contact-messages/<int:message_id>/mark-unread", methods=["POST"])
@login_required
@_require_admin_role
def contact_message_mark_unread(message_id: int):
    from ..models import ContactMessage
    
    message = ContactMessage.query.get_or_404(message_id)
    message.is_read = False
    db.session.commit()
    flash("Mensaje marcado como no leído.", "success")
    return redirect(url_for("admin.contact_messages"))


@admin_bp.route("/contact-messages/<int:message_id>/delete", methods=["POST"])
@login_required
@_require_super_admin
def contact_message_delete(message_id: int):
    from ..models import ContactMessage
    
    message = ContactMessage.query.get_or_404(message_id)
    db.session.delete(message)
    _log_admin("contact_message_delete", f"id={message_id}")
    db.session.commit()
    flash("Mensaje eliminado.", "success")
    return redirect(url_for("admin.contact_messages"))


# ─── permit requests (enhanced) ──────────────────────────────────────────────


@admin_bp.route("/permit-requests/<int:permit_id>")
@login_required
@_require_admin_role
def permit_request_view(permit_id: int):
    from ..models import PermitRequest, PERMIT_STATUSES, PRODUCTION_TYPES
    
    permit = PermitRequest.query.get_or_404(permit_id)
    
    return render_template(
        "admin/permit_request_view.html",
        permit=permit,
        statuses=PERMIT_STATUSES,
        production_types=PRODUCTION_TYPES,
    )


@admin_bp.route("/permit-requests/<int:permit_id>/status", methods=["POST"])
@login_required
@_require_admin_role
def permit_request_update_status(permit_id: int):
    from ..models import PermitRequest, PERMIT_STATUSES
    
    permit = PermitRequest.query.get_or_404(permit_id)
    new_status = request.form.get("status", "").strip()
    
    if new_status not in PERMIT_STATUSES:
        flash("Estado inválido.", "error")
        return redirect(url_for("admin.permit_request_view", permit_id=permit_id))
    
    permit.status = new_status
    permit.reviewed_by_id = current_user.id
    permit.reviewed_at = datetime.now(timezone.utc)
    
    _log_admin("permit_request_status", f"code={permit.code} status={new_status}")
    db.session.commit()
    flash(f"Estado actualizado a '{new_status}'.", "success")
    return redirect(url_for("admin.permit_request_view", permit_id=permit_id))


@admin_bp.route("/permit-requests/<int:permit_id>/notes", methods=["POST"])
@login_required
@_require_admin_role
def permit_request_update_notes(permit_id: int):
    from ..models import PermitRequest
    
    permit = PermitRequest.query.get_or_404(permit_id)
    permit.admin_notes = request.form.get("admin_notes", "").strip() or None
    
    _log_admin("permit_request_notes", f"code={permit.code}")
    db.session.commit()
    flash("Notas internas actualizadas.", "success")
    return redirect(url_for("admin.permit_request_view", permit_id=permit_id))


@admin_bp.route("/permit-requests/<int:permit_id>/archive", methods=["POST"])
@login_required
@_require_admin_role
def permit_request_archive(permit_id: int):
    from ..models import PermitRequest
    
    permit = PermitRequest.query.get_or_404(permit_id)
    permit.status = "archived"
    permit.reviewed_by_id = current_user.id
    permit.reviewed_at = datetime.now(timezone.utc)
    
    _log_admin("permit_request_archive", f"code={permit.code}")
    db.session.commit()
    flash("Solicitud archivada.", "success")
    return redirect(url_for("admin.permits"))


# ─── users (enhanced) ────────────────────────────────────────────────────────


@admin_bp.route("/users/new", methods=["GET", "POST"])
@login_required
@_require_super_admin
def user_new():
    from ..models import USER_ROLES
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "user")
        
        if not name or not email or not password:
            flash("Nombre, email y contraseña son obligatorios.", "error")
            return render_template(
                "admin/user_form.html",
                user=None,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        if not validate_email(email):
            flash("Email inválido.", "error")
            return render_template(
                "admin/user_form.html",
                user=None,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        if role not in USER_ROLES:
            flash("Rol inválido.", "error")
            return render_template(
                "admin/user_form.html",
                user=None,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        if len(password) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", "error")
            return render_template(
                "admin/user_form.html",
                user=None,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        user = User(
            name=name,
            email=email,
            role=role,
            is_active=get_boolean_value(request.form.get("is_active")),
        )
        user.set_password(password)
        db.session.add(user)
        
        try:
            db.session.commit()
            _log_admin("user_create", f"email={email} role={role}")
            db.session.commit()
            flash("Usuario creado correctamente.", "success")
            return redirect(url_for("admin.users"))
        except Exception as exc:
            if handle_integrity_error(exc, "usuario"):
                return render_template(
                    "admin/user_form.html",
                    user=None,
                    roles=USER_ROLES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/user_form.html",
        user=None,
        roles=USER_ROLES,
        form_data={},
    )


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@_require_super_admin
def user_edit(user_id: int):
    from ..models import USER_ROLES
    
    user = User.query.get_or_404(user_id)
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        role = request.form.get("role", "user")
        
        if not name or not email:
            flash("Nombre y email son obligatorios.", "error")
            return render_template(
                "admin/user_form.html",
                user=user,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        if not validate_email(email):
            flash("Email inválido.", "error")
            return render_template(
                "admin/user_form.html",
                user=user,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        if role not in USER_ROLES:
            flash("Rol inválido.", "error")
            return render_template(
                "admin/user_form.html",
                user=user,
                roles=USER_ROLES,
                form_data=request.form,
            )
        
        user.name = name
        user.email = email
        user.role = role
        user.is_active = get_boolean_value(request.form.get("is_active"))
        
        try:
            db.session.commit()
            _log_admin("user_update", f"email={email} role={role}")
            db.session.commit()
            flash("Usuario actualizado correctamente.", "success")
            return redirect(url_for("admin.users"))
        except Exception as exc:
            if handle_integrity_error(exc, "usuario"):
                return render_template(
                    "admin/user_form.html",
                    user=user,
                    roles=USER_ROLES,
                    form_data=request.form,
                )
            raise
    
    return render_template(
        "admin/user_form.html",
        user=user,
        roles=USER_ROLES,
        form_data={},
    )


@admin_bp.route("/users/<int:user_id>/change-password", methods=["POST"])
@login_required
@_require_super_admin
def user_change_password(user_id: int):
    user = User.query.get_or_404(user_id)
    password = request.form.get("password", "")
    
    if len(password) < 8:
        flash("La contraseña debe tener al menos 8 caracteres.", "error")
        return redirect(url_for("admin.user_edit", user_id=user_id))
    
    user.set_password(password)
    _log_admin("user_change_password", f"email={user.email}")
    db.session.commit()
    flash("Contraseña actualizada correctamente.", "success")
    return redirect(url_for("admin.user_edit", user_id=user_id))


@admin_bp.route("/users/<int:user_id>/toggle-active", methods=["POST"])
@login_required
@_require_super_admin
def user_toggle_active(user_id: int):
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash("No podés desactivarte a vos mismo.", "error")
        return redirect(url_for("admin.users"))
    
    user.is_active = not user.is_active
    _log_admin("user_toggle_active", f"email={user.email} active={user.is_active}")
    db.session.commit()
    flash(f"Usuario {'activado' if user.is_active else 'desactivado'}.", "success")
    return redirect(url_for("admin.users"))
