"""
Email service for Lavalleja Filma.

Pattern inherited from sample-backend. The 2FA email keeps the original
template so the auth flow remains visually consistent; the welcome email
follows the same shape but is reused for new admin users.

Two new helpers are added for the Lavalleja Filma domain:

  - send_permit_request_email: confirms a new permit request to the
    applicant, sends an internal notification to the commission inbox.
  - send_contact_message_email: forwards a contact message to the
    commission inbox and optionally acknowledges the sender.
"""
from threading import Thread
from flask import current_app
from flask_mail import Message
from ..extensions import mail


# ─── transport helpers ───────────────────────────────────────────────────────


def _send_async(app, msg: Message) -> None:
    with app.app_context():
        try:
            mail.send(msg)
        except Exception as exc:
            app.logger.error(f"Email send failed: {exc}")


def _send(subject: str, recipients: list[str], text: str, html: str) -> None:
    app = current_app._get_current_object()
    msg = Message(subject=subject, recipients=recipients)
    msg.body = text
    msg.html = html
    Thread(target=_send_async, args=(app, msg), daemon=True).start()


# ─── 2FA email (kept from sample-backend) ─────────────────────────────────────


def send_2fa_email(to_email: str, user_name: str, code: str, app=None) -> None:
    """Send a 2-factor authentication code to the user."""
    _app = app or current_app._get_current_object()
    app_name = _app.config.get("APP_NAME", "Lavalleja Filma")

    subject = f"[{app_name}] Código de verificación"
    text = (
        f"Hola {user_name},\n\n"
        f"Tu código de verificación de doble factor es: {code}\n"
        "Expira en 10 minutos.\n\n"
        "Si no iniciaste sesión, ignora este correo.\n\n"
        f"— {app_name} · Film Commission del departamento de Lavalleja"
    )
    html = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f1f5f9;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f1f5f9;padding:32px 16px;">
    <tr><td align="center">
      <table width="540" cellpadding="0" cellspacing="0" style="max-width:540px;width:100%;border-radius:14px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.08);">

        <tr>
          <td style="background:linear-gradient(135deg,#6366f1 0%,#8b5cf6 100%);padding:24px 32px;text-align:center;">
            <div style="color:#ffffff;font-family:system-ui,Arial,sans-serif;font-size:22px;font-weight:800;letter-spacing:0.02em;line-height:1;">{app_name}</div>
            <div style="color:rgba(255,255,255,0.75);font-family:system-ui,Arial,sans-serif;font-size:11px;letter-spacing:0.1em;text-transform:uppercase;margin-top:5px;">Film Commission del Departamento</div>
          </td>
        </tr>

        <tr>
          <td style="background:#ffffff;padding:36px 32px 28px;">
            <p style="font-family:system-ui,Arial,sans-serif;font-size:15px;color:#334155;margin:0 0 8px;">Hola <strong>{user_name}</strong>,</p>
            <p style="font-family:system-ui,Arial,sans-serif;font-size:14px;color:#64748b;margin:0 0 24px;">Tu código de verificación de doble factor es:</p>

            <table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:24px;">
              <tr>
                <td align="center" style="background:#eef2ff;border-radius:10px;padding:20px 12px;">
                  <span style="font-family:'Courier New',monospace;font-size:38px;font-weight:700;letter-spacing:10px;color:#1e1b4b;display:inline-block;">{code}</span>
                </td>
              </tr>
            </table>

            <p style="font-family:system-ui,Arial,sans-serif;font-size:13px;color:#94a3b8;margin:0;">
              Expira en <strong style="color:#475569;">10 minutos</strong>.
              Si no eres tú, ignora este mensaje.
            </p>
          </td>
        </tr>

        <tr>
          <td style="background:#f8fafc;padding:16px 32px;border-top:1px solid #e2e8f0;">
            <p style="font-family:system-ui,Arial,sans-serif;font-size:11px;color:#94a3b8;margin:0;text-align:center;">
              {app_name} · Film Commission del departamento de Lavalleja<br>
              Este es un correo automático, por favor no responder.
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>
</body>
</html>"""

    msg = Message(subject=subject, recipients=[to_email])
    msg.body = text
    msg.html = html

    Thread(
        target=_send_async, args=(_app, msg), daemon=True
    ).start()


def send_welcome_email(to_email: str, user_name: str, temp_password: str) -> None:
    """Send a welcome / credential email to a newly created user."""
    app = current_app._get_current_object()
    app_name = app.config.get("APP_NAME", "Lavalleja Filma")
    frontend_url = app.config.get("FRONTEND_URL", "http://localhost:5173")

    subject = f"[{app_name}] Bienvenido/a — Credenciales de acceso"
    text = (
        f"Hola {user_name},\n\n"
        f"Tu cuenta ha sido creada en {app_name}.\n"
        f"Email: {to_email}\n"
        f"Contraseña temporal: {temp_password}\n\n"
        f"Accede en: {frontend_url}\n"
        "Te recomendamos cambiar tu contraseña tras el primer ingreso.\n\n"
        f"— {app_name} · Film Commission del departamento de Lavalleja"
    )
    html = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f1f5f9;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f1f5f9;padding:32px 16px;">
    <tr><td align="center">
      <table width="540" cellpadding="0" cellspacing="0" style="max-width:540px;width:100%;border-radius:14px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.08);">

        <tr>
          <td style="background:linear-gradient(135deg,#6366f1 0%,#8b5cf6 100%);padding:24px 32px;text-align:center;">
            <div style="color:#ffffff;font-family:system-ui,Arial,sans-serif;font-size:22px;font-weight:800;letter-spacing:0.02em;line-height:1;">{app_name}</div>
            <div style="color:rgba(255,255,255,0.75);font-family:system-ui,Arial,sans-serif;font-size:11px;letter-spacing:0.1em;text-transform:uppercase;margin-top:5px;">Film Commission del Departamento</div>
          </td>
        </tr>

        <tr>
          <td style="background:#ffffff;padding:36px 32px 28px;">
            <p style="font-family:system-ui,Arial,sans-serif;font-size:15px;color:#334155;margin:0 0 6px;">Hola <strong>{user_name}</strong>,</p>
            <p style="font-family:system-ui,Arial,sans-serif;font-size:14px;color:#64748b;margin:0 0 24px;">Tu cuenta ha sido creada en <strong style="color:#6366f1;">{app_name}</strong>. Aquí están tus credenciales de acceso:</p>

            <table width="100%" cellpadding="0" cellspacing="0" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;margin-bottom:24px;">
              <tr>
                <td style="padding:14px 20px;border-bottom:1px solid #e2e8f0;">
                  <span style="font-family:system-ui,Arial,sans-serif;font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:0.08em;display:block;margin-bottom:3px;">Email</span>
                  <span style="font-family:system-ui,Arial,sans-serif;font-size:14px;color:#334155;font-weight:500;">{to_email}</span>
                </td>
              </tr>
              <tr>
                <td style="padding:14px 20px;">
                  <span style="font-family:system-ui,Arial,sans-serif;font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:0.08em;display:block;margin-bottom:3px;">Contraseña temporal</span>
                  <span style="font-family:'Courier New',monospace;font-size:16px;color:#1e1b4b;font-weight:700;background:#eef2ff;padding:4px 10px;border-radius:6px;display:inline-block;">{temp_password}</span>
                </td>
              </tr>
            </table>

            <table cellpadding="0" cellspacing="0" style="margin-bottom:20px;">
              <tr>
                <td style="background:linear-gradient(135deg,#6366f1,#8b5cf6);border-radius:8px;">
                  <a href="{frontend_url}" style="display:inline-block;padding:12px 24px;color:#ffffff;font-family:system-ui,Arial,sans-serif;font-size:14px;font-weight:600;text-decoration:none;border-radius:8px;">
                    Ingresar a {app_name} →
                  </a>
                </td>
              </tr>
            </table>

            <p style="font-family:system-ui,Arial,sans-serif;font-size:12px;color:#94a3b8;margin:0;">
              Por seguridad, te recomendamos cambiar tu contraseña al ingresar por primera vez.
            </p>
          </td>
        </tr>

        <tr>
          <td style="background:#f8fafc;padding:16px 32px;border-top:1px solid #e2e8f0;">
            <p style="font-family:system-ui,Arial,sans-serif;font-size:11px;color:#94a3b8;margin:0;text-align:center;">
              {app_name} · Film Commission del departamento de Lavalleja<br>
              Este es un correo automático, por favor no responder.
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>
</body>
</html>"""
    _send(subject, [to_email], text, html)


