import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today

from education_control.rules import require_same_school, require_unchanged, require_unique


class EducationStudent(Document):
    def validate(self):
        require_unchanged(self, "school")
        self.student_code = (self.student_code or "").strip().upper()
        if self.birth_date and getdate(self.birth_date) > getdate(today()):
            frappe.throw("Birth date cannot be in the future.")
        require_unique(self, "school", "student_code")


def on_doctype_update():
    frappe.db.add_unique("Education Student", ["school", "student_code"])
