"""
Content models for Lavalleja Filma.

Pattern: each translatable entity (Page, Location, LocalService, etc.) has
its own table for the base record (slug, ordering, flags, etc.) and a
sibling translation table that holds the per-language text columns.

This is the standard "translatable attributes table" pattern, which keeps
content multilingual without forcing JSON columns or one table per language.
"""
from datetime import datetime, timezone
from ..extensions import db


# ─── Supported languages ──────────────────────────────────────────────────────

SUPPORTED_LANGUAGES = ('es', 'en', 'pt')


# ─── Page (multi-section home / content pages) ──────────────────────────────

class Page(db.Model):
    __tablename__ = 'pages'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    translations = db.relationship(
        'PageTranslation', back_populates='page', cascade='all, delete-orphan',
        order_by='PageTranslation.language',
    )
    sections = db.relationship(
        'PageSection', back_populates='page', cascade='all, delete-orphan',
        order_by='PageSection.order',
    )

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'slug': self.slug,
            'is_active': self.is_active,
            'order': self.order,
            'translations': [t.to_dict() for t in self.translations],
            'sections': [s.to_dict(language) for s in self.sections],
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['title'] = tr.title
                out['summary'] = tr.summary
        return out

    def translation_for(self, language: str) -> 'PageTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<Page {self.slug}>'