# ─── Lavalleja Filma domain emails ──────────────────────────────────────────


def _domain_notifications_address() -> str:
    """Address that receives permit requests and contact messages."""
    app = current_app._get_current_object()
    return (
        app.config.get("FILMA_NOTIFICATIONS_EMAIL")
        or app.config.get("MAIL_DEFAULT_SENDER")
        or app.config.get("MAIL_USERNAME")
        or "filmcommission@lavalleja-filma.local"
    )


def send_permit_request_email(permit) -> None:
    """
    Notify the internal inbox about a new permit request and (if possible)
    send a confirmation copy to the applicant.

    `permit` is a PermitRequest instance. The helper is intentionally
    tolerant: it never raises to the caller because email delivery should
    not block the public submission flow.
    """
    try:
        app = current_app._get_current_object()
        app_name = app.config.get("APP_NAME", "Lavalleja Filma")
        to_internal = _domain_notifications_address()

        subject = (
            f"[{app_name}] Nueva solicitud de filmación · {permit.code}"
        )
        text = (
            f"Nueva solicitud de filmación recibida.\n\n"
            f"Código: {permit.code}\n"
            f"Estado: {permit.status}\n"
            f"Idioma: {permit.locale}\n"
            f"Proyecto: {permit.project_title or '—'}\n"
            f"Productora: {permit.company_name or '—'}\n"
            f"Responsable: {permit.applicant_name or '—'}\n"
            f"Email: {permit.applicant_email}\n"
            f"País: {permit.country or '—'}\n"
            f"Tipo: {permit.production_type or '—'}\n"
            f"Fechas: {permit.shooting_start_date or '—'} → "
            f"{permit.shooting_end_date or '—'} "
            f"({permit.shooting_days or '—'} jornadas)\n"
            f"Locaciones: {permit.requested_locations or '—'}\n"
            f"\n— {app_name}"
        )
        html = (
            f"<p><strong>Nueva solicitud de filmación</strong></p>"
            f"<p>Código: <code>{permit.code}</code><br>"
            f"Proyecto: {permit.project_title or '—'}<br>"
            f"Productora: {permit.company_name or '—'}<br>"
            f"Responsable: {permit.applicant_name or '—'}<br>"
            f"Email: {permit.applicant_email}<br>"
            f"País: {permit.country or '—'}<br>"
            f"Tipo: {permit.production_type or '—'}<br>"
            f"Fechas: {permit.shooting_start_date or '—'} → "
            f"{permit.shooting_end_date or '—'} "
            f"({permit.shooting_days or '—'} jornadas)<br>"
            f"Locaciones: {permit.requested_locations or '—'}</p>"
        )
        _send(subject, [to_internal], text, html)

        # Applicant confirmation (best-effort).
        if permit.contact_email or permit.applicant_email:
            applicant = permit.contact_email or permit.applicant_email
            subject_c = f"[{app_name}] Recibimos tu solicitud · {permit.code}"
            text_c = (
                f"Hola,\n\n"
                f"Recibimos tu solicitud de filmación. Tu código de "
                f"seguimiento es: {permit.code}\n\n"
                f"La Film Commission de Lavalleja la revisará y te "
                f"responderá por correo en los próximos días hábiles.\n\n"
                f"— {app_name}"
            )
            html_c = (
                f"<p>Hola,</p>"
                f"<p>Recibimos tu solicitud de filmación. Tu código de "
                f"seguimiento es <code>{permit.code}</code>.</p>"
                f"<p>La Film Commission de Lavalleja la revisará y te "
                f"responderá por correo en los próximos días hábiles.</p>"
            )
            _send(subject_c, [applicant], text_c, html_c)
    except Exception as exc:  # pragma: no cover
        current_app.logger.warning(f"permit notification failed: {exc}")


