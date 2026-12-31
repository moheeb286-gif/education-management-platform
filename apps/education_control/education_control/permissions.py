"""Server-side school scoping for the central registry DocTypes.

This is an initial isolation layer for the registry only. Future school-owned
DocTypes must be added to SCHOOL_SCOPED_DOCTYPES before they are exposed.
"""
import frappe

CENTRAL_ROLES = {"System Manager", "Education Central Admin"}
SCHOOL_SCOPED_DOCTYPES = {"Education School Stage", "Education School Grade"}


def _has_role(user, roles):
    return bool(set(frappe.get_roles(user)) & set(roles))


def _is_central(user):
    return _has_role(user, CENTRAL_ROLES)


def _user_school(user):
    if not user or user == "Guest":
        return None
    return frappe.db.get_value("User", user, "education_school")


def _require_school(user):
    school = _user_school(user)
    if not school:
        frappe.throw("Your user account is not linked to a school or the school is unavailable.", frappe.PermissionError)
    status = frappe.db.get_value("Education School", school, "status")
    if status != "Active":
        frappe.throw("Your school is not active.", frappe.PermissionError)
    return school


def school_scope_query(user):
    """SQL condition for list/report queries on school-scoped registry records."""
    user = user or frappe.session.user
    if _is_central(user):
        return ""
    school = _user_school(user)
    if not school:
        return "1=0"
    escaped = frappe.db.escape(school)
    return f"`tab{frappe.local.form_dict.get('doctype', '')}`.`school` = {escaped}"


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
    status = frappe.db.get_value("Education School", school, "status")
    return status == "Active"


def validate_school_scope(doc, method=None):
    """Reject forged school links and ensure assigned stages/grades are valid."""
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