class PageTranslation(db.Model):
    __tablename__ = 'page_translations'

    id = db.Column(db.Integer, primary_key=True)
    page_id = db.Column(
        db.Integer, db.ForeignKey('pages.id', ondelete='CASCADE'), nullable=False
    )
    language = db.Column(db.String(8), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.Text, nullable=True)

    page = db.relationship('Page', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('page_id', 'language', name='uq_page_lang'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'title': self.title,
            'summary': self.summary,
        }


class PageSection(db.Model):
    __tablename__ = 'page_sections'

    id = db.Column(db.Integer, primary_key=True)
    page_id = db.Column(
        db.Integer, db.ForeignKey('pages.id', ondelete='CASCADE'), nullable=False
    )
    # section key is the semantic identifier (e.g. "hero", "locations", "permits").
    # It's stable per language so the frontend can map sections to its UI.
    section_key = db.Column(db.String(80), nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    cta_url = db.Column(db.String(500), nullable=True)
    cta_label = db.Column(db.String(80), nullable=True)
    order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    page = db.relationship('Page', back_populates='sections')
    translations = db.relationship(
        'PageSectionTranslation', back_populates='section',
        cascade='all, delete-orphan', order_by='PageSectionTranslation.language',
    )

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'section_key': self.section_key,
            'image_url': self.image_url,
            'cta_url': self.cta_url,
            'cta_label': self.cta_label,
            'order': self.order,
            'is_active': self.is_active,
            'translations': [t.to_dict() for t in self.translations],
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['eyebrow'] = tr.eyebrow
                out['title'] = tr.title
                out['subtitle'] = tr.subtitle
                out['body'] = tr.body
        return out

    def translation_for(self, language: str) -> 'PageSectionTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<PageSection {self.section_key} page={self.page_id}>'


class PageSectionTranslation(db.Model):
    __tablename__ = 'page_section_translations'

    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(
        db.Integer, db.ForeignKey('page_sections.id', ondelete='CASCADE'),
        nullable=False,
    )
    language = db.Column(db.String(8), nullable=False)
    eyebrow = db.Column(db.String(120), nullable=True)
    title = db.Column(db.String(200), nullable=True)
    subtitle = db.Column(db.String(400), nullable=True)
    body = db.Column(db.Text, nullable=True)

    section = db.relationship('PageSection', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('section_id', 'language', name='uq_section_lang'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'eyebrow': self.eyebrow,
            'title': self.title,
            'subtitle': self.subtitle,
            'body': self.body,
        }


# ─── Location categories ─────────────────────────────────────────────────────

class LocationCategory(db.Model):
    __tablename__ = 'location_categories'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    translations = db.relationship(
        'LocationCategoryTranslation', back_populates='category',
        cascade='all, delete-orphan', order_by='LocationCategoryTranslation.language',
    )
    locations = db.relationship(
        'Location', back_populates='category', cascade='all, delete-orphan',
    )

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'slug': self.slug,
            'order': self.order,
            'is_active': self.is_active,
            'translations': [t.to_dict() for t in self.translations],
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['name'] = tr.name
        return out

    def translation_for(self, language: str) -> 'LocationCategoryTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<LocationCategory {self.slug}>'


class LocationCategoryTranslation(db.Model):
    __tablename__ = 'location_category_translations'

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey('location_categories.id', ondelete='CASCADE'),
        nullable=False,
    )
    language = db.Column(db.String(8), nullable=False)
    name = db.Column(db.String(120), nullable=False)

    category = db.relationship('LocationCategory', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('category_id', 'language', name='uq_loc_cat_lang'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'name': self.name,
        }


# ─── Locations (filming locations) ───────────────────────────────────────────

class Location(db.Model):
    __tablename__ = 'locations'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey('location_categories.id', ondelete='SET NULL'),
        nullable=True,
    )
    locality = db.Column(db.String(150), nullable=True)
    department = db.Column(db.String(150), nullable=True)
    country = db.Column(db.String(80), nullable=True, default='Uruguay')
    image_url = db.Column(db.String(500), nullable=True)
    best_light = db.Column(db.String(120), nullable=True)
    image_search_query = db.Column(db.String(300), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    source_note = db.Column(db.Text, nullable=True)
    rights_note = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    translations = db.relationship(
        'LocationTranslation', back_populates='location',
        cascade='all, delete-orphan', order_by='LocationTranslation.language',
    )
    category = db.relationship('LocationCategory', back_populates='locations')

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'slug': self.slug,
            'locality': self.locality,
            'department': self.department,
            'country': self.country,
            'image_url': self.image_url,
            'best_light': self.best_light,
            'image_search_query': self.image_search_query,
            'source_url': self.source_url,
            'source_note': self.source_note,
            'rights_note': self.rights_note,
            'is_active': self.is_active,
            'is_published': self.is_published,
            'order': self.order,
            'category': (
                self.category.to_dict(language) if self.category else None
            ),
            'translations': [t.to_dict() for t in self.translations],
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['name'] = tr.name
                out['description'] = tr.description
                out['tags'] = tr.tag_list()
                out['film_value'] = tr.film_value
                out['production_notes'] = tr.production_notes
                out['best_for'] = tr.best_for_list()
        return out

    def translation_for(self, language: str) -> 'LocationTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<Location {self.slug}>'


class LocationTranslation(db.Model):
    __tablename__ = 'location_translations'

    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(
        db.Integer, db.ForeignKey('locations.id', ondelete='CASCADE'),
        nullable=False,
    )
    language = db.Column(db.String(8), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    film_value = db.Column(db.Text, nullable=True)
    production_notes = db.Column(db.Text, nullable=True)
    # Comma-separated tags keep schema simple; admin can re-edit at any time.
    tags = db.Column(db.String(800), nullable=True)
    # Comma-separated suggested audiovisual uses.
    best_for = db.Column(db.String(500), nullable=True)

    location = db.relationship('Location', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('location_id', 'language', name='uq_location_lang'),
    )

    def tag_list(self) -> list[str]:
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def best_for_list(self) -> list[str]:
        if not self.best_for:
            return []
        return [t.strip() for t in self.best_for.split(',') if t.strip()]

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'name': self.name,
            'description': self.description,
            'film_value': self.film_value,
            'production_notes': self.production_notes,
            'tags': self.tag_list(),
            'best_for': self.best_for_list(),
        }


# ─── Service categories ─────────────────────────────────────────────────────

class ServiceCategory(db.Model):
    __tablename__ = 'service_categories'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    translations = db.relationship(
        'ServiceCategoryTranslation', back_populates='category',
        cascade='all, delete-orphan', order_by='ServiceCategoryTranslation.language',
    )
    services = db.relationship(
        'LocalService', back_populates='category', cascade='all, delete-orphan',
    )

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'slug': self.slug,
            'order': self.order,
            'is_active': self.is_active,
            'translations': [t.to_dict() for t in self.translations],
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['name'] = tr.name
        return out

    def translation_for(self, language: str) -> 'ServiceCategoryTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<ServiceCategory {self.slug}>'


class ServiceCategoryTranslation(db.Model):
    __tablename__ = 'service_category_translations'

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey('service_categories.id', ondelete='CASCADE'),
        nullable=False,
    )
    language = db.Column(db.String(8), nullable=False)
    name = db.Column(db.String(120), nullable=False)

    category = db.relationship('ServiceCategory', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('category_id', 'language', name='uq_svc_cat_lang'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'name': self.name,
        }


# ─── Local services (suppliers) ─────────────────────────────────────────────

class LocalService(db.Model):
    __tablename__ = 'local_services'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey('service_categories.id', ondelete='SET NULL'),
        nullable=True,
    )
    locality = db.Column(db.String(150), nullable=True)
    contact = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(80), nullable=True)
    email = db.Column(db.String(200), nullable=True)
    website = db.Column(db.String(500), nullable=True)
    # Comma-separated tags, kept simple for the demo backend.
    tags = db.Column(db.String(500), nullable=True)
    verified = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    translations = db.relationship(
        'LocalServiceTranslation', back_populates='service',
        cascade='all, delete-orphan', order_by='LocalServiceTranslation.language',
    )
    category = db.relationship('ServiceCategory', back_populates='services')

    def tag_list(self) -> list[str]:
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'name': self.name,
            'locality': self.locality,
            'contact': self.contact,
            'phone': self.phone,
            'email': self.email,
            'website': self.website,
            'tags': self.tag_list(),
            'verified': self.verified,
            'is_active': self.is_active,
            'order': self.order,
            'category': (
                self.category.to_dict(language) if self.category else None
            ),
            'translations': [t.to_dict() for t in self.translations],
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['description'] = tr.description
        return out

    def translation_for(self, language: str) -> 'LocalServiceTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<LocalService {self.name}>'


class LocalServiceTranslation(db.Model):
    __tablename__ = 'local_service_translations'

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(
        db.Integer, db.ForeignKey('local_services.id', ondelete='CASCADE'),
        nullable=False,
    )
    language = db.Column(db.String(8), nullable=False)
    description = db.Column(db.Text, nullable=True)

    service = db.relationship('LocalService', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('service_id', 'language', name='uq_service_lang'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'description': self.description,
        }


# ─── Permit requests (filming applications) ──────────────────────────────────

PERMIT_STATUSES = (
    'new',
    'in_review',
    'needs_more_info',
    'approved',
    'rejected',
    'archived',
)

PRODUCTION_TYPES = (
    'feature',
    'short',
    'series',
    'documentary',
    'commercial',
    'videoclip',
    'institutional',
    'photography',
    'other',
)


class PermitRequest(db.Model):
    __tablename__ = 'permit_requests'

    id = db.Column(db.Integer, primary_key=True)
    # Human-friendly public code shown to applicants (e.g. "LF-2026-000123").
    code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    status = db.Column(
        db.Enum(*PERMIT_STATUSES, name='permit_status'),
        nullable=False,
        default='new',
        index=True,
    )
    locale = db.Column(db.String(8), nullable=False, default='es')

    # Step 1: pre-application (email + accept)
    applicant_email = db.Column(db.String(200), nullable=False, index=True)

    # Step 2: full application data
    applicant_name = db.Column(db.String(200), nullable=True)
    company_name = db.Column(db.String(200), nullable=True)
    country = db.Column(db.String(120), nullable=True)
    production_type = db.Column(db.String(40), nullable=True)
    project_title = db.Column(db.String(250), nullable=True)
    project_description = db.Column(db.Text, nullable=True)
    shooting_start_date = db.Column(db.Date, nullable=True)
    shooting_end_date = db.Column(db.Date, nullable=True)
    shooting_days = db.Column(db.Integer, nullable=True)
    crew_size = db.Column(db.Integer, nullable=True)
    requested_locations = db.Column(db.Text, nullable=True)
    public_space_required = db.Column(db.Boolean, default=False, nullable=False)
    street_closure_required = db.Column(db.Boolean, default=False, nullable=False)
    traffic_support_required = db.Column(db.Boolean, default=False, nullable=False)
    drones_required = db.Column(db.Boolean, default=False, nullable=False)
    municipal_buildings_required = db.Column(
        db.Boolean, default=False, nullable=False
    )
    special_scenes = db.Column(db.Boolean, default=False, nullable=False)
    technical_needs = db.Column(db.Text, nullable=True)
    external_links = db.Column(db.Text, nullable=True)
    contact_name = db.Column(db.String(200), nullable=True)
    contact_email = db.Column(db.String(200), nullable=True)
    contact_phone = db.Column(db.String(80), nullable=True)
    comments = db.Column(db.Text, nullable=True)

    # Admin-only bookkeeping
    admin_notes = db.Column(db.Text, nullable=True)
    reviewed_by_id = db.Column(
        db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True
    )
    reviewed_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    reviewed_by = db.relationship('User', foreign_keys=[reviewed_by_id])

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'code': self.code,
            'status': self.status,
            'locale': self.locale,
            'applicant_email': self.applicant_email,
            'applicant_name': self.applicant_name,
            'company_name': self.company_name,
            'country': self.country,
            'production_type': self.production_type,
            'project_title': self.project_title,
            'project_description': self.project_description,
            'shooting_start_date': (
                self.shooting_start_date.isoformat()
                if self.shooting_start_date else None
            ),
            'shooting_end_date': (
                self.shooting_end_date.isoformat()
                if self.shooting_end_date else None
            ),
            'shooting_days': self.shooting_days,
            'crew_size': self.crew_size,
            'requested_locations': self.requested_locations,
            'public_space_required': self.public_space_required,
            'street_closure_required': self.street_closure_required,
            'traffic_support_required': self.traffic_support_required,
            'drones_required': self.drones_required,
            'municipal_buildings_required': self.municipal_buildings_required,
            'special_scenes': self.special_scenes,
            'technical_needs': self.technical_needs,
            'external_links': self.external_links,
            'contact_name': self.contact_name,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'comments': self.comments,
            'admin_notes': self.admin_notes,
            'reviewed_by_id': self.reviewed_by_id,
            'reviewed_at': (
                self.reviewed_at.isoformat() if self.reviewed_at else None
            ),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f'<PermitRequest {self.code} status={self.status}>'


# ─── Contact messages (public form submissions) ─────────────────────────────

class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(250), nullable=True)
    message = db.Column(db.Text, nullable=False)
    locale = db.Column(db.String(8), nullable=False, default='es')
    ip_address = db.Column(db.String(45), nullable=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'subject': self.subject,
            'message': self.message,
            'locale': self.locale,
            'ip_address': self.ip_address,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f'<ContactMessage {self.id} from={self.email}>'


# ─── Site settings (global site configuration, multilingual) ────────────────

class SiteSetting(db.Model):
    __tablename__ = 'site_settings'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(80), unique=True, nullable=False, index=True)
    # Non-translatable scalar value (e.g. email, phone, address).
    value = db.Column(db.String(500), nullable=True)
    order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    translations = db.relationship(
        'SiteSettingTranslation', back_populates='setting',
        cascade='all, delete-orphan', order_by='SiteSettingTranslation.language',
    )

    def to_dict(self, language: str | None = None) -> dict:
        out = {
            'id': self.id,
            'key': self.key,
            'value': self.value,
            'order': self.order,
            'is_active': self.is_active,
            'translations': [t.to_dict() for t in self.translations],
        }
        if language:
            tr = self.translation_for(language)
            if tr:
                out['text'] = tr.text
        return out

    def translation_for(self, language: str) -> 'SiteSettingTranslation | None':
        for t in self.translations:
            if t.language == language:
                return t
        return None

    def __repr__(self) -> str:
        return f'<SiteSetting {self.key}>'


class SiteSettingTranslation(db.Model):
    __tablename__ = 'site_setting_translations'

    id = db.Column(db.Integer, primary_key=True)
    setting_id = db.Column(
        db.Integer, db.ForeignKey('site_settings.id', ondelete='CASCADE'),
        nullable=False,
    )
    language = db.Column(db.String(8), nullable=False)
    text = db.Column(db.Text, nullable=True)

    setting = db.relationship('SiteSetting', back_populates='translations')

    __table_args__ = (
        db.UniqueConstraint('setting_id', 'language', name='uq_setting_lang'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'language': self.language,
            'text': self.text,
        }