def send_contact_message_email(message) -> None:
    """
    Forward a contact-form message to the internal inbox.

    `message` is a ContactMessage instance. Email failures are logged but
    never block the public form submission.
    """
    try:
        app = current_app._get_current_object()
        app_name = app.config.get("APP_NAME", "Lavalleja Filma")
        to_internal = _domain_notifications_address()

        subject = (
            f"[{app_name}] Contacto · {message.subject or 'Nuevo mensaje'}"
        )
        text = (
            f"Nuevo mensaje de contacto.\n\n"
            f"De: {message.name} <{message.email}>\n"
            f"Asunto: {message.subject or '—'}\n"
            f"Idioma: {message.locale}\n\n"
            f"{message.message}\n\n"
            f"— {app_name}"
        )
        html = (
            f"<p><strong>Nuevo mensaje de contacto</strong></p>"
            f"<p>De: {message.name} &lt;{message.email}&gt;<br>"
            f"Asunto: {message.subject or '—'}<br>"
            f"Idioma: {message.locale}</p>"
            f"<pre style=\"white-space:pre-wrap;font-family:inherit;\">"
            f"{message.message}</pre>"
        )
        _send(subject, [to_internal], text, html)
    except Exception as exc:  # pragma: no cover
        current_app.logger.warning(f"contact notification failed: {exc}")
