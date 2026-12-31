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
            "description": "School assigned to this user. Managed by central administration.",
            "permlevel": 1,
            "read_only": 1
        }]
    }, update=True)
