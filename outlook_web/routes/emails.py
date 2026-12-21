from __future__ import annotations

from typing import Callable, Optional

from flask import Blueprint

from outlook_web.controllers import emails as emails_controller


def create_blueprint(csrf_exempt: Optional[Callable] = None) -> Blueprint:
    """创建 emails Blueprint"""
    bp = Blueprint("emails", __name__)
    bp.add_url_rule(
        "/api/emails/<email_addr>",
        view_func=emails_controller.api_get_emails,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/emails/<email_addr>/extract-verification",
        view_func=emails_controller.api_extract_verification,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/emails/delete",
        view_func=emails_controller.api_delete_emails,
        methods=["POST"],
    )
    bp.add_url_rule(
        "/api/emails/purge-batch",
        view_func=emails_controller.api_purge_emails_batch,
        methods=["POST"],
    )
    bp.add_url_rule(
        "/api/email/<email_addr>/<path:message_id>",
        view_func=emails_controller.api_get_email_detail,
        methods=["GET"],
    )

    # PRD-00008 / FD-00008：对外开放 API（仅 API Key 鉴权，不依赖登录态）
    bp.add_url_rule(
        "/api/external/messages",
        view_func=emails_controller.api_external_get_messages,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/messages/latest",
        view_func=emails_controller.api_external_get_latest_message,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/messages/<path:message_id>",
        view_func=emails_controller.api_external_get_message_detail,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/messages/<path:message_id>/raw",
        view_func=emails_controller.api_external_get_message_raw,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/verification-code",
        view_func=emails_controller.api_external_get_verification_code,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/verification-link",
        view_func=emails_controller.api_external_get_verification_link,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/wait-message",
        view_func=emails_controller.api_external_wait_message,
        methods=["GET"],
    )
    bp.add_url_rule(
        "/api/external/probe/<probe_id>",
        view_func=emails_controller.api_external_get_probe_status,
        methods=["GET"],
    )
    fetch_view = emails_controller.api_external_fetch_by_account
    if csrf_exempt is not None:
        fetch_view = csrf_exempt(fetch_view)
    bp.add_url_rule(
        "/api/external/fetch",
        view_func=fetch_view,
        methods=["GET", "POST"],
    )
    return bp
