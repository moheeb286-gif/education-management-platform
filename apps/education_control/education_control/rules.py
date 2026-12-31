"""Integrity rules shared by school-owned DocTypes."""
import frappe


def require_unchanged(doc, *fields):
    if doc.is_new():
        return
    stored = frappe.db.get_value(doc.doctype, doc.name, list(fields), as_dict=True)
    for field in fields:
        if str(stored.get(field)) != str(doc.get(field)):
            frappe.throw(f"{field} cannot be changed after the record is created.")


def require_same_school(doc, doctype, name):
    """A record may only link to records of its own school."""
    if frappe.db.get_value(doctype, name, "school") != doc.school:
        frappe.throw(f"{doctype} does not belong to this school.", frappe.PermissionError)


def require_unique(doc, *fields):
    filters = {field: doc.get(field) for field in fields}
    filters["name"] = ["!=", doc.name or ""]
    if frappe.db.exists(doc.doctype, filters):
        frappe.throw(f"This {doc.doctype} already exists.")
