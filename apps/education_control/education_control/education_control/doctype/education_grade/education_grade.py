import frappe
from frappe.model.document import Document

class EducationGrade(Document):
    def validate(self):
        self.grade_code = (self.grade_code or "").strip().upper()
        if not self.stage:
            frappe.throw("A central education stage is required.")
        if not frappe.db.get_value("Education Stage", self.stage, "enabled"):
            frappe.throw("The selected central stage is disabled.")
