"""Idempotent setup for the initial central/school administrator roles."""
import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def after_install():
    ensure_roles_and_user_school_field()


def after_migrate():
    ensure_roles_and_user_school_field()


def ensure_roles_and_user_school_field():
    for role_name in ("Education Central Admin", "School Administrator"):
        if not frappe.db.exists("Role", role_name):
            frappe.get_doc({"doctype": "Role", "role_name": role_name}).insert(ignore_permissions=True)

    create_custom_fields({
        "User": [{
            "fieldname": "education_school",
            "label": "Education School",
            "fieldtype": "Link",
            "options": "Education School",
            "insert_after": "user_type",
            "description": "School assigned by central administration.",
            "read_only": 0,
            "read_only_depends_on": "eval:!frappe.user.has_role(['System Manager', 'Education Central Admin'])"
        }]
    }, update=True)
