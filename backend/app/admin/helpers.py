"""
Lavalleja Filma Admin – Helpers and validation utilities.

Common functions used across admin routes for validation,
slug normalization, translation handling, and error management.
"""
import re
from flask import flash, request
from sqlalchemy.exc import IntegrityError
from ..extensions import db
from ..models import SUPPORTED_LANGUAGES


def validate_slug(slug: str) -> tuple[bool, str]:
    """
    Validate and normalize a slug.
    
    Returns:
        (is_valid, normalized_slug)
    """
    if not slug:
        return False, ""
    
    slug = slug.strip().lower()
    slug = re.sub(r'[^a-z0-9\-]', '-', slug)
    slug = re.sub(r'-+', '-', slug)
    slug = slug.strip('-')
    
    if not slug or len(slug) < 2 or len(slug) > 120:
        return False, ""
    
    return True, slug


def validate_section_key(key: str) -> tuple[bool, str]:
    """
    Validate and normalize a section key.
    
    Returns:
        (is_valid, normalized_key)
    """
    if not key:
        return False, ""
    
    key = key.strip().lower()
    key = re.sub(r'[^a-z0-9_\-]', '_', key)
    key = re.sub(r'[_\-]+', '_', key)
    key = key.strip('_-')
    
    if not key or len(key) < 2 or len(key) > 80:
        return False, ""
    
    return True, key


def validate_setting_key(key: str) -> tuple[bool, str]:
    """
    Validate and normalize a setting key.
    
    Returns:
        (is_valid, normalized_key)
    """
    if not key:
        return False, ""
    
    key = key.strip().lower()
    key = re.sub(r'[^a-z0-9_]', '_', key)
    key = re.sub(r'_+', '_', key)
    key = key.strip('_')
    
    if not key or len(key) < 2 or len(key) > 80:
        return False, ""
    
    return True, key


def validate_language(lang: str) -> bool:
    """Check if language code is supported."""
    return lang in SUPPORTED_LANGUAGES


def validate_url(url: str | None) -> bool:
    """Basic URL validation."""
    if not url:
        return True
    url = url.strip()
    if not url:
        return True
    return url.startswith(('http://', 'https://', '/'))


def validate_email(email: str | None) -> bool:
    """Basic email validation."""
    if not email:
        return True
    email = email.strip()
    if not email:
        return True
    return bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email))


def get_form_translations(prefix: str = '') -> dict:
    """
    Extract translation data from form for all supported languages.
    
    Args:
        prefix: Optional prefix for form field names (e.g., 'page_')
    
    Returns:
        Dict with language codes as keys and translation dicts as values.
    """
    translations = {}
    for lang in SUPPORTED_LANGUAGES:
        tr_data = {}
        for field in ['title', 'summary', 'name', 'description', 'film_value', 
                      'production_notes', 'tags', 'best_for', 'eyebrow', 
                      'subtitle', 'body', 'text']:
            form_key = f"{prefix}{lang}_{field}"
            value = request.form.get(form_key, '').strip()
            if value:
                tr_data[field] = value
        if tr_data:
            translations[lang] = tr_data
    return translations


def save_translations(entity, translation_model, translations: dict, 
                     entity_id_field: str, language_field: str = 'language'):
    """
    Save or update translations for an entity.
    
    Args:
        entity: The parent entity instance
        translation_model: The translation model class
        translations: Dict of {language: {field: value}}
        entity_id_field: Name of the foreign key field (e.g., 'page_id')
        language_field: Name of the language field (default: 'language')
    """
    for lang, tr_data in translations.items():
        if not validate_language(lang):
            continue
        
        tr = translation_model.query.filter_by(
            **{entity_id_field: entity.id, language_field: lang}
        ).first()
        
        if not tr:
            tr = translation_model(**{
                entity_id_field: entity.id,
                language_field: lang,
            })
            db.session.add(tr)
        
        for field, value in tr_data.items():
            if hasattr(tr, field):
                setattr(tr, field, value)


def handle_integrity_error(exc: IntegrityError, entity_name: str = 'registro'):
    """
    Handle database integrity errors (duplicate keys, etc.)
    
    Returns:
        True if error was handled, False otherwise
    """
    db.session.rollback()
    
    error_msg = str(exc.orig).lower() if exc.orig else str(exc).lower()
    
    if 'duplicate' in error_msg or 'unique' in error_msg:
        if 'slug' in error_msg:
            flash(f'El slug ya existe. Usá uno diferente para {entity_name}.', 'error')
        elif 'key' in error_msg:
            flash(f'La clave ya existe. Usá una diferente para {entity_name}.', 'error')
        elif 'email' in error_msg:
            flash(f'El email ya está registrado.', 'error')
        else:
            flash(f'Ya existe un {entity_name} con esos datos únicos.', 'error')
        return True
    
    flash(f'Error al guardar {entity_name}: {str(exc.orig) if exc.orig else str(exc)}', 'error')
    return True


def get_order_value(form_value: str | None, default: int = 0) -> int:
    """Parse and validate order value from form."""
    if not form_value:
        return default
    try:
        val = int(form_value)
        return max(0, val)
    except (ValueError, TypeError):
        return default


def get_boolean_value(form_value: str | None) -> bool:
    """Parse boolean value from form checkbox."""
    return form_value in ('on', 'true', '1', 'yes')
