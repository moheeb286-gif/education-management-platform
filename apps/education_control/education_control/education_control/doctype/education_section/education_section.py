import frappe
from frappe.model.document import Document

from education_control.rules import require_same_school, require_unchanged, require_unique


class EducationSection(Document):
    def validate(self):
        require_unchanged(self, "school", "academic_year", "grade")
        self.section_name = (self.section_name or "").strip()
        if (self.capacity or 0) < 1:
            frappe.throw("Capacity must be at least 1.")
        if not frappe.db.exists("Education School Grade", {
            "school": self.school, "grade": self.grade, "enabled": 1
        }):
            frappe.throw("Assign this grade to the school first.")
        require_unique(self, "school", "academic_year", "grade", "section_name")


def on_doctype_update():
    frappe.db.add_unique("Education Section", ["school", "academic_year", "grade", "section_name"])
