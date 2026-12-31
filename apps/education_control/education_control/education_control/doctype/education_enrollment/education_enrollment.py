import frappe
from frappe.model.document import Document

from education_control.rules import require_same_school, require_unchanged, require_unique


class EducationEnrollment(Document):
    def validate(self):
        require_unchanged(self, "school", "student", "academic_year")
        require_same_school(self, "Education Student", self.student)
        require_same_school(self, "Education Section", self.section)
        if frappe.db.get_value("Education Section", self.section, "academic_year") != self.academic_year:
            frappe.throw("The section belongs to a different academic year.")
        require_unique(self, "student", "academic_year")
        if self.status == "Active":
            if frappe.db.get_value("Education Student", self.student, "status") != "Active":
                frappe.throw("Only active students can be enrolled.")
            # Lock the section row so two requests cannot take the last seat.
            capacity = frappe.db.get_value("Education Section", self.section, "capacity", for_update=True)
            taken = frappe.db.count("Education Enrollment", {
                "section": self.section, "status": "Active", "name": ["!=", self.name or ""]
            })
            if taken >= capacity:
                frappe.throw("This section is full.")


def on_doctype_update():
    frappe.db.add_unique("Education Enrollment", ["student", "academic_year"])
