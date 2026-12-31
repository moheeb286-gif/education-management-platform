"""Server-side school scoping for the central registry DocTypes.

This initial isolation layer covers school-stage and school-grade assignments.
Future school-owned DocTypes must be added to the hooks and tested before use.
"""
import frappe

CENTRAL_ROLES = {"System Manager", "Education Central Admin"}
SCHOOL_SCOPED_DOCTYPES = {"Education School Stage", "Education School Grade"}


def _is_central(user):
    return bool(set(frappe.get_roles(user)) & CENTRAL_ROLES)


def _user_school(user):
    if not user or user == "Guest":
        return None
    return frappe.db.get_value("User", user, "education_school")


def _require_school(user):
    school = _user_school(user)
    if not school:
        frappe.throw("Your user account is not linked to a school.", frappe.PermissionError)
    status = frappe.db.get_value("Education School", school, "status")
    if status != "Active":
        frappe.throw("Your school is not active.", frappe.PermissionError)
    return school


def education_school_stage_query(user):
    user = user or frappe.session.user
    if _is_central(user):
        return ""
    school = _user_school(user)
    return f"`tabEducation School Stage`.`school` = {frappe.db.escape(school)}" if school else "1=0"


def education_school_grade_query(user):
    user = user or frappe.session.user
    if _is_central(user):
        return ""
    school = _user_school(user)
    return f"`tabEducation School Grade`.`school` = {frappe.db.escape(school)}" if school else "1=0"


def has_school_scope_permission(doc, ptype=None, user=None):
    user = user or frappe.session.user
    if _is_central(user):
        return True
    if doc.doctype not in SCHOOL_SCOPED_DOCTYPES:
        return None
    school = _user_school(user)
    if not school or doc.school != school:
        return False
    return frappe.db.get_value("Education School", school, "status") == "Active"


def validate_school_scope(doc, method=None):
    user = frappe.session.user
    if _is_central(user):
        return
    if doc.doctype not in SCHOOL_SCOPED_DOCTYPES:
        frappe.throw("Only central administrators may modify this record.", frappe.PermissionError)
    school = _require_school(user)
    if doc.school and doc.school != school:
        frappe.throw("You cannot create or modify records for another school.", frappe.PermissionError)
    doc.school = school
    if doc.doctype == "Education School Grade":
        stage = frappe.db.get_value("Education Grade", doc.grade, "stage")
        if stage != doc.stage:
            frappe.throw("The selected grade does not belong to the selected stage.")
        if not frappe.db.exists("Education School Stage", {
            "school": school, "stage": doc.stage, "enabled": 1
        }):
            frappe.throw("Enable this stage for your school before assigning its grade.")
        if not frappe.db.get_value("Education Grade", doc.grade, "enabled"):
            frappe.throw("The selected central grade is disabled.")


def validate_user_school_assignment(doc, method=None):
    """Only central administrators may change a user's school assignment."""
    if doc.is_new():
        if doc.education_school and not _is_central(frappe.session.user):
            frappe.throw("Only central administrators may assign a user to a school.", frappe.PermissionError)
        return
    old_school = frappe.db.get_value("User", doc.name, "education_school")
    if old_school != doc.education_school and not _is_central(frappe.session.user):
        frappe.throw("Only central administrators may change a user's school assignment.", frappe.PermissionError)
